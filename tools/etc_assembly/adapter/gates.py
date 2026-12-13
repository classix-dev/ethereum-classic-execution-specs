"""Comparisons of the fork under test with Ethereum forks."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

from ..layout import SHARED_FORKS, AssemblyError, Layout
from .source import (
    Edit,
    FunctionNode,
    definition,
    dotted,
    offsets,
    replace,
    span,
    suite_file,
)

ORDER = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}
COMPARISON = {**ORDER, ast.Eq: "==", ast.NotEq: "!="}
# For `fork OP Fork` (the subject first) and `Fork OP fork`: what the
# comparison means by EIP. True: the fork has the EIP. False: it does not.
SUBJECT_FIRST = {ast.GtE: True, ast.Lt: False}
SUBJECT_LAST = {ast.LtE: True, ast.Gt: False}
FORK_NAME = re.compile(r"[A-Z]\w*")
# A condition that is only the comparison: `if`, `elif` or `while`, a colon.
CONDITION_HEAD = re.compile(r"\s*(?:if|elif|while)\s+")
CONDITION_TAIL = re.compile(r"\s*:\s*(?:#.*)?")


def is_subject(node: ast.expr) -> bool:
    """Whether a node is the fork under test: `fork` or `x.fork`."""
    name = dotted(node)
    return name is not None and name.rsplit(".", 1)[-1] == "fork"


def rewrite_gates(
    layout: Layout, files: list[Path], gates: dict[str, int], where: str
) -> None:
    """
    Replace comparisons with an upstream fork by checks of the EIP it stands
    for: `fork >= Fork` and `Fork <= fork` become `fork.is_eip_enabled(N)`,
    `fork < Fork` and `Fork > fork` become `not fork.is_eip_enabled(N)`.
    A chained comparison with a gated fork, such as
    `Byzantium <= fork < Berlin`, is first split into two comparisons
    joined by `and`. Other comparisons with a gated fork fail. Every gate
    must name an EIP that has a class in the framework, and be used.
    """
    for upstream_fork, eip in gates.items():
        if not layout.has_eip_class(eip):
            raise AssemblyError(
                f"{where}: the gate of {upstream_fork} names EIP-{eip}, "
                "which has no class in the framework"
            )
    counts = dict.fromkeys(gates, 0)
    for path in files:
        text = path.read_text()
        starts = offsets(text)
        edits: list[Edit] = []
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Compare):
                edit = _gate_edit(
                    text, starts, node, gates, counts, path, where
                )
                if edit is not None:
                    edits.append(edit)
        if edits:
            path.write_text(replace(text, edits))
    for upstream_fork, count in counts.items():
        if count == 0:
            raise AssemblyError(
                f"{where}: no comparison with {upstream_fork}; "
                "the gate is stale"
            )


def _gate_edit(
    text: str,
    starts: list[int],
    node: ast.Compare,
    gates: dict[str, int],
    counts: dict[str, int],
    path: Path,
    where: str,
) -> Edit | None:
    """Return the edit of one comparison, if it names a gated fork."""
    operands = [node.left, *node.comparators]
    names = [
        operand.id if isinstance(operand, ast.Name) else None
        for operand in operands
    ]
    gated = [name in gates for name in names]
    if not any(gated) or not any(is_subject(o) for o in operands):
        return None
    begin, end = span(text, starts, node)
    if len(operands) == 2:
        left, right = operands
        rewritten = _gate_pair(
            text, starts, left, node.ops[0], right, gates, counts, path, where
        )
        return None if rewritten is None else (begin, end, rewritten)
    if (
        len(operands) == 3
        and is_subject(operands[1])
        and all(type(op) in ORDER for op in node.ops)
        and all(
            name is not None and FORK_NAME.fullmatch(name)
            for name in (names[0], names[2])
        )
    ):
        sides = [
            (operands[0], node.ops[0], operands[1]),
            (operands[1], node.ops[1], operands[2]),
        ]
        halves = [
            _gate_pair(
                text, starts, left, op, right, gates, counts, path, where
            )
            or f"{_source(text, starts, left)} {ORDER[type(op)]} "
            f"{_source(text, starts, right)}"
            for left, op, right in sides
        ]
        pair = " and ".join(halves)
        whole = _is_whole_condition(text, begin, end)
        return (begin, end, pair if whole else f"({pair})")
    shown = text[begin:end]
    raise AssemblyError(
        f"{where}: {path.name} has the chained comparison `{shown}`, "
        "which cannot be split"
    )


def _source(text: str, starts: list[int], node: ast.expr) -> str:
    begin, end = span(text, starts, node)
    return text[begin:end]


def _gate_pair(
    text: str,
    starts: list[int],
    left: ast.expr,
    op: ast.cmpop,
    right: ast.expr,
    gates: dict[str, int],
    counts: dict[str, int],
    path: Path,
    where: str,
) -> str | None:
    """
    Return the check that replaces `left op right` when one side is the
    fork under test and the other a gated fork, None when it is neither.
    """
    if is_subject(left) and isinstance(right, ast.Name) and right.id in gates:
        subject, name, table = left, right.id, SUBJECT_FIRST
    elif is_subject(right) and isinstance(left, ast.Name) and left.id in gates:
        subject, name, table = right, left.id, SUBJECT_LAST
    else:
        return None
    kind = type(op)
    if kind not in table:
        shown = (
            f"{_source(text, starts, left)} {COMPARISON.get(kind, '?')} "
            f"{_source(text, starts, right)}"
        )
        raise AssemblyError(
            f"{where}: {path.name} compares with {name} as `{shown}`, "
            "which has no meaning by EIP; skip the test"
        )
    counts[name] += 1
    check = f"{_source(text, starts, subject)}.is_eip_enabled({gates[name]})"
    return check if table[kind] else f"not {check}"


def _is_whole_condition(text: str, begin: int, end: int) -> bool:
    """Whether the comparison is the whole condition of an `if` line."""
    line_start = text.rfind("\n", 0, begin) + 1
    line_end = text.find("\n", end)
    line_end = len(text) if line_end < 0 else line_end
    if "\n" in text[begin:end]:
        return False
    return bool(
        CONDITION_HEAD.fullmatch(text[line_start:begin])
        and CONDITION_TAIL.fullmatch(text[end:line_end])
    )


# Keys of a variable_gate entry, and of one of its sites.
VARIABLE_GATE_KEYS = {"file", "in", "variable", "eips", "sites"}
SITE_KEYS = {"file", "in", "eip"}


def gate_operand(node: ast.expr, variable: str) -> str | None:
    """
    Classify one side of a comparison: "fork" for the fork under test
    (`fork` or an attribute named `fork`), "variable" for a name or an
    attribute called `variable`, else None.
    """
    name = dotted(node)
    if name is None:
        return None
    last = name.rsplit(".", 1)[-1]
    if last == "fork":
        return "fork"
    if last == variable:
        return "variable"
    return None


def apply_variable_gate(
    layout: Layout,
    base: Path,
    files: list[Path],
    entry: dict[str, Any],
    where: str,
) -> None:
    """
    Compare the fork under test by EIP with an Ethereum fork held in a
    variable.

    In the function `in` of `file`, `fork < VARIABLE` and `VARIABLE > fork`
    become `not fork.is_eip_enabled(N)`, and `fork >= VARIABLE` and
    `VARIABLE <= fork` become `fork.is_eip_enabled(N)`, where N is the EIP
    that the fork in the variable stands for, looked up in `eips` by its
    name when the test runs. Frontier and Homestead stand for no EIP, so
    every fork is at least them. Every value the suite gives the variable,
    as a keyword argument, a class field default or a module constant, must
    be one of these forks, and every fork of `eips` must be given.

    Each entry of `sites` names a function (`file` and `in`) where the fork
    the suite gives the variable stands for another EIP (`eip`) than the
    one `eips` lists for it. There the fork is replaced by the framework
    class of that EIP, which the comparison reads as that EIP.
    """
    unknown_keys = sorted(set(entry) - VARIABLE_GATE_KEYS)
    if unknown_keys:
        raise AssemblyError(
            f"{where}: variable_gate has unknown keys {unknown_keys}"
        )
    file, function = entry["file"], entry["in"]
    variable, eips = entry["variable"], dict(entry["eips"])
    label = f"variable_gate of {variable} in {function}"
    unknown = sorted(set(eips) - layout.ethereum_fork_names())
    if unknown:
        raise AssemblyError(
            f"{where}: {label} names {unknown}, which are not Ethereum "
            "forks of the framework after Homestead"
        )
    known = {*SHARED_FORKS, *eips}
    for site in entry.get("sites", []):
        eips[
            give_eip_at_site(layout, base, site, variable, known, label, where)
        ] = site["eip"]
    known |= set(eips)

    given: set[str] = set()
    for path in files:
        for node in ast.walk(ast.parse(path.read_text())):
            values = given_values(node, variable)
            for value in values:
                if not isinstance(value, ast.Name) or value.id not in known:
                    raise AssemblyError(
                        f"{where}: {path.name} line {value.lineno} gives "
                        f"{variable} the value "
                        f"`{ast.unparse(value)}`, which the {label} does "
                        "not list"
                    )
                given.add(value.id)
    stale = sorted(set(eips) - given)
    if stale:
        raise AssemblyError(
            f"{where}: {label} lists {stale}, which the suite never gives "
            f"{variable}; the entry is stale"
        )

    path = suite_file(base, file, f"the {label}", where)
    text = path.read_text()
    found = definition(ast.parse(text), function)
    if not isinstance(found, (ast.FunctionDef, ast.AsyncFunctionDef)):
        raise AssemblyError(
            f"{where}: {file} has no function {function}; the {label} is stale"
        )
    table = ", ".join(
        [f'"{name}": ()' for name in SHARED_FORKS]
        + [f'"{name}": ({eip},)' for name, eip in eips.items()]
    )
    starts = offsets(text)
    edits: list[Edit] = []
    for compare in ast.walk(found):
        if not isinstance(compare, ast.Compare):
            continue
        operands = [compare.left, *compare.comparators]
        kinds = [gate_operand(operand, variable) for operand in operands]
        if "variable" not in kinds:
            continue
        what = ast.get_source_segment(text, compare)
        if len(compare.ops) != 1 or set(kinds) != {"fork", "variable"}:
            raise AssemblyError(
                f"{where}: {file} compares {variable} as `{what}`, which "
                f"the {label} cannot rewrite"
            )
        op = type(compare.ops[0])
        fork_side, variable_side = (
            operands if kinds[0] == "fork" else operands[::-1]
        )
        if kinds[0] == "variable":
            op = {ast.Gt: ast.Lt, ast.LtE: ast.GtE}.get(op, op)
        if op not in (ast.Lt, ast.GtE):
            raise AssemblyError(
                f"{where}: {file} compares {variable} as `{what}`; only "
                "`fork < X` and `fork >= X` and their mirrors have a "
                "meaning by EIP"
            )
        check = (
            f"{ast.get_source_segment(text, fork_side)}.is_eip_enabled("
            f"*{{{table}}}["
            f"{ast.get_source_segment(text, variable_side)}.name()])"
        )
        if op is ast.Lt:
            check = f"not {check}"
        start, end = span(text, starts, compare)
        edits.append((start, end, check))
    if not edits:
        raise AssemblyError(
            f"{where}: {function} in {file} does not compare the fork with "
            f"{variable}; the {label} is stale"
        )
    path.write_text(replace(text, edits))


def given_values(node: ast.AST, variable: str) -> list[ast.expr]:
    """
    Return the values a node gives `variable`: as a keyword argument, as
    the default of a class field, or as a plain assignment.
    """
    if isinstance(node, ast.Call):
        return [k.value for k in node.keywords if k.arg == variable]
    if (
        isinstance(node, ast.AnnAssign)
        and dotted(node.target) == variable
        and node.value is not None
    ):
        return [node.value]
    if isinstance(node, ast.Assign) and any(
        dotted(target) == variable for target in node.targets
    ):
        return [node.value]
    return []


def give_eip_at_site(
    layout: Layout,
    base: Path,
    site: dict[str, Any],
    variable: str,
    known: set[str],
    label: str,
    where: str,
) -> str:
    """
    In one function, replace the forks given to `variable` by the
    framework class of the EIP they stand for there, imported at the end
    of the file. Return the name of that class.
    """
    unknown = sorted(set(site) - SITE_KEYS)
    if unknown:
        raise AssemblyError(
            f"{where}: a site of the {label} has unknown keys {unknown}"
        )
    file, function, eip = site["file"], site["in"], site["eip"]
    name = f"EIP{eip}"
    if not layout.has_eip_class(eip):
        raise AssemblyError(
            f"{where}: the site {function} of the {label} names EIP-{eip}, "
            "which has no class in the framework"
        )
    path = suite_file(base, file, f"the site {function} of the {label}", where)
    text = path.read_text()
    found: FunctionNode | ast.ClassDef | None = definition(
        ast.parse(text), function
    )
    if not isinstance(found, (ast.FunctionDef, ast.AsyncFunctionDef)):
        raise AssemblyError(
            f"{where}: {file} has no function {function}; the site of the "
            f"{label} is stale"
        )
    starts = offsets(text)
    edits: list[Edit] = []
    for node in ast.walk(found):
        for value in given_values(node, variable):
            if not isinstance(value, ast.Name) or value.id not in known:
                raise AssemblyError(
                    f"{where}: {function} in {file} gives {variable} the "
                    f"value `{ast.unparse(value)}`, which the {label} does "
                    "not list"
                )
            start, end = span(text, starts, value)
            edits.append((start, end, name))
    if not edits:
        raise AssemblyError(
            f"{where}: {function} in {file} gives no value to {variable}; "
            f"the site of the {label} is stale"
        )
    text = replace(text, edits)
    text += (
        "\nfrom execution_testing.forks.forks.eips import "
        f"{name}  # noqa: E402 (ETC assembly)\n"
    )
    path.write_text(text)
    return name
