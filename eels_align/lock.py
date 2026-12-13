"""
The lock of a recipe: digests of everything its package depends on in EELS.

A step fails when what it names is gone, but EELS can also change in a way
that a step still applies to, with another result, and a file that no step
names changes with nothing failing. The lock of a fork (`eels.lock`, beside
its `spec.toml`) records, as built from the pinned EELS commit:

    [files]     every file of the built package, with its kind:
                "inherited" (the file of the base fork, renamed),
                "taken" (taken whole from another EELS fork with `files`),
                "own" (a file of this repository) or "changed" (changed by
                a step)
    [modules]   the modules of `src/ethereum` outside the fork packages
                that the package imports, directly or through each other,
                by path below `src/`
    [mixins]    the EIP classes of the EELS test framework that the fork
                class of `framework/etc_forks.py` uses, its parents of that
                file included, by path below the `eips` directory of the
                framework

Each file has two digests: `source`, of its text, and `code`, of its syntax
tree without docstrings and other string statements (comments are not in
the tree). A locked build fails when a `code` digest differs, or a file is
added, removed or of another kind, and names the files. A `source` digest
alone that differs is a change of documentation or comments: the build
goes on, with a warning, unless the check is strict, as in CI, where it
fails too. After a review of the difference, the lock is written again.
"""

from __future__ import annotations

import ast
import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .eels import FRAMEWORK_EIPS, Eels, title
from .errors import AlignError
from .recipe import Recipe

LOCK_FILE = "eels.lock"
SECTIONS = ("files", "modules", "mixins")
FORK_CLASSES = "framework/etc_forks.py"
"""The fork classes of the test framework, in the repository of recipes."""


@dataclass(frozen=True)
class Digest:
    """The digests of one file, and its kind for a file of the package."""

    source: str
    code: str
    kind: str = ""

    @classmethod
    def of(cls, text: str, kind: str = "", where: str = "") -> Digest:
        """Return the digests of a Python file."""
        return cls(source_digest(text), code_digest(text, where), kind)


def source_digest(text: str) -> str:
    """Return the digest of the text of a file."""
    return hashlib.sha256(text.encode()).hexdigest()


def _is_string(node: object) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _dump(value: object) -> str:
    """
    Return a canonical text of a syntax tree, without positions and
    without string statements. A field that is None or an empty list is
    left out, so the text does not depend on the fields that later Python
    versions add with such defaults.
    """
    if isinstance(value, list):
        return (
            "[" + ",".join(_dump(v) for v in value if not _is_string(v)) + "]"
        )
    if not isinstance(value, ast.AST):
        return repr(value)
    fields = []
    for name in value._fields:
        field = getattr(value, name, None)
        if isinstance(field, list):
            field = [item for item in field if not _is_string(item)]
        if field is None and not isinstance(value, ast.Constant):
            continue
        if isinstance(field, list) and not field:
            continue
        fields.append(f"{name}={_dump(field)}")
    return f"{type(value).__name__}({','.join(fields)})"


def code_digest(text: str, where: str = "") -> str:
    """
    Return the digest of the code of a Python file: its syntax tree, which
    has no comments, without docstrings and other string statements.
    """
    try:
        tree = ast.parse(text)
    except SyntaxError as error:
        raise AlignError(f"{where}: invalid Python: {error}") from error
    return hashlib.sha256(_dump(tree).encode()).hexdigest()


def lock_path(recipe: Recipe) -> Path:
    """Return the path of the lock of a recipe."""
    return recipe.path.parent / LOCK_FILE


def _module_files(eels: Eels, module: str) -> list[str]:
    """
    Return the files, below `src/`, that importing a module of
    `src/ethereum` runs: the module and the `__init__.py` of each package
    it is in. Empty for a module that is not there.
    """
    parts = module.split(".")
    source = eels.root / "src"
    found = []
    for end in range(1, len(parts)):
        init = "/".join(parts[:end]) + "/__init__.py"
        if (source / init).is_file():
            found.append(init)
    path = "/".join(parts)
    for candidate in (f"{path}.py", f"{path}/__init__.py"):
        if (source / candidate).is_file():
            return [*found, candidate]
    return []


def _imported(tree: ast.AST, package: str | None) -> set[str]:
    """
    Return the modules a file imports, by absolute name, with the names of
    `from` imports, which may be modules too. `package` is the package of
    the file, for relative imports, or None to leave them out.
    """
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                if package is None:
                    continue
                parts = package.split(".")
                if node.level > 1:
                    parts = parts[: 1 - node.level]
                base = ".".join(parts + ([node.module] if node.module else []))
            else:
                base = node.module or ""
            modules.add(base)
            modules |= {f"{base}.{alias.name}" for alias in node.names}
    return modules


def shared_modules(eels: Eels, files: dict[str, str]) -> dict[str, str]:
    """
    Return the modules of `src/ethereum` outside the fork packages that
    the files of a package import, directly or through each other, by path
    below `src/`, with their texts.
    """
    pending = set()
    for text in files.values():
        pending |= _imported(ast.parse(text), None)
    found: dict[str, str] = {}
    seen: set[str] = set()
    while pending:
        module = pending.pop()
        if module in seen or not module.startswith("ethereum."):
            continue
        seen.add(module)
        if module.startswith("ethereum.forks.") or module == "ethereum.forks":
            continue
        for path in _module_files(eels, module):
            if path in found or path.startswith("ethereum/forks/"):
                continue
            found[path] = (eels.root / "src" / path).read_text()
            name = path.removesuffix(".py").replace("/", ".")
            package = (
                name.removesuffix(".__init__")
                if path.endswith("__init__.py")
                else name.rpartition(".")[0]
            )
            pending |= _imported(ast.parse(found[path]), package)
    return found


def fork_class(package: str) -> str:
    """Return the name of the fork class of a package, e.g. GasReprice."""
    return title(package).replace(" ", "")


def mixins(eels: Eels, root: Path, package: str) -> dict[str, str]:
    """
    Return the EIP classes of the test framework that the fork class of a
    package uses, with the fork classes of this repository it derives from,
    by path below the `eips` directory, with their texts. Empty when the
    repository has no fork classes or no class for the package. An EIP
    without a file is left out, so a lock that names it fails.
    """
    source = root / FORK_CLASSES
    if not source.is_file():
        return {}
    classes = {
        node.name: node
        for node in ast.parse(source.read_text()).body
        if isinstance(node, ast.ClassDef)
    }
    eips: set[int] = set()
    pending = [fork_class(package)]
    while pending:
        node = classes.get(pending.pop())
        if node is None:
            continue
        for base in node.bases:
            if (
                isinstance(base, ast.Attribute)
                and isinstance(base.value, ast.Name)
                and base.value.id == "eips"
                and base.attr.startswith("EIP")
                and base.attr[3:].isdigit()
            ):
                eips.add(int(base.attr[3:]))
            elif isinstance(base, ast.Name):
                pending.append(base.id)
    directory = eels.root / FRAMEWORK_EIPS
    found = {}
    for eip in sorted(eips):
        for file in sorted(directory.rglob(f"eip_{eip}.py")):
            found[file.relative_to(directory).as_posix()] = file.read_text()
    return found


@dataclass(frozen=True)
class Lock:
    """The digests of a lock, by section and path."""

    sections: dict[str, dict[str, Digest]]

    @classmethod
    def read(cls, path: Path) -> Lock:
        """Read a lock file."""
        try:
            with open(path, "rb") as file:
                data = tomllib.load(file)
        except (OSError, tomllib.TOMLDecodeError) as error:
            raise AlignError(f"{path}: {error}") from error
        sections: dict[str, dict[str, Digest]] = {}
        for section in SECTIONS:
            entries = data.get(section, {})
            try:
                sections[section] = {
                    name: Digest(
                        entry["source"], entry["code"], entry.get("kind", "")
                    )
                    for name, entry in entries.items()
                }
            except (KeyError, TypeError) as error:
                raise AlignError(
                    f"{path}: [{section}] is not a table of digests; "
                    "write the lock again (`tools/etc.py lock`)"
                ) from error
        return cls(sections)

    def text(self) -> str:
        """Return the lock as TOML."""
        lines = [
            "# Digests of the files of the built package, and of the EELS\n",
            "# modules and framework EIP classes it depends on.\n",
            "# Written by `tools/etc.py lock`.\n",
        ]
        for section in SECTIONS:
            lines.append(f"\n[{section}]\n")
            for name, digest in sorted(self.sections[section].items()):
                kind = f'kind = "{digest.kind}", ' if digest.kind else ""
                lines.append(
                    f'"{name}" = {{ {kind}source = "{digest.source}", '
                    f'code = "{digest.code}" }}\n'
                )
        return "".join(lines)


@dataclass(frozen=True)
class Difference:
    """A file whose digests differ from the lock."""

    section: str
    name: str
    what: str
    """"added", "removed", "kind", "code" or "cosmetic"."""
    detail: str = ""

    @property
    def cosmetic(self) -> bool:
        """Whether only the documentation or the comments changed."""
        return self.what == "cosmetic"

    def describe(self) -> str:
        """Describe the difference in a few words."""
        label = {
            "files": "",
            "modules": "module ",
            "mixins": "framework EIP class ",
        }[self.section]
        what = {
            "added": "added",
            "removed": "removed",
            "kind": f"of another kind ({self.detail})",
            "code": "code changed",
            "cosmetic": "documentation or comments changed",
        }[self.what]
        return f"{label}{self.name}: {what}"


def compare(locked: Lock, current: Lock) -> list[Difference]:
    """Return the differences between a lock and the current digests."""
    differences = []
    for section in SECTIONS:
        old, new = locked.sections[section], current.sections[section]
        for name in sorted(set(old) | set(new)):
            before, after = old.get(name), new.get(name)
            if before is None:
                differences.append(Difference(section, name, "added"))
            elif after is None:
                differences.append(Difference(section, name, "removed"))
            elif before.kind != after.kind:
                differences.append(
                    Difference(
                        section,
                        name,
                        "kind",
                        f"{before.kind or '-'} -> {after.kind or '-'}",
                    )
                )
            elif before.code != after.code:
                differences.append(Difference(section, name, "code"))
            elif before.source != after.source:
                differences.append(Difference(section, name, "cosmetic"))
    return differences


def check_lock(
    package: str, path: Path, current: Lock, strict: bool = False
) -> list[str]:
    """
    Fail if the current digests differ from a lock in code, or in the
    files they cover. Return warnings for the files whose documentation or
    comments alone changed, or, if `strict`, fail for them too.
    """
    if not path.is_file():
        raise AlignError(f"{package}: no lock {path.name}")
    differences = compare(Lock.read(path), current)
    failing = [d.describe() for d in differences if strict or not d.cosmetic]
    if failing:
        raise AlignError(
            f"{package}: the built package differs from {path.name}: "
            + "; ".join(failing)
            + ". EELS or the recipe changed; review the difference, then "
            "write the lock again (`tools/etc.py lock`)"
        )
    return [
        f"{package}: {d.describe()} since {path.name} was written; write "
        "the lock again to record it (`tools/etc.py lock`)"
        for d in differences
    ]
