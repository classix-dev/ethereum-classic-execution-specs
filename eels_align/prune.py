"""
Removal of the uses of a removed name.

When a recipe removes a symbol, the code that uses it must go too. The
recipe lists the symbols where uses are expected (`uses-in`), and
`remove_uses` removes them there by fixed rules:

- a type that is one of the members of a union (`A | B`), or of the
  tuple of types of `isinstance`, leaves the union or the tuple, which
  keeps the other members;
- an `elif` branch whose condition reads the name is removed; a use in
  the body of an `elif` branch whose condition does not read it is
  removed by the other rules, or fails, unless the recipe lists the
  symbol in `branches-in`: there, an `elif` branch whose only statement
  reads the name is removed with its condition;
- a simple statement that reads the name is removed, with the comment
  lines directly above it and one blank line after it;
- a variable assigned only by removed statements counts as removed too,
  within its function;
- an `if` without `else` whose condition reads the name is removed;
- a table entry whose key or value reads the name is removed;
- a parameter that is no longer read keeps its place, so that callers do
  not change, and is marked `# noqa: ARG001`.

The listed symbols are functions, tables, and constants whose value is a
union. Any other use fails: a `return`, a loop, an `if` with an `else`, a
block that would be left empty, or a use outside the listed symbols.
"""

from __future__ import annotations

import ast
from collections.abc import Callable
from functools import partial

from .errors import AlignError
from .locate import (
    Part,
    bound_names,
    column,
    find,
    function_statements,
    parse,
    references,
    require,
    statement_part,
    with_trailing_comments,
)

SIMPLE = (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr)


def delete(text: str, part: Part, blank_after: bool = False) -> str:
    """Remove the lines of a part, and a blank line after it if asked."""
    lines = text.splitlines(keepends=True)
    end = part.end
    if blank_after and end < len(lines) and not lines[end].strip():
        end += 1
    del lines[part.start : end]
    return "".join(lines)


def _is_only_statement(function: ast.FunctionDef, node: ast.stmt) -> bool:
    for parent in ast.walk(function):
        for field in ("body", "orelse", "finalbody"):
            body = getattr(parent, field, None)
            if isinstance(body, list) and node in body:
                return len(body) == 1
    return False


def _binds(function: ast.FunctionDef, name: str, skip: ast.stmt) -> bool:
    """Return whether anything other than `skip` binds `name`."""
    arguments = function.args
    if name in {
        a.arg
        for a in arguments.posonlyargs + arguments.args + arguments.kwonlyargs
    }:
        return True
    for node in function_statements(function):
        if node is skip:
            continue
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            if name in bound_names(node):
                return True
        elif isinstance(node, (ast.For, ast.With)) and references(
            node, {name}
        ):
            return True
    return False


def _is_name(node: ast.AST, names: set[str]) -> bool:
    return (isinstance(node, ast.Name) and node.id in names) or (
        isinstance(node, ast.Attribute) and ast.unparse(node) in names
    )


def _union_members(node: ast.AST) -> list[ast.expr] | None:
    """Return the members of a union of names, or None."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left = _union_members(node.left)
        right = _union_members(node.right)
        if left is not None and right is not None:
            return left + right
        return None
    if isinstance(node, (ast.Name, ast.Attribute)):
        return [node]
    return None


def _replace_span(text: str, node: ast.expr, new: str) -> str:
    lines = text.splitlines(keepends=True)
    assert node.end_lineno is not None and node.end_col_offset is not None
    first, last = lines[node.lineno - 1], lines[node.end_lineno - 1]
    head = first[: column(first, node.col_offset)]
    tail = last[column(last, node.end_col_offset) :]
    lines[node.lineno - 1 : node.end_lineno] = [head + new + tail]
    return "".join(lines)


def _prune_member(text: str, scope: ast.AST, names: set[str]) -> str | None:
    """
    Remove a removed type from a union or from the tuple of types of
    `isinstance` in `scope`. Return None when there is none.
    """
    for node in ast.walk(scope):
        members: list[ast.expr] | None = None
        span: ast.expr | None = None
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            members = _union_members(node)
            span = node
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id in ("isinstance", "issubclass")
            and len(node.args) == 2
            and isinstance(node.args[1], ast.Tuple)
        ):
            span = node.args[1]
            members = list(node.args[1].elts)
        if members is None or span is None:
            continue
        kept = [m for m in members if not _is_name(m, names)]
        if len(kept) == len(members):
            continue
        if not kept:
            return None
        separator = " | " if isinstance(span, ast.BinOp) else ", "
        new = separator.join(ast.unparse(m) for m in kept)
        if isinstance(span, ast.Tuple) and len(kept) > 1:
            new = f"({new})"
        return _replace_span(text, span, new)
    return None


def _elif_branch(
    function: ast.FunctionDef, node: ast.stmt, names: set[str]
) -> ast.If | None:
    """
    Return the `elif` branch that `node` is, when its condition reads one
    of `names`.
    """
    if not isinstance(node, ast.If) or not references(node.test, names):
        return None
    for parent in ast.walk(function):
        if (
            isinstance(parent, ast.If)
            and len(parent.orelse) == 1
            and parent.orelse[0] is node
        ):
            return node
    return None


def _branch_of(function: ast.FunctionDef, node: ast.stmt) -> ast.If | None:
    """Return the `elif` branch whose only statement is `node`."""
    for parent in ast.walk(function):
        if not isinstance(parent, ast.If) or len(parent.orelse) != 1:
            continue
        branch = parent.orelse[0]
        if isinstance(branch, ast.If) and branch.body == [node]:
            return branch
    return None


def _delete_branch(text: str, branch: ast.If) -> str:
    """Remove the condition and the body of an `elif` branch."""
    lines = text.splitlines(keepends=True)
    if not lines[branch.lineno - 1].lstrip().startswith("elif"):
        raise AlignError(f"line {branch.lineno}: not an `elif` branch")
    end = branch.body[-1].end_lineno
    assert end is not None
    end = with_trailing_comments(lines, end, branch.col_offset)
    del lines[branch.lineno - 1 : end]
    return "".join(lines)


def _prune_function(
    text: str,
    symbol: str,
    names: set[str],
    where: str,
    branches: list[str] | None = None,
) -> str | None:
    """
    Remove one use in a function. Return None when there is none. When
    `branches` is given, an `elif` branch whose only statement reads one
    of `names` is removed, and `symbol` is added to `branches`.
    """
    function = require(text, symbol, where).node
    assert isinstance(function, ast.FunctionDef)
    lines = text.splitlines()
    for node in function_statements(function):
        header: ast.AST = node
        if isinstance(node, (ast.If, ast.While)):
            header = node.test
        elif isinstance(node, ast.For):
            header = node.iter
        elif isinstance(node, ast.With):
            header = ast.Tuple(elts=[i.context_expr for i in node.items])
        if not references(header, names):
            continue
        pruned = _prune_member(text, header, names)
        if pruned is not None:
            return pruned
        branch = _elif_branch(function, node, names)
        if branch is not None:
            return _delete_branch(text, branch)
        if branches is not None:
            branch = _branch_of(function, node)
            if branch is not None:
                branches.append(symbol)
                return _delete_branch(text, branch)
        line = f"{where}: {symbol}, line {node.lineno}"
        removable = isinstance(node, SIMPLE) or (
            isinstance(node, ast.If) and not node.orelse
        )
        if not removable:
            raise AlignError(
                f"{line}: cannot remove a use of {sorted(names)} in a "
                f"`{type(node).__name__.lower()}` statement"
            )
        if _is_only_statement(function, node):
            raise AlignError(f"{line}: removing it leaves an empty block")
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            for name in bound_names(node):
                if not _binds(function, name, node):
                    names.add(name)
        return delete(text, statement_part(node, lines, ""), blank_after=True)
    return None


def _prune_table(
    text: str, symbol: str, names: set[str], where: str
) -> str | None:
    """Remove one entry of a table. Return None when none uses `names`."""
    node = require(text, symbol, where).node
    table = getattr(node, "value", None)
    assert isinstance(table, ast.Dict)
    for key in table.keys:
        assert key is not None
        entry = require(text, f"{symbol}[{ast.unparse(key)}]", where)
        if references(key, names) or references(entry.node, names):
            return delete(text, entry)
    return None


def _prune_constant(
    text: str, symbol: str, names: set[str], where: str
) -> str | None:
    """Remove one member of a union constant. Return None when none."""
    node = require(text, symbol, where).node
    pruned = _prune_member(text, node, names)
    if pruned is None and references(node, names):
        raise AlignError(f"{where}: {symbol} would be left empty")
    return pruned


def _mark_unused_parameters(
    text: str, before: str, symbol: str, where: str
) -> str:
    """Mark the parameters of a function that the removal left unread."""
    old = require(before, symbol, where).node
    new = require(text, symbol, where).node
    assert isinstance(old, ast.FunctionDef) and isinstance(
        new, ast.FunctionDef
    )
    lines = text.splitlines(keepends=True)
    for argument in new.args.posonlyargs + new.args.args + new.args.kwonlyargs:
        name = {argument.arg}
        was_read = any(references(s, name) for s in old.body)
        if not was_read or any(references(s, name) for s in new.body):
            continue
        index = argument.lineno - 1
        line = lines[index].rstrip("\n")
        if argument.lineno != argument.end_lineno or not line.endswith(","):
            raise AlignError(
                f"{where}: {symbol}: parameter {argument.arg} is no longer "
                "read and is not on a line of its own"
            )
        lines[index] = f"{line}  # noqa: ARG001\n"
    return "".join(lines)


def remove_uses(
    text: str,
    names: list[str],
    scopes: list[str],
    where: str,
    original: str | None = None,
    branches: tuple[str, ...] = (),
) -> str:
    """
    Remove the uses of `names` in the symbols `scopes` of a file, and fail
    if the file still reads one of them. `original` is the file before
    the definitions of `names` were removed, when that was in a function.
    In the functions `branches`, an `elif` branch whose only statement
    reads one of `names` is removed, and each must have one.
    """
    taken: list[str] = []
    for symbol in scopes:
        before = text
        unpruned = original or text
        removed = set(names)
        node = require(text, symbol, where).node
        is_function = isinstance(node, ast.FunctionDef)
        value = getattr(node, "value", None)
        prune: Callable[[str, str, set[str], str], str | None]
        if is_function:
            prune = partial(
                _prune_function,
                branches=taken if symbol in branches else None,
            )
        elif isinstance(value, ast.Dict):
            prune = _prune_table
        elif value is not None and _union_members(value) is not None:
            prune = _prune_constant
        else:
            raise AlignError(
                f"{where}: uses can be removed in a function, a table or a "
                f"union, and {symbol} is none of them"
            )
        while (pruned := prune(text, symbol, removed, where)) is not None:
            text = pruned
        if text == before:
            raise AlignError(f"{where}: {symbol} does not use {names}")
        if is_function:
            text = _mark_unused_parameters(text, unpruned, symbol, where)
            if references(require(text, symbol, where).node, removed):
                raise AlignError(
                    f"{where}: {symbol} still reads one of {sorted(removed)}"
                )
    missing = [symbol for symbol in branches if symbol not in taken]
    if missing:
        raise AlignError(
            f"{where}: {', '.join(missing)} has no `elif` branch whose only "
            f"statement reads one of {names}"
        )
    tree = parse(text, where)
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and not isinstance(
            node, (ast.FunctionDef, ast.ClassDef)
        ):
            if references(node, set(names)):
                raise AlignError(
                    f"{where}: line {node.lineno} still uses one of {names}; "
                    "list its symbol in `uses-in` or remove it"
                )
    return text


def is_defined(text: str, address: str, where: str) -> bool:
    """Return whether an address names a part of a file."""
    return find(text, address, where).part is not None
