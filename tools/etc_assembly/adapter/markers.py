"""Validity markers and skip marks of the test functions."""

from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path
from typing import Any

from ..layout import AssemblyError, Layout
from .source import (
    Edit,
    definition,
    dotted,
    last_name,
    offsets,
    replace,
    span,
    string_value,
    suite_file,
)

MARKERS = (
    "valid_from",
    "valid_until",
    "valid_before",
    "valid_at",
    "valid_at_transition_to",
)
# Markers that bound a test from above. A bound given by an Ethereum fork
# leaves out every Ethereum Classic fork, so it must always be mapped.
UPPER_BOUND_MARKERS = ("valid_until", "valid_before")
# The first fork of Ethereum Classic, which it shares with Ethereum. A test
# file without a validity marker applies to every fork, from this one on.
FIRST_FORK = "Frontier"


def marker_calls(tree: ast.AST, names: tuple[str, ...]) -> list[ast.Call]:
    """
    Return the calls of a validity marker anywhere in `tree`: `valid_from(`
    or `pytest.mark.valid_from(`, for the marker names given.
    """
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and last_name(node.func) in names
    ]


def decorators_of_test(
    base: Path, entry: dict[str, Any], key: str, where: str
) -> tuple[str, str, ast.Module, list[ast.expr]]:
    """
    Read the file of an entry that names one test, and return its text,
    the test, the parsed module and the decorators of the test. The entry
    must give a reason.
    """
    file, test = entry["file"], entry["test"]
    if not entry.get("reason"):
        raise AssemblyError(f"{where}: {key} of {test} needs a reason")
    text = suite_file(base, file, f"the {key} of {test}", where).read_text()
    tree = ast.parse(text)
    node = definition(tree, test)
    if node is None:
        raise AssemblyError(
            f"{where}: {file} has no test {test}; the {key} is stale"
        )
    return text, test, tree, node.decorator_list


def decorator_lines(
    text: str, decorator: ast.expr, what: str, where: str
) -> tuple[list[str], int, int]:
    """
    Return the lines of `text` and the span of lines of a decorator, which
    must be alone on its lines.
    """
    assert decorator.end_lineno is not None
    lines = text.splitlines(keepends=True)
    first, last = decorator.lineno - 1, decorator.end_lineno
    if "".join(lines[first:last]).strip() != (
        f"@{ast.get_source_segment(text, decorator)}"
    ):
        raise AssemblyError(f"{where}: {what} is on a line with other code")
    return lines, first, last


def marker(decorators: list[ast.expr], kind: str, fork: str) -> list[ast.expr]:
    """Return the decorators that are the marker `kind` with only `fork`."""
    return [
        decorator
        for decorator in decorators
        if isinstance(decorator, ast.Call)
        and dotted(decorator.func) == f"pytest.mark.{kind}"
        and len(decorator.args) == 1
        and not decorator.keywords
        and isinstance(decorator.args[0], ast.Constant)
        and decorator.args[0].value == fork
    ]


def drop_bound(base: Path, entry: dict[str, Any], where: str) -> None:
    """
    Remove one upper bound marker, `valid_until` or `valid_before`, from
    the decorators of one test function or class.
    """
    file = entry["file"]
    kinds = [kind for kind in UPPER_BOUND_MARKERS if kind in entry]
    if len(kinds) != 1:
        raise AssemblyError(
            f"{where}: drop_bound of {entry['test']} must name exactly one "
            f"of {', '.join(UPPER_BOUND_MARKERS)}"
        )
    kind = kinds[0]
    bound = entry[kind]
    text_marker = f'{kind}("{bound}")'
    text, test, _, decorators = decorators_of_test(
        base, entry, "drop_bound", where
    )
    matches = marker(decorators, kind, bound)
    if len(matches) != 1:
        raise AssemblyError(
            f"{where}: {test} in {file} has no marker {text_marker}; the "
            "drop_bound is stale"
        )
    lines, first, last = decorator_lines(
        text, matches[0], f"{text_marker} of {test} in {file}", where
    )
    del lines[first:last]
    (base / file).write_text("".join(lines))


def unskip(base: Path, entry: dict[str, Any], where: str) -> None:
    """
    Remove from one test a skip mark that the upstream file defines as a
    module constant, such as `SKIP = pytest.mark.skip(reason=...)`, and
    applies as the decorator `@SKIP`. The test is then filled, and its
    results are checked as for any other test.
    """
    file, mark = entry["file"], entry["mark"]
    text, test, tree, decorators = decorators_of_test(
        base, entry, "unskip", where
    )
    defined = any(
        isinstance(node, ast.Assign)
        and [dotted(t) for t in node.targets] == [mark]
        and isinstance(node.value, ast.Call)
        and dotted(node.value.func) == "pytest.mark.skip"
        for node in tree.body
    )
    if not defined:
        raise AssemblyError(
            f"{where}: {file} does not define {mark} as a pytest.mark.skip; "
            "the unskip is stale"
        )
    matches = [d for d in decorators if dotted(d) == mark]
    if len(matches) != 1:
        raise AssemblyError(
            f"{where}: {test} in {file} is not marked {mark}; the unskip is "
            "stale"
        )
    lines, first, last = decorator_lines(
        text, matches[0], f"@{mark} of {test} in {file}", where
    )
    del lines[first:last]
    (base / file).write_text("".join(lines))


def move_start(
    layout: Layout, base: Path, entry: dict[str, Any], where: str
) -> None:
    """
    Make one test start at another fork: replace the fork of its
    `valid_from` marker, given by `valid_from`, with `to`, a fork that
    Ethereum Classic has run. For a test whose upstream start is not the
    fork of a change it needs.
    """
    file, upstream, to = entry["file"], entry["valid_from"], entry["to"]
    text, test, _, decorators = decorators_of_test(
        base, entry, "move_start", where
    )
    if not layout.is_etc_fork(to):
        raise AssemblyError(
            f"{where}: move_start of {test} names {to}, not a fork of "
            "Ethereum Classic"
        )
    matches = marker(decorators, "valid_from", upstream)
    if len(matches) != 1:
        raise AssemblyError(
            f"{where}: {test} in {file} has no marker "
            f'valid_from("{upstream}"); the move_start is stale'
        )
    (found,) = matches
    assert isinstance(found, ast.Call)
    decorator_lines(text, found, f"the valid_from of {test} in {file}", where)
    start, end = span(text, offsets(text), found.args[0])
    (base / file).write_text(replace(text, [(start, end, f'"{to}"')]))


def rewrite_markers(
    layout: Layout, files: list[Path], markers: dict[str, str], where: str
) -> None:
    """
    Point fork markers at ETC forks: the first argument of a validity
    marker call. Every mapping must name a fork of Ethereum Classic and
    be used.
    """
    for upstream_fork, etc_fork in markers.items():
        if not layout.is_etc_fork(etc_fork):
            raise AssemblyError(
                f"{where}: markers maps {upstream_fork} to {etc_fork}, not "
                "a fork of Ethereum Classic"
            )
        count = 0
        for path in files:
            text = path.read_text()
            starts = offsets(text)
            edits: list[Edit] = []
            for call in marker_calls(ast.parse(text), MARKERS):
                if call.args and string_value(call.args[0]) == upstream_fork:
                    start, end = span(text, starts, call.args[0])
                    edits.append((start, end, f'"{etc_fork}"'))
            if edits:
                path.write_text(replace(text, edits))
                count += len(edits)
        if count == 0:
            raise AssemblyError(
                f"{where}: no marker names {upstream_fork}; "
                "the mapping is stale"
            )


def load_lowering(layout: Layout, table_rel: str) -> dict[str, Any]:
    """Read the table of the `lowered` key, a TOML file of this repository."""
    with open(layout.root / table_rel, "rb") as f:
        return tomllib.load(f)


def apply_lowering(
    layout: Layout,
    base: Path,
    files: list[Path],
    table: dict[str, Any],
    name: str,
    where: str,
) -> list[Path]:
    """
    Apply a table of the fork of Ethereum Classic each test file applies
    from: Frontier, Homestead, or an Ethereum Classic fork.

    `table` has two tables, keyed by test file path relative to the suite:
    `start`, the fork from which the file is filled, and `left_out`, files
    not filled, with the reason. `name` is where it was read from, for
    messages. In a started file every `valid_from` names the start fork and
    upper bounds are removed; left out files are deleted. Both find the
    markers as `marker_calls` does, the form the audit checks; an upper
    bound that is not a decorator of a test or class cannot be removed and
    fails. Every test file
    of the suite must be in exactly one of the tables, and every entry must
    name a test file of the suite. A file without a `valid_from` marker
    applies to every fork, so it may only start at Frontier, the first fork
    of Ethereum Classic. Return the files that remain.
    """
    start: dict[str, str] = table.get("start", {})
    left_out: dict[str, str] = table.get("left_out", {})
    tests = {
        path.relative_to(base).as_posix(): path
        for path in files
        if path.name.startswith("test_")
    }
    problems = [
        f"{rel} is not in {name}"
        for rel in sorted(tests)
        if rel not in start and rel not in left_out
    ]
    problems += [
        f"{name} lists {rel}, which is not a test file of the suite"
        for rel in sorted({*start, *left_out})
        if rel not in tests
    ]
    problems += [
        f"{name} both starts and leaves out {rel}"
        for rel in sorted(set(start) & set(left_out))
    ]
    problems += [
        f"{name} starts {rel} at {fork}, not a fork of Ethereum Classic"
        for rel, fork in sorted(start.items())
        if not layout.is_etc_fork(fork)
    ]
    if problems:
        raise AssemblyError(f"{where}: " + "; ".join(problems))
    for rel in left_out:
        tests[rel].unlink()
    for rel, fork in start.items():
        path = tests[rel]
        text = path.read_text()
        starts = offsets(text)
        tree = ast.parse(text)
        edits: list[Edit] = []
        count = 0
        for call in marker_calls(tree, ("valid_from",)):
            argument = call.args[0] if len(call.args) == 1 else None
            value = string_value(argument) if argument is not None else None
            if (
                argument is not None
                and value is not None
                and re.fullmatch(r"\w+", value)
                and not call.keywords
            ):
                begin, end = span(text, starts, argument)
                edits.append((begin, end, f'"{fork}"'))
                count += 1
        if count == 0 and fork != FIRST_FORK:
            raise AssemblyError(
                f"{where}: {rel} has no valid_from marker, so it cannot "
                f"start at {fork}"
            )
        owners = {
            id(decorator): node
            for node in ast.walk(tree)
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            )
            for decorator in node.decorator_list
        }
        for call in marker_calls(tree, UPPER_BOUND_MARKERS):
            owner = owners.get(id(call))
            if owner is None:
                shown = ast.get_source_segment(text, call)
                raise AssemblyError(
                    f"{where}: {rel} has the upper bound `{shown}` outside "
                    "the decorators of a test, which the table cannot remove"
                )
            _, first, last = decorator_lines(
                text,
                call,
                f"the upper bound of {owner.name} in {rel}",
                where,
            )
            edits.append((starts[first], starts[last], ""))
        path.write_text(replace(text, edits))
    return [path for path in files if path.exists()]
