"""
The steps of the transformation language.

A step is one inline table of a recipe. Its first key is the verb; the
other keys say where and from what. No step contains code: a step names
symbols (see `locate`), EELS forks and files.

    { files = [...], from = FORK }
        Take whole files from another EELS fork than the base.
    { add = FILE, own = MODULE }
        Add a file of this repository to the package.
    { take = [ADDRESS, ...], from = FORK, in = FILE }
        Take parts from the same file of another EELS fork. An existing
        part is replaced; a new one goes after the part that precedes it
        in that fork.
    { adopt = SYMBOL, between = [FORK, FORK], in = FILE }
        Apply the change that EELS made to a symbol between two forks, to
        a symbol that differs from both. `docstring = "ours"` leaves the
        docstring as it is. `resolve = "theirs"` replaces the lines of the
        symbol where the change replaces lines that the symbol changed too.
    { remove = [ADDRESS, ...], in = FILE, uses-in = [SYMBOL, ...] }
        Remove parts, and their uses in the listed symbols (see `prune`).
        A statement of a function (`function/NAME`) is removed with its
        uses in that function; one that binds no name, such as an `assert`
        or an `if`, has no uses to remove. A name that the file imports,
        or only uses, is removed from its import and from the listed
        symbols. `branches-in = [SYMBOL, ...]` names functions of
        `uses-in` where an `elif` branch whose only statement reads a
        removed name is removed with its condition.
    { rename = NAME, to = NAME, in = FILE, within = [SYMBOL, ...] }
        Read another name in place of a name, in the listed symbols.
    { import = [NAME, ...], module = MODULE, in = FILE }
        Import names from a module, in place of where the file gets them:
        its own definition, which is removed, or another import. A name
        that the file reads without either, after a `rename`, is imported
        too. A definition that the file no longer reads is imported as a
        re-export (`NAME as NAME`), so the module keeps it for its readers.
        This is how a file uses a module of this repository added with
        `add`.
    { compute = ADDRESS, with = FUNCTION, module = MODULE, in = FILE }
        Make the assignment at ADDRESS (`function/NAME`) call a function
        of a module of the package, in place of its value, which may span
        several lines. The arguments are the parameters of that function,
        which must be variables of the enclosing function with the same
        names.
    { remove-opcode = NAME }
    { take-opcode = NAME, from = FORK }
        Remove an instruction, or take one from another EELS fork: its
        number, its table entry, its gas cost and its function.
    { note = TEXT, on = ADDRESS, in = FILE }
        Replace the comment above a statement. `mode = "append"` adds to
        it instead, or adds one where there is none.

Every step fails when what it names is missing, and when it changes
nothing.

A positional address (`#n`) in a step that changes code (`remove`,
`take`, `adopt` or `compute`) needs `expect = TEXT`: the statement it
names must contain that text where the step finds it, or the step fails.
A reordering in EELS cannot then make the address name another statement
unnoticed. `expect` in a step without a positional address fails.
"""

from __future__ import annotations

import ast
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, ClassVar, cast

from .errors import AlignError
from .locate import (
    Part,
    bound_names,
    column,
    find,
    function_statements,
    insert_import,
    parse,
    references,
    require,
)
from .merge import merge
from .prune import delete, is_defined, remove_uses

if TYPE_CHECKING:
    from .build import Build

INSTRUCTIONS = "vm/instructions/__init__.py"
GAS = "vm/gas.py"


def _strings(table: dict[str, Any], key: str) -> tuple[str, ...]:
    value = table.get(key)
    if (
        not isinstance(value, list)
        or not value
        or not all(isinstance(item, str) for item in value)
    ):
        raise AlignError(f"`{key}` must be a list of strings")
    return tuple(value)


def _string(table: dict[str, Any], key: str) -> str:
    value = table.get(key)
    if not isinstance(value, str) or not value:
        raise AlignError(f"`{key}` must be a string")
    return value


def _names(names: tuple[str, ...]) -> str:
    return ", ".join(f"`{name}`" for name in names)


def _positional(addresses: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(address for address in addresses if "#" in address)


def _check(
    text: str, part: Part, address: str, expect: str, where: str
) -> None:
    """
    Fail unless the part named by a positional address contains the text
    the step expects there.
    """
    if "#" not in address:
        return
    lines = text.splitlines(keepends=True)[part.start : part.end]
    if expect not in "".join(lines):
        raise AlignError(
            f"{where}: {address} does not contain {expect!r}: the position "
            "names another statement"
        )


def _expecting(sentence: str, addresses: tuple[str, ...], expect: str) -> str:
    """Add to a description what the positional addresses must contain."""
    positional = _positional(addresses)
    if not positional:
        return sentence
    return f"{sentence[:-1]}, where {_names(positional)} contains `{expect}`."


class Step(ABC):
    """One step of a change."""

    verb: ClassVar[str]
    keys: ClassVar[tuple[str, ...]]
    optional: ClassVar[tuple[str, ...]] = ()
    addressed: ClassVar[tuple[str, ...]] = ()
    """The keys whose addresses name code that the step changes."""

    @classmethod
    @abstractmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""

    @abstractmethod
    def describe(self) -> str:
        """Describe the step in a sentence."""

    @abstractmethod
    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""


def _place(
    build: Build,
    path: str,
    address: str,
    donor: str,
    origin: str,
    expect: str,
) -> None:
    """Replace or insert the part `address` of a file with that of `donor`."""
    where = build.where(path)
    source = find(donor, address, origin)
    if source.part is None:
        raise AlignError(f"{origin}: {address} not found")
    _check(donor, source.part, address, expect, origin)
    donor_lines = donor.splitlines(keepends=True)
    block = donor_lines[source.part.start : source.part.end]
    text = build.text(path)
    lines = text.splitlines(keepends=True)
    target = find(text, address, where)
    if target.part is not None:
        _check(text, target.part, address, expect, where)
        if lines[target.part.start : target.part.end] == block:
            raise AlignError(
                f"{where}: {address} is already the same as in {origin}"
            )
        lines[target.part.start : target.part.end] = block
    else:
        present = {part.name: part for part in target.siblings}
        names = [part.name for part in source.siblings]
        before = source.siblings[: names.index(source.part.name)]
        anchor = next(
            (present[p.name] for p in reversed(before) if p.name in present),
            None,
        )
        if anchor is None:
            raise AlignError(
                f"{where}: {address} is new, and nothing that precedes it "
                f"in {origin} is in the file"
            )
        gap = 0
        while not donor_lines[source.part.start - gap - 1].strip():
            gap += 1
        lines[anchor.end : anchor.end] = ["\n"] * gap + block
    build.update(path, "".join(lines), donor)


@dataclass(frozen=True)
class Files(Step):
    """Take whole files from another EELS fork."""

    verb = "files"
    keys = ("from",)
    files: tuple[str, ...]
    fork: str

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(_strings(table, "files"), _string(table, "from"))

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return f"Take {_names(self.files)} from {self.fork}."

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        for path in self.files:
            build.take_file(path, self.fork)


@dataclass(frozen=True)
class Add(Step):
    """Add a file of this repository."""

    verb = "add"
    keys = ("own",)
    file: str
    own: str

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(_string(table, "add"), _string(table, "own"))

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return f"Add `{self.file}`, which is `{self.own}` of this repository."

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        build.add_own_file(self.file, self.own)


@dataclass(frozen=True)
class Take(Step):
    """Take parts of a file from another EELS fork."""

    verb = "take"
    keys = ("from", "in")
    addressed = ("take",)
    parts: tuple[str, ...]
    fork: str
    file: str
    expect: str = ""

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(
            _strings(table, "take"),
            _string(table, "from"),
            _string(table, "in"),
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return _expecting(
            f"In `{self.file}`, take {_names(self.parts)} from {self.fork}.",
            self.parts,
            self.expect,
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        donor = build.eels.read(self.fork, self.file, build.package)
        for address in self.parts:
            _place(
                build,
                self.file,
                address,
                donor,
                f"{self.fork}/{self.file}",
                self.expect,
            )


@dataclass(frozen=True)
class Adopt(Step):
    """Apply the change EELS made to a symbol between two forks."""

    verb = "adopt"
    keys = ("between", "in")
    optional = ("docstring", "resolve")
    addressed = ("adopt",)
    symbol: str
    before: str
    after: str
    file: str
    keep_docstring: bool
    take_theirs: bool = False
    expect: str = ""

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        between = _strings(table, "between")
        if len(between) != 2:
            raise AlignError("`between` must name two forks")
        docstring = table.get("docstring", "merge")
        if docstring not in ("merge", "ours"):
            raise AlignError('`docstring` must be "merge" or "ours"')
        resolve = table.get("resolve", "conflict")
        if resolve not in ("conflict", "theirs"):
            raise AlignError('`resolve` must be "conflict" or "theirs"')
        return cls(
            _string(table, "adopt"),
            between[0],
            between[1],
            _string(table, "in"),
            docstring == "ours",
            resolve == "theirs",
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        kept = ", except in its docstring" if self.keep_docstring else ""
        theirs = (
            f", taking the lines of {self.after} where both changed"
            if self.take_theirs
            else ""
        )
        return _expecting(
            f"In `{self.file}`, apply to `{self.symbol}` the change EELS "
            f"made to it from {self.before} to {self.after}{kept}{theirs}.",
            (self.symbol,),
            self.expect,
        )

    def _symbol(self, text: str, where: str) -> list[str]:
        part = require(text, self.symbol, where)
        _check(text, part, self.symbol, self.expect, where)
        lines = text.splitlines(keepends=True)[part.start : part.end]
        if not self.keep_docstring:
            return lines
        node = part.node
        if not isinstance(node, ast.FunctionDef) or not (
            ast.get_docstring(node)
        ):
            raise AlignError(f"{where}: {self.symbol} has no docstring")
        first = node.body[0]
        assert first.end_lineno is not None
        start, end = (
            first.lineno - 1 - part.start,
            first.end_lineno - part.start,
        )
        return lines[:start] + ["<docstring>\n"] + lines[end:]

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        theirs_text = build.eels.read(self.after, self.file, build.package)
        versions = [
            self._symbol(
                build.eels.read(self.before, self.file, build.package),
                f"{self.before}/{self.file}",
            ),
            self._symbol(text, where),
            self._symbol(theirs_text, f"{self.after}/{self.file}"),
        ]
        try:
            merged = merge(
                versions[0],
                versions[1],
                versions[2],
                take_theirs=self.take_theirs,
            )
        except AlignError as error:
            raise AlignError(f"{where}: {self.symbol}: {error}") from error
        part = require(text, self.symbol, where)
        lines = text.splitlines(keepends=True)
        if self.keep_docstring:
            node = part.node
            assert isinstance(node, ast.FunctionDef)
            first = node.body[0]
            at = merged.index("<docstring>\n")
            merged[at : at + 1] = lines[first.lineno - 1 : first.end_lineno]
        lines[part.start : part.end] = merged
        build.update(self.file, "".join(lines), theirs_text)


@dataclass(frozen=True)
class Remove(Step):
    """Remove parts of a file, and their uses."""

    verb = "remove"
    keys = ("in",)
    optional = ("uses-in", "branches-in")
    addressed = ("remove",)
    parts: tuple[str, ...]
    file: str
    uses_in: tuple[str, ...]
    branches_in: tuple[str, ...] = ()
    expect: str = ""

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        uses = _strings(table, "uses-in") if "uses-in" in table else ()
        branches = (
            _strings(table, "branches-in") if "branches-in" in table else ()
        )
        if not set(branches) <= set(uses):
            raise AlignError("`branches-in` names symbols of `uses-in`")
        return cls(
            _strings(table, "remove"), _string(table, "in"), uses, branches
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        uses = (
            f", and their uses in {_names(self.uses_in)}"
            if self.uses_in
            else ""
        )
        if self.branches_in:
            uses += (
                ", with the `elif` branches whose only statement reads "
                f"them in {_names(self.branches_in)}"
            )
        return _expecting(
            f"In `{self.file}`, remove {_names(self.parts)}{uses}.",
            self.parts,
            self.expect,
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        whole = [a for a in self.parts if "/" not in a]
        for address in whole:
            part = find(text, address, where).part
            if part is not None:
                text = delete(text, part)
            elif "." in address:
                raise AlignError(f"{where}: {address} not found")
            else:
                text = _unimport(text, address, where, bool(self.uses_in))
        if whole or self.uses_in:
            text = remove_uses(
                text,
                whole,
                list(self.uses_in),
                where,
                branches=self.branches_in,
            )
        for address in self.parts:
            if "/" not in address:
                continue
            before = text
            part = require(text, address, where)
            _check(text, part, address, self.expect, where)
            assert isinstance(part.node, ast.stmt)
            names = bound_names(part.node)
            function = address.split("/")[0]
            text = delete(text, part, blank_after=True)
            if names:
                text = remove_uses(text, names, [function], where, before)
        build.update(self.file, text)
        for address in whole:
            if "." in address:
                build.check_unused(address)


def _unimport(text: str, name: str, where: str, used: bool) -> str:
    """
    Remove a name from the imports of a file. A name that the file does
    not import is accepted when the file uses it and `used` is set.
    """
    lines = text.splitlines(keepends=True)
    for node in parse(text, where).body:
        if not isinstance(node, ast.ImportFrom):
            continue
        kept = [a for a in node.names if (a.asname or a.name) != name]
        if len(kept) == len(node.names):
            continue
        node.names = kept
        assert node.end_lineno is not None
        lines[node.lineno - 1 : node.end_lineno] = (
            [ast.unparse(node) + "\n"] if kept else []
        )
        return "".join(lines)
    if used and references(parse(text, where), {name}):
        return text
    raise AlignError(f"{where}: {name} is not defined, imported or used")


@dataclass(frozen=True)
class Rename(Step):
    """Read another name in place of a name, in some symbols."""

    verb = "rename"
    keys = ("to", "in", "within")
    old: str
    new: str
    file: str
    within: tuple[str, ...]

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        names = (_string(table, "rename"), _string(table, "to"))
        if not all(n.isidentifier() for n in names) or names[0] == names[1]:
            raise AlignError("`rename` and `to` must be two different names")
        return cls(
            names[0],
            names[1],
            _string(table, "in"),
            _strings(table, "within"),
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return (
            f"In `{self.file}`, read `{self.new}` in place of `{self.old}` "
            f"in {_names(self.within)}."
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        for symbol in self.within:
            node = require(text, symbol, where).node
            found = sorted(
                (
                    child
                    for child in ast.walk(node)
                    if isinstance(child, ast.Name) and child.id == self.old
                ),
                key=lambda n: (n.lineno, n.col_offset),
                reverse=True,
            )
            if not found:
                raise AlignError(f"{where}: {symbol} does not read {self.old}")
            lines = text.splitlines(keepends=True)
            for child in found:
                line = lines[child.lineno - 1]
                assert child.end_col_offset is not None
                lines[child.lineno - 1] = (
                    line[: column(line, child.col_offset)]
                    + self.new
                    + line[column(line, child.end_col_offset) :]
                )
            text = "".join(lines)
        build.update(self.file, text)


@dataclass(frozen=True)
class Import(Step):
    """Import names from another module than the one they come from."""

    verb = "import"
    keys = ("module", "in")
    names: tuple[str, ...]
    module: str
    file: str

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(
            _strings(table, "import"),
            _string(table, "module"),
            _string(table, "in"),
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return (
            f"In `{self.file}`, import {_names(self.names)} from "
            f"`{self.module}` instead."
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        missing = set(self.names)
        exported = []
        for name in self.names:
            part = find(text, name, where).part
            if part is not None:
                text = delete(text, part)
                missing.discard(name)
                if not references(parse(text, where), {name}):
                    exported.append(name)
        lines = text.splitlines(keepends=True)
        imports = [
            node
            for node in parse(text, where).body
            if isinstance(node, ast.ImportFrom)
        ]
        for node in reversed(imports):
            module = "." * node.level + (node.module or "")
            kept = [a for a in node.names if a.name not in self.names]
            if len(kept) == len(node.names):
                continue
            if module == self.module:
                raise AlignError(f"{where}: already imported from {module}")
            missing -= {a.name for a in node.names}
            node.names = kept
            assert node.end_lineno is not None
            lines[node.lineno - 1 : node.end_lineno] = (
                [ast.unparse(node) + "\n"] if kept else []
            )
        # A name that a `rename` made the file read is imported too.
        missing = {
            name
            for name in missing
            if not references(parse("".join(lines), where), {name})
        }
        if missing:
            raise AlignError(
                f"{where}: {sorted(missing)} are neither defined, imported "
                "nor read"
            )
        # A definition that the file no longer reads is still read from
        # the module by others, such as the EELS tools, so it is imported
        # as a re-export, which the removal of unused imports keeps.
        names = ", ".join(
            f"{name} as {name}" if name in exported else name
            for name in self.names
        )
        line = f"from {self.module} import {names}"
        build.update(self.file, insert_import("".join(lines), line))


@dataclass(frozen=True)
class Compute(Step):
    """Make an assignment call a function of a module of the package."""

    verb = "compute"
    keys = ("with", "module", "in")
    addressed = ("compute",)
    target: str
    function: str
    module: str
    file: str
    expect: str = ""

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(
            _string(table, "compute"),
            _string(table, "with"),
            _string(table, "module"),
            _string(table, "in"),
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return _expecting(
            f"In `{self.file}`, compute `{self.target}` with "
            f"`{self.function}` of `{self.module}`.",
            (self.target,),
            self.expect,
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        match = re.fullmatch(r"\.(\w+)", self.module)
        if match is None or "/" in self.file or "/" not in self.target:
            raise AlignError(
                f"{where}: `compute` takes a statement of a file of the "
                "top directory and a module beside it, such as `.name`"
            )
        own = f"{match[1]}.py"
        called = require(build.text(own), self.function, build.where(own)).node
        if not isinstance(called, ast.FunctionDef):
            raise AlignError(f"{build.where(own)}: not a function")
        arguments = [a.arg for a in called.args.args]
        part = require(text, self.target, where)
        _check(text, part, self.target, self.expect, where)
        statement = part.node
        outer = require(text, self.target.split("/")[0], where).node
        assert isinstance(outer, ast.FunctionDef)
        if not isinstance(statement, (ast.Assign, ast.AnnAssign)):
            raise AlignError(f"{where}: {self.target} is not an assignment")
        known = {a.arg for a in outer.args.args}
        for node in function_statements(outer):
            if node.lineno < statement.lineno:
                known.update(bound_names(node))
        unknown = [a for a in arguments if a not in known]
        if unknown:
            raise AlignError(
                f"{where}: {self.function} takes {unknown}, which "
                f"{outer.name} does not have at that point"
            )
        assert statement.value is not None
        lines = text.splitlines(keepends=True)
        line = lines[statement.lineno - 1]
        target = (
            statement.targets[-1]
            if isinstance(statement, ast.Assign)
            else statement.annotation
        )
        assert target.end_lineno == statement.lineno
        assert target.end_col_offset is not None
        equals = line.index("=", column(line, target.end_col_offset))
        call = f"{self.function}({', '.join(arguments)})"
        lines[statement.lineno - 1 : statement.end_lineno] = [
            line[: equals + 1] + " " + call + "\n"
        ]
        line = f"from {self.module} import {self.function}"
        build.update(self.file, insert_import("".join(lines), line))


def _implementation(text: str, name: str, where: str) -> tuple[str, str]:
    """Return the file and the function that implement an instruction."""
    entry = require(text, f"op_implementation[Ops.{name}]", where)
    value = ast.unparse(entry.node)
    match = re.fullmatch(r"(\w+)\.(\w+)", value)
    if match is None:
        raise AlignError(f"{where}: unexpected implementation {value}")
    for node in parse(text, where).body:
        if isinstance(node, ast.ImportFrom) and node.level == 1:
            for alias in node.names:
                if (alias.asname or alias.name) == match[1]:
                    return f"vm/instructions/{alias.name}.py", match[2]
    raise AlignError(f"{where}: {match[1]} is not an instructions module")


@dataclass(frozen=True)
class RemoveOpcode(Step):
    """Remove an instruction."""

    verb = "remove-opcode"
    keys = ()
    name: str

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(_string(table, "remove-opcode"))

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return (
            f"Remove the instruction {self.name}: its number, its table "
            "entry, its gas cost and its function."
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(INSTRUCTIONS)
        file, function = _implementation(
            build.text(INSTRUCTIONS), self.name, where
        )
        if is_defined(build.text(file), function, build.where(file)):
            Remove((function,), file, ()).apply(build)
        cost = f"GasCosts.OPCODE_{self.name}"
        if is_defined(build.text(GAS), cost, build.where(GAS)):
            Remove((cost,), GAS, ()).apply(build)
        Remove(
            (f"Ops.{self.name}",), INSTRUCTIONS, ("op_implementation",)
        ).apply(build)


@dataclass(frozen=True)
class TakeOpcode(Step):
    """Take an instruction from another EELS fork."""

    verb = "take-opcode"
    keys = ("from",)
    name: str
    fork: str

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        return cls(_string(table, "take-opcode"), _string(table, "from"))

    def describe(self) -> str:
        """Describe the step in a sentence."""
        return (
            f"Take the instruction {self.name} from {self.fork}: its "
            "number, its table entry, its function and the gas costs it "
            "uses."
        )

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        origin = f"{self.fork}/{INSTRUCTIONS}"
        donor = build.eels.read(self.fork, INSTRUCTIONS, build.package)
        entry = f"op_implementation[Ops.{self.name}]"
        Take((f"Ops.{self.name}", entry), self.fork, INSTRUCTIONS).apply(build)
        cost = f"GasCosts.OPCODE_{self.name}"
        gas = build.eels.read(self.fork, GAS, build.package)
        if is_defined(gas, cost, f"{self.fork}/{GAS}"):
            Take((cost,), self.fork, GAS).apply(build)
        file, function = _implementation(donor, self.name, origin)
        if not is_defined(build.text(file), function, build.where(file)):
            Take((function,), self.fork, file).apply(build)
        # Gas costs that the function uses under other names, such as
        # `GasCosts.OPCODE_MCOPY_BASE`.
        used = require(
            build.eels.read(self.fork, file, build.package),
            function,
            f"{self.fork}/{file}",
        ).node
        costs = sorted(
            {
                f"GasCosts.{node.attr}"
                for node in ast.walk(used)
                if isinstance(node, ast.Attribute)
                and isinstance(node.value, ast.Name)
                and node.value.id == "GasCosts"
            }
        )
        for cost in costs:
            if not is_defined(
                build.text(GAS), cost, build.where(GAS)
            ) and is_defined(gas, cost, f"{self.fork}/{GAS}"):
                Take((cost,), self.fork, GAS).apply(build)


@dataclass(frozen=True)
class Note(Step):
    """Replace or extend the comment above a statement."""

    verb = "note"
    keys = ("on", "in")
    optional = ("mode",)
    text: str
    on: str
    file: str
    append: bool

    @classmethod
    def read(cls, table: dict[str, Any]) -> Step:
        """Build the step from its table."""
        mode = table.get("mode", "replace")
        if mode not in ("replace", "append"):
            raise AlignError('`mode` must be "replace" or "append"')
        return cls(
            _string(table, "note").strip("\n"),
            _string(table, "on"),
            _string(table, "in"),
            mode == "append",
        )

    def describe(self) -> str:
        """Describe the step in a sentence."""
        verb = "extend" if self.append else "replace"
        return f"In `{self.file}`, {verb} the comment above `{self.on}`."

    def apply(self, build: Build) -> None:
        """Apply the step to a package being built."""
        where = build.where(self.file)
        text = build.text(self.file)
        part = require(text, self.on, where)
        if "/" not in self.on:
            raise AlignError(f"{where}: {self.on} is not a statement")
        node = part.node
        assert isinstance(node, ast.stmt)
        if part.start == node.lineno - 1 and not self.append:
            raise AlignError(f"{where}: {self.on} has no comment above it")
        indent = " " * node.col_offset
        comment = [
            f"{indent}# {line}".rstrip() + "\n"
            for line in self.text.split("\n")
        ]
        lines = text.splitlines(keepends=True)
        start = node.lineno - 1 if self.append else part.start
        lines[start : node.lineno - 1] = comment
        build.update(self.file, "".join(lines))


STEPS: dict[str, type[Step]] = {
    step.verb: step
    for step in (
        Files,
        Add,
        Take,
        Adopt,
        Remove,
        Import,
        Rename,
        Compute,
        RemoveOpcode,
        TakeOpcode,
        Note,
    )
}


def read_step(table: object) -> Step:
    """Build a step from an inline table of a recipe."""
    if not isinstance(table, dict):
        raise AlignError(f"a step must be a table: {table!r}")
    verbs = [key for key in table if key in STEPS]
    if len(verbs) != 1:
        raise AlignError(
            f"a step needs exactly one of {sorted(STEPS)}: {table}"
        )
    step = STEPS[verbs[0]]
    allowed = {step.verb, *step.keys, *step.optional}
    if step.addressed:
        allowed.add("expect")
    unknown = sorted(set(table) - allowed)
    missing = sorted(set(step.keys) - set(table))
    if unknown or missing:
        raise AlignError(
            f"step `{step.verb}`: unknown keys {unknown}, missing keys "
            f"{missing}: {table}"
        )
    try:
        read = step.read(table)
        addresses = tuple(
            address
            for key in step.addressed
            for address in (
                table[key] if isinstance(table[key], list) else [table[key]]
            )
        )
        if "expect" not in table:
            if _positional(addresses):
                raise AlignError(
                    "a positional address that changes code needs `expect`"
                )
            return read
        if not _positional(addresses):
            raise AlignError("`expect` needs a positional address")
        expected: Step = replace(
            cast(Any, read), expect=_string(table, "expect")
        )
        return expected
    except AlignError as error:
        raise AlignError(f"step `{step.verb}`: {error}: {table}") from error
