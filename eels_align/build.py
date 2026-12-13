"""
Build a fork package from a recipe.

Every file starts as the file of the base EELS fork, with the name of the
fork replaced. The changes of the recipe are applied in order. Then, for
the files that changed only:

- an undefined name is imported as the file it came from imports it, and
  the build fails if no such file imports it;
- unused imports are removed, imports are sorted and the file is
  formatted, with ruff and the EELS configuration;
- the file must pass the EELS lint.

A file that no change names is written exactly as renamed, so it stays
identical to EELS. The package gets a `PROVENANCE.toml` that records, for
each file, where it comes from and the changes applied to it.

A step fails when what it names is gone, but EELS can also change in a way
that a step still applies to, with another result, and a file that no step
names can change with nothing failing. The lock of a fork (`eels.lock`,
beside its `spec.toml`) catches that: it records digests of every file of
the package and of what the package depends on outside it (see `lock`).

A build stops at the first step that fails, unless it is asked to keep
going: it then applies every step it can, and fails with every step that
failed.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .eels import MANIFEST, MARKER, Eels, built
from .errors import AlignError
from .locate import insert_import, parse
from .lock import Digest, Lock, check_lock, lock_path, mixins, shared_modules
from .recipe import Recipe, first


class Build:
    """A package being built: its files, and what the steps may do."""

    def __init__(self, recipe: Recipe, eels: Eels, root: Path) -> None:
        self.recipe = recipe
        self.package = recipe.package
        self.eels = eels
        self.root = root
        self.change = ""
        self.files: dict[str, str] = {}
        self.origin: dict[str, str] = {}
        self.changed: dict[str, list[str]] = {}
        self.selected: set[str] = set()
        """The files taken whole from another fork, or added."""
        self.donors: dict[str, list[str]] = {}
        self.warnings: list[str] = []
        """What a check of the lock found in documentation or comments."""
        start = first(recipe)
        if start.after not in eels.forks:
            raise AlignError(
                f"{start.path}: `after` names {start.after}, which is "
                f"neither a recipe nor an EELS fork package"
            )
        for path in eels.files(recipe.base):
            self.files[path] = eels.read(recipe.base, path, self.package)
            self.origin[path] = recipe.base
        if not recipe.module.is_file():
            raise AlignError(f"{self.package}: no {recipe.module}")
        self.files["__init__.py"] = recipe.module.read_text()
        module = recipe.module.resolve()
        own = (
            module.relative_to(root.resolve())
            if module.is_relative_to(root.resolve())
            else module
        )
        self.origin["__init__.py"] = f"own:{own.as_posix()}"

    def where(self, path: str) -> str:
        """Name a file and the current change, for errors."""
        return f"{self.package}/{path} ({self.change})"

    def text(self, path: str) -> str:
        """Return a file of the package."""
        if path not in self.files:
            raise AlignError(f"{self.where(path)}: not a file of the package")
        return self.files[path]

    def read_own(self, path: str) -> str:
        """Return a file of this repository."""
        file = self.root / path
        if not file.is_file():
            raise AlignError(f"{self.package}: no file {path}")
        return file.read_text()

    def update(self, path: str, text: str, donor: str | None = None) -> None:
        """
        Replace a file with a changed text. `donor` is the file the new
        code came from, which is searched for the imports it needs.
        """
        if self.origin[path].startswith("own:"):
            raise AlignError(
                f"{self.where(path)}: a file of this repository is edited "
                "in the repository, not by a step"
            )
        if text == self.text(path):
            raise AlignError(f"{self.where(path)}: the step changes nothing")
        parse(text, self.where(path))
        self.files[path] = text
        if self.change not in self.changed.setdefault(path, []):
            self.changed[path].append(self.change)
        if donor is not None:
            self.donors.setdefault(path, []).append(donor)

    def take_file(self, path: str, fork: str) -> None:
        """Replace a file with that of another EELS fork."""
        if path in self.changed:
            raise AlignError(
                f"{self.where(path)}: replaced after a step changed it"
            )
        text = self.eels.read(fork, path, self.package)
        if text == self.files.get(path):
            raise AlignError(
                f"{self.where(path)}: the same in {fork} and in "
                f"{self.origin[path]}"
            )
        self.files[path] = text
        self.origin[path] = fork
        self.selected.add(path)

    def add_own_file(self, path: str, own: str) -> None:
        """Add a file of this repository to the package."""
        if path in self.files:
            raise AlignError(f"{self.where(path)}: the package has this file")
        self.files[path] = self.read_own(own)
        self.origin[path] = f"own:{own}"
        self.selected.add(path)

    def check_unused(self, name: str) -> None:
        """Fail if a file of the package still mentions a removed name."""
        pattern = re.compile(rf"\b{re.escape(name)}\b")
        for path, text in self.files.items():
            if pattern.search(text):
                raise AlignError(
                    f"{self.where(path)}: still mentions {name}, which "
                    "was removed"
                )

    def apply(self, keep_going: bool = False) -> list[str]:
        """
        Apply the changes of the recipe. With `keep_going`, a step that
        fails is left out and the next one applied: return the errors of
        the steps that failed.
        """
        errors = []
        for change in self.recipe.changes:
            self.change = change.identifier
            for step in change.steps:
                try:
                    step.apply(self)
                except AlignError as error:
                    if not keep_going:
                        raise
                    errors.append(f"{change.identifier}: {error}")
        return errors

    def kind(self, path: str) -> str:
        """
        Return where a file of the package comes from, for its lock:
        "changed", "own", "taken" or "inherited".
        """
        if path in self.changed:
            return "changed"
        if self.origin[path].startswith("own:"):
            return "own"
        if path in self.selected:
            return "taken"
        return "inherited"

    def lock(self) -> Lock:
        """Return the digests of the package and of what it depends on."""
        where = self.package + "/"
        return Lock(
            {
                "files": {
                    path: Digest.of(text, self.kind(path), where + path)
                    for path, text in self.files.items()
                },
                "modules": {
                    path: Digest.of(text, where=path)
                    for path, text in shared_modules(
                        self.eels, self.files
                    ).items()
                },
                "mixins": {
                    path: Digest.of(text, where=path)
                    for path, text in mixins(
                        self.eels, self.root, self.package
                    ).items()
                },
            }
        )

    def manifest(self) -> str:
        """Return the provenance of each file, as TOML."""
        lines = [
            MARKER,
            f"# Built from {self.recipe.path.name}.\n",
            "\n[files]\n",
        ]
        for path in sorted(self.files):
            origin = self.origin[path]
            key = "own" if origin.startswith("own:") else "from"
            entry = f'{key} = "{origin.removeprefix("own:")}"'
            if path in self.changed:
                changes = ", ".join(f'"{c}"' for c in self.changed[path])
                entry += f", changes = [{changes}]"
            lines.append(f'"{path}" = {{ {entry} }}\n')
        return "".join(lines)


def _imports(text: str) -> dict[str, str]:
    """Map each name a file imports to an import line for it."""
    found: dict[str, str] = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.ImportFrom):
            module = "." * node.level + (node.module or "")
            for alias in node.names:
                name = alias.asname or alias.name
                found[name] = ast.unparse(
                    ast.ImportFrom(module=module, names=[alias], level=0)
                )
        elif isinstance(node, ast.Import):
            for alias in node.names:
                name = alias.asname or alias.name.split(".")[0]
                found[name] = ast.unparse(ast.Import(names=[alias]))
    return found


class Toolchain:
    """Ruff, run with the configuration of the EELS checkout."""

    def __init__(self, eels: Eels, directory: Path) -> None:
        self.directory = directory
        # The second option makes ruff sort the imports of `ethereum` as
        # it does inside the checkout.
        self.options = [
            "--config",
            str(eels.root / "pyproject.toml"),
            "--config",
            f"src = ['{eels.root / 'src'}']",
        ]

    def run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        """Run ruff in the staging directory."""
        return subprocess.run(
            [sys.executable, "-m", "ruff", *arguments, *self.options],
            cwd=self.directory,
            capture_output=True,
            text=True,
            check=False,
        )

    def undefined(self, files: list[str]) -> dict[str, set[str]]:
        """Return the undefined names of each file."""
        result = self.run(
            "check", "--select", "F821", "--output-format", "json", *files
        )
        names: dict[str, set[str]] = {}
        for item in json.loads(result.stdout or "[]"):
            match = re.search(r"`(\w+)`", item["message"])
            assert match is not None
            names.setdefault(item["filename"], set()).add(match[1])
        return names


def _finish(build: Build, package: Path) -> None:
    """Complete the imports of the changed files, format and lint them."""
    tools = Toolchain(build.eels, package.parents[3])
    changed = {str((package / path).resolve()): path for path in build.changed}
    if not changed:
        return
    for file, names in tools.undefined(list(changed)).items():
        path = changed[str(Path(file).resolve())]
        build.change = ", ".join(build.changed[path])
        lines = []
        for name in sorted(names):
            line = next(
                (
                    imports[name]
                    for donor in build.donors.get(path, [])
                    if name in (imports := _imports(donor))
                ),
                None,
            )
            if line is None:
                raise AlignError(
                    f"{build.where(path)}: {name} is undefined, and no "
                    "file the changes took code from imports it"
                )
            lines.append(line)
        build.files[path] = insert_import(build.files[path], "\n".join(lines))
        (package / path).write_text(build.files[path])
    tools.run("check", "--select", "F401,I001", "--fix", *changed)
    formatted = tools.run("format", *changed)
    if formatted.returncode != 0:
        raise AlignError(f"{build.package}: ruff format: {formatted.stderr}")
    lint = tools.run("check", *changed)
    if lint.returncode != 0:
        raise AlignError(
            f"{build.package}: the built files fail the EELS lint:\n"
            + lint.stdout
        )


def build_package(
    recipe: Recipe,
    eels: Eels,
    root: Path,
    out: Path,
    lock: str = "ignore",
    keep_going: bool = False,
    strict: bool = False,
) -> Build:
    """
    Build the package of a recipe into `out/<package>`. An existing
    directory is replaced only if this library built it. `lock` is "check"
    to fail when the package differs from the lock of the recipe in code,
    "write" to write the lock, or "ignore". A check whose differences are
    only in documentation or comments puts them in `warnings` of the
    build, or, if `strict`, fails. With `keep_going`, every step is applied
    that can be, and the build fails with all the steps that failed.
    """
    build = Build(recipe, eels, root)
    errors = build.apply(keep_going)
    if errors:
        steps = "step" if len(errors) == 1 else "steps"
        raise AlignError(
            f"{recipe.package}: {len(errors)} {steps} failed:\n"
            + "\n".join(f"  {error}" for error in errors)
        )
    target = out / recipe.package
    if target.exists() and not built(target):
        raise AlignError(f"{target} exists and was not built by eels_align")
    with tempfile.TemporaryDirectory() as staging:
        package = Path(staging, "src", "ethereum", "forks", recipe.package)
        for path, text in build.files.items():
            file = package / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text)
        _finish(build, package)
        for path in build.changed:
            build.files[path] = (package / path).read_text()
        if lock == "check":
            build.warnings = check_lock(
                build.package, lock_path(recipe), build.lock(), strict
            )
        elif lock == "write":
            lock_path(recipe).write_text(build.lock().text())
        (package / MANIFEST).write_text(build.manifest())
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(package, target)
    return build
