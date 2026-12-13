"""The audit of fork references, and the cases left out of the copy."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from pathlib import Path

from ..layout import AssemblyError, Layout
from .gates import COMPARISON, FORK_NAME, is_subject
from .markers import MARKERS, UPPER_BOUND_MARKERS, marker_calls
from .source import Edit, dotted, last_name, offsets, replace, span

# Markers that give the first fork of a test or of a case.
START_MARKERS = ("valid_from", "valid_at", "valid_at_transition_to")
# What follows a case in its list: its comma, and the end of its line.
CASE_TAIL = re.compile(r"[ \t]*,?[ \t]*\n?")


def _strings(call: ast.Call) -> list[str]:
    """Return the words written as string literals in a call."""
    parts = [*call.args, *(keyword.value for keyword in call.keywords)]
    return [
        node.value
        for part in parts
        for node in ast.walk(part)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and re.fullmatch(r"\w+", node.value)
    ]


def audit_fork_references(
    layout: Layout, files: list[Path], not_for_etc: list[str], where: str
) -> None:
    """
    Refuse references to Ethereum forks that would silently leave out, or
    treat wrongly, Ethereum Classic forks, which are not ordered with the
    Ethereum forks after Homestead.

    Once the other steps are applied, a test may still name an
    Ethereum fork in two ways:

    - In a validity marker. `valid_until` and `valid_before` with an
      Ethereum fork, or with an EIP no Ethereum Classic fork has, leave out
      every Ethereum Classic fork, so they are refused. `valid_from`,
      `valid_at` and `valid_at_transition_to` with an Ethereum fork are only
      accepted if the suite lists the fork in `not_for_etc`.
    - In a comparison with `fork`. "At least this fork" (`fork >= X`,
      `fork > X`, `X <= fork`, `X < fork`) is False for every Ethereum
      Classic fork, which is only right if the suite lists X in
      `not_for_etc`. Other comparisons are refused.

    Every name in `not_for_etc` must be used.
    """
    ethereum_forks = layout.ethereum_fork_names()
    etc_eips = layout.etc_fork_eips()
    accepted = set(not_for_etc)
    unknown = accepted - ethereum_forks
    if unknown:
        raise AssemblyError(
            f"{where}: not_for_etc names {sorted(unknown)}, which are not "
            f"Ethereum forks of the framework"
        )
    used: set[str] = set()

    def refuse(path: Path, what: str, reason: str) -> None:
        raise AssemblyError(f"{where}: {path.name} has `{what}`; {reason}")

    for path in files:
        text = path.read_text()
        tree = ast.parse(text)
        for call in marker_calls(tree, MARKERS):
            name = last_name(call.func)
            what = ast.get_source_segment(text, call) or ""
            for argument in _strings(call):
                eip = re.fullmatch(r"EIP(\d+)", argument)
                if eip:
                    if (
                        name in UPPER_BOUND_MARKERS
                        and int(eip.group(1)) not in etc_eips
                    ):
                        refuse(
                            path,
                            what,
                            "no ETC fork has this EIP, so the marker "
                            "leaves out every ETC fork; drop it with "
                            "drop_bound",
                        )
                    continue
                if argument not in ethereum_forks:
                    continue
                if name in UPPER_BOUND_MARKERS:
                    refuse(
                        path,
                        what,
                        "map the fork to an ETC fork, or drop it with "
                        "drop_bound",
                    )
                if argument not in accepted:
                    refuse(
                        path,
                        what,
                        "map the fork to an ETC fork, or list it in "
                        "not_for_etc if the test does not apply to ETC",
                    )
                used.add(argument)
        for compare in ast.walk(tree):
            if isinstance(compare, ast.Compare):
                _audit_comparison(
                    text, compare, ethereum_forks, accepted, used, path, refuse
                )
    stale = accepted - used
    if stale:
        raise AssemblyError(
            f"{where}: not_for_etc lists {sorted(stale)}, which no marker or "
            f"comparison names; the entry is stale"
        )


def _audit_comparison(
    text: str,
    compare: ast.Compare,
    ethereum_forks: set[str],
    accepted: set[str],
    used: set[str],
    path: Path,
    refuse: Callable[[Path, str, str], None],
) -> None:
    """Check each pair of neighbours of a comparison that has the fork."""
    operands = [compare.left, *compare.comparators]
    for left, op, right in zip(
        operands, compare.ops, operands[1:], strict=False
    ):
        if type(op) not in COMPARISON:
            continue
        if is_subject(left) and isinstance(right, ast.Name):
            fork_name = right.id
            at_least = type(op) in (ast.GtE, ast.Gt)
        elif is_subject(right) and isinstance(left, ast.Name):
            fork_name = left.id
            at_least = type(op) in (ast.LtE, ast.Lt)
        else:
            continue
        if (
            not FORK_NAME.fullmatch(fork_name)
            or fork_name not in ethereum_forks
        ):
            continue
        what = (
            f"{ast.get_source_segment(text, left)} {COMPARISON[type(op)]} "
            f"{ast.get_source_segment(text, right)}"
        )
        if not at_least:
            refuse(path, what, "add a gate, or skip the test")
        if fork_name not in accepted:
            refuse(
                path,
                what,
                "add a gate, or list the fork in not_for_etc if no "
                "ETC fork has what it stands for",
            )
        used.add(fork_name)


def leave_out_cases(
    files: list[Path], not_for_etc: list[str], where: str
) -> None:
    """
    Remove from the copy the cases of parametrized tests that start at a
    fork listed in `not_for_etc`: each `pytest.param` whose `marks` have a
    `valid_from`, `valid_at` or `valid_at_transition_to` marker that names
    such a fork. A comment takes the place of each case.

    The framework does not leave such a case out when its test starts at an
    Ethereum Classic fork. Of two `valid_from` markers, the one of the case
    and the one of its test, it keeps the one that gives fewer forks, as it
    takes every fork to be ordered with every other. An Ethereum Classic
    fork can give fewer forks than the Ethereum fork of the case, so the
    case would be filled for Ethereum Classic forks, which do not have what
    that fork stands for.
    """
    accepted = set(not_for_etc)
    if not accepted:
        return
    for path in files:
        text = path.read_text()
        starts = offsets(text)
        edits: list[Edit] = []
        for node in ast.walk(ast.parse(text)):
            if not isinstance(node, (ast.List, ast.Tuple)):
                continue
            cases = [
                (case, fork)
                for case in node.elts
                if (fork := case_start(case, accepted)) is not None
            ]
            if cases and len(cases) == len(node.elts):
                raise AssemblyError(
                    f"{where}: {path.name} line {node.lineno}: every case "
                    "starts at a fork in not_for_etc; skip the test"
                )
            for case, fork in cases:
                start, end = span(text, starts, case)
                line_start = text.rfind("\n", 0, start) + 1
                indent = text[line_start:start]
                tail = CASE_TAIL.match(text, end)
                assert tail is not None
                end = tail.end()
                if indent.strip():
                    # The case shares its line: remove it and its comma.
                    edits.append((start, end - tail.group().count("\n"), ""))
                    continue
                edits.append(
                    (
                        line_start,
                        end,
                        f"{indent}# ETC assembly: a case that starts at "
                        f"{fork} is left out (not_for_etc).\n",
                    )
                )
        if edits:
            path.write_text(replace(text, edits))


def case_start(node: ast.expr, accepted: set[str]) -> str | None:
    """
    Return the fork of `accepted` that a start marker in the `marks` of a
    `pytest.param` names, or None.
    """
    if not (
        isinstance(node, ast.Call) and dotted(node.func) == "pytest.param"
    ):
        return None
    for keyword in node.keywords:
        if keyword.arg != "marks":
            continue
        marks = keyword.value
        elements = (
            marks.elts if isinstance(marks, (ast.List, ast.Tuple)) else [marks]
        )
        for mark in elements:
            if not isinstance(mark, ast.Call) or dotted(mark.func) not in {
                f"pytest.mark.{name}" for name in START_MARKERS
            }:
                continue
            for argument in mark.args:
                if (
                    isinstance(argument, ast.Constant)
                    and argument.value in accepted
                ):
                    return str(argument.value)
    return None
