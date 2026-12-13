"""
Positions in Python source, found with `ast`. Rewrites are text edits at
the positions of syntax nodes, so a comment or a string that looks like
code is never matched.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

from ..layout import AssemblyError

FunctionNode = ast.FunctionDef | ast.AsyncFunctionDef
Edit = tuple[int, int, str]


def suite_file(base: Path, file: str, what: str, where: str) -> Path:
    """
    Return a file of a copied suite that an entry names, failing with the
    entry when the suite has no such file.
    """
    path = base / file
    if not path.is_file():
        raise AssemblyError(
            f"{where}: {what} names {file}, which the suite does not have; "
            "the entry is stale"
        )
    return path


def offsets(text: str) -> list[int]:
    """Return the offset in `text` at which each line starts."""
    return [0, *(m.end() for m in re.finditer("\n", text)), len(text)]


def offset(text: str, starts: list[int], line: int, column: int) -> int:
    """
    Return the offset in `text` of a position given by `ast`: a line
    counted from 1 and a column counted in UTF-8 bytes.
    """
    start = starts[line - 1]
    head = text[start : starts[line]].encode()[:column]
    return start + len(head.decode())


def span(text: str, starts: list[int], node: ast.expr) -> tuple[int, int]:
    """Return the offsets in `text` where `node` starts and ends."""
    assert node.end_lineno is not None and node.end_col_offset is not None
    return (
        offset(text, starts, node.lineno, node.col_offset),
        offset(text, starts, node.end_lineno, node.end_col_offset),
    )


def replace(text: str, edits: list[Edit]) -> str:
    """Replace pieces of `text`, given as (start, end, replacement)."""
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[end:]
    return text


def definition(
    tree: ast.Module, address: str
) -> FunctionNode | ast.ClassDef | None:
    """
    Find a function or class by address: its name, or the names of the
    classes that enclose it and its own, joined by dots.
    """
    body: list[ast.stmt] = tree.body
    found: FunctionNode | ast.ClassDef | None = None
    for name in address.split("."):
        found = next(
            (
                node
                for node in body
                if isinstance(
                    node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                )
                and node.name == name
            ),
            None,
        )
        if found is None:
            return None
        body = found.body
    return found


def dotted(node: ast.expr) -> str | None:
    """Return `a.b.c` for a name or a chain of attributes, else None."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        head = dotted(node.value)
        return None if head is None else f"{head}.{node.attr}"
    return None


def last_name(node: ast.expr) -> str | None:
    """Return `c` for `c` and for `a.b.c`, else None."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def top_level_names(tree: ast.Module) -> set[str]:
    """Names that a module defines or imports at its top level."""
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.ClassDef | ast.FunctionDef):
            names.add(node.name)
        elif isinstance(node, ast.Import | ast.ImportFrom):
            names.update(
                (alias.asname or alias.name).split(".")[0]
                for alias in node.names
            )
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            targets = (
                node.targets if isinstance(node, ast.Assign) else [node.target]
            )
            names.update(
                target.id for target in targets if isinstance(target, ast.Name)
            )
    return names


def string_value(node: ast.expr) -> str | None:
    """Return the value of a string literal, else None."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None
