"""
Addresses of parts of a Python file.

A recipe names what it changes with an address, never with a code fragment:

    NAME                a top-level function, class or constant
    Class.NAME          a member of a top-level class
    TABLE[key]          the entry of a top-level dictionary with that key
    function/NAME       the assignment to NAME inside a function
    function/return     the `return` statement of a function; likewise
                        `if`, `for`, `while`, `with`, `raise` and `assert`
    function/if#2       the second such statement, when there are several

An address resolves to the whole lines of the part. A constant includes the
string that documents it. A statement inside a function includes the
comment lines directly above it. A function or a class includes the
comment lines that end its body, indented deeper than its `def`.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass

from .errors import AlignError

ADDRESS = re.compile(
    r"(?P<symbol>[A-Za-z_]\w*)"
    r"(?:\.(?P<member>[A-Za-z_]\w*))?"
    r"(?:\[(?P<key>[^\]]+)\])?"
    r"(?:/(?P<statement>[A-Za-z_]\w*)(?:#(?P<index>[1-9]\d*))?)?"
)

STATEMENT_KINDS: dict[str, type[ast.stmt]] = {
    "return": ast.Return,
    "if": ast.If,
    "for": ast.For,
    "while": ast.While,
    "with": ast.With,
    "raise": ast.Raise,
    "assert": ast.Assert,
}


@dataclass(frozen=True)
class Part:
    """A part of a file: its name among its siblings, and its lines."""

    name: str
    start: int
    """Index of the first line."""
    end: int
    """Index after the last line."""
    node: ast.AST


@dataclass(frozen=True)
class Found:
    """The result of resolving an address."""

    part: Part | None
    """The part, or None when the address names nothing."""
    siblings: tuple[Part, ...]
    """The named parts of the container, in order. Empty for statements."""


def parse(text: str, where: str) -> ast.Module:
    """Parse a file, failing with the name of the file."""
    try:
        return ast.parse(text)
    except SyntaxError as error:
        raise AlignError(f"{where}: invalid Python: {error}") from error


def bound_names(node: ast.stmt) -> list[str]:
    """Return the names a definition or simple assignment binds."""
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)]
    if isinstance(node, (ast.AnnAssign, ast.AugAssign)) and isinstance(
        node.target, ast.Name
    ):
        return [node.target.id]
    return []


def column(line: str, offset: int) -> int:
    """
    Return the index in `line` of a column that `ast` gives, which counts
    UTF-8 bytes and not characters.
    """
    return len(line.encode()[:offset].decode())


def _is_string(node: ast.stmt | None) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _last_line(node: ast.AST) -> int:
    end = getattr(node, "end_lineno", None)
    assert isinstance(end, int)
    return end


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def with_trailing_comments(lines: list[str], end: int, indent: int) -> int:
    """
    Return the end of a part whose last statement ends at `end` (an index
    after its last line) and which starts at column `indent`: it extends
    over the comment lines after it that are indented deeper than `indent`,
    which belong to its body. The blank lines after the last of them, and
    the comments at `indent` or lower, which belong to what follows, are
    left out.
    """
    last = end
    for number in range(end, len(lines)):
        line = lines[number]
        if not line.strip():
            continue
        if not line.lstrip().startswith("#") or _indent(line) <= indent:
            break
        last = number + 1
    return last


def body_parts(
    body: list[ast.stmt], lines: list[str] | None = None
) -> tuple[Part, ...]:
    """
    Return the named statements of a module or class body. With the
    `lines` of the file, a function or a class includes the comment lines
    that end its body.
    """
    parts: list[Part] = []
    for index, node in enumerate(body):
        names = bound_names(node)
        if not names:
            continue
        start = node.lineno - 1
        decorators = getattr(node, "decorator_list", [])
        if decorators:
            start = decorators[0].lineno - 1
        end = _last_line(node)
        if lines is not None and isinstance(
            node, (ast.FunctionDef, ast.ClassDef)
        ):
            end = with_trailing_comments(lines, end, node.col_offset)
        following = body[index + 1] if index + 1 < len(body) else None
        if not isinstance(node, (ast.FunctionDef, ast.ClassDef)) and (
            following is not None and _is_string(following)
        ):
            end = _last_line(following)
        parts.extend(Part(name, start, end, node) for name in names)
    return tuple(parts)


def _table_parts(
    table: ast.Dict, lines: list[str], where: str
) -> tuple[Part, ...]:
    parts = []
    for key, value in zip(table.keys, table.values, strict=True):
        if key is None:
            raise AlignError(f"{where}: a table with `**` is not supported")
        start, end = key.lineno - 1, _last_line(value)
        assert value.end_col_offset is not None
        before = lines[start][: column(lines[start], key.col_offset)]
        last = lines[end - 1]
        after = last[column(last, value.end_col_offset) :]
        if before.strip() or after.strip().rstrip(",").strip():
            raise AlignError(
                f"{where}: entry {ast.unparse(key)} shares its lines"
            )
        parts.append(Part(ast.unparse(key), start, end, value))
    return tuple(parts)


def function_statements(function: ast.FunctionDef) -> list[ast.stmt]:
    """
    Return every statement inside a function, in source order, those of
    nested blocks included: `function/if#2` is the second `if` of the
    function, counted through nested blocks.
    """
    found = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.stmt) and node is not function
    ]
    return sorted(found, key=lambda node: (node.lineno, node.col_offset))


def statement_part(node: ast.stmt, lines: list[str], name: str) -> Part:
    """Return a statement with the comment lines directly above it."""
    start = node.lineno - 1
    while start > 0 and lines[start - 1].strip().startswith("#"):
        start -= 1
    return Part(name, start, _last_line(node), node)


def _statement(
    function: ast.FunctionDef,
    name: str,
    index: str | None,
    lines: list[str],
    where: str,
) -> Part | None:
    kind = STATEMENT_KINDS.get(name)
    matches = [
        node
        for node in function_statements(function)
        if (isinstance(node, kind) if kind else name in bound_names(node))
    ]
    if index is not None:
        if int(index) > len(matches):
            return None
        return statement_part(matches[int(index) - 1], lines, name)
    if len(matches) > 1:
        raise AlignError(
            f"{where}: {len(matches)} statements match, add #1, #2, ..."
        )
    return statement_part(matches[0], lines, name) if matches else None


def find(text: str, address: str, where: str) -> Found:
    """Resolve an address in a file. `where` names the file in errors."""
    match = ADDRESS.fullmatch(address)
    if match is None:
        raise AlignError(f"{where}: invalid address {address!r}")
    where = f"{where}: {address}"
    lines = text.splitlines()
    top = body_parts(parse(text, where).body, lines)
    symbol = next((p for p in top if p.name == match["symbol"]), None)
    member, key, statement = match["member"], match["key"], match["statement"]
    if member is None and key is None and statement is None:
        return Found(symbol, top)
    if symbol is None:
        raise AlignError(f"{where}: no top-level symbol {match['symbol']}")
    node = symbol.node
    if member is not None:
        if not isinstance(node, ast.ClassDef) or key or statement:
            raise AlignError(f"{where}: {match['symbol']} is not a class")
        members = body_parts(node.body, lines)
        return Found(
            next((p for p in members if p.name == member), None), members
        )
    if key is not None:
        value = getattr(node, "value", None)
        if not isinstance(value, ast.Dict) or statement:
            raise AlignError(f"{where}: {match['symbol']} is not a table")
        entries = _table_parts(value, lines, where)
        wanted = ast.unparse(ast.parse(key, mode="eval").body)
        return Found(
            next((p for p in entries if p.name == wanted), None), entries
        )
    assert statement is not None
    if not isinstance(node, ast.FunctionDef):
        raise AlignError(f"{where}: {match['symbol']} is not a function")
    return Found(_statement(node, statement, match["index"], lines, where), ())


def require(text: str, address: str, where: str) -> Part:
    """Resolve an address that must name a part."""
    part = find(text, address, where).part
    if part is None:
        raise AlignError(f"{where}: {address} not found")
    return part


def references(node: ast.AST, names: set[str]) -> bool:
    """
    Return whether `node` reads one of `names`. A name with a dot, such as
    `Ops.PUSH0`, matches that attribute of that name.
    """
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and child.id in names:
            return True
        if isinstance(child, ast.Attribute) and ast.unparse(child) in names:
            return True
    return False


def insert_import(text: str, line: str) -> str:
    """Return a file with import lines added after its last import."""
    last = 0
    for node in ast.parse(text).body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            assert node.end_lineno is not None
            last = node.end_lineno
    lines = text.splitlines(keepends=True)
    lines[last:last] = [line + "\n"]
    return "".join(lines)
