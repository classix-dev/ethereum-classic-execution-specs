"""Tests and cases that are not filled for Ethereum Classic."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from ..layout import AssemblyError
from .source import suite_file

SkippedCase = tuple[str, str, str, str]
"""(file in the checkout, test, case, reason)"""

CASE_SKIPS_HEADER = '''"""
Cases of reused upstream tests that are not filled for Ethereum Classic.

Written by tools/etc.py from the `skip` entries of upstream-tests.toml
that name a `case`: a part of the parameter identifier of the test, between
dashes.
"""

import pytest

'''

CASE_SKIPS_HOOK = '''
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Skip the cases above."""
    for item in items:
        callspec = getattr(item, "callspec", None)
        if callspec is None:
            continue
        file, _, name = item.nodeid.partition("::")
        parts = set(callspec.id.split("-"))
        for skipped_file, test, case, reason in SKIPPED_CASES:
            if file == skipped_file and name.split("[")[0] == test:
                if case in parts:
                    item.add_marker(pytest.mark.skip(reason="ETC: " + reason))
'''


def apply_skip(base: Path, skip: dict[str, Any], where: str) -> None:
    """
    Leave one test function out of the copy, with its decorators, and put a
    comment with the reason in its place. A skip that names a `case` only
    checks that the function exists: the case is skipped by the conftest
    of `case_skips_conftest`.

    A whole test is removed rather than marked as skipped because pytest
    still parametrizes a skipped test, and the parametrization of the
    framework fails for a fork that has no values for a covariant marker,
    such as `with_all_system_contracts`.
    """
    test, reason = skip["test"], " ".join(skip["reason"].split())
    path = suite_file(base, skip["file"], f"the skip of {test}", where)
    text = path.read_text()
    found = next(
        (
            node
            for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == test
        ),
        None,
    )
    if found is None:
        raise AssemblyError(
            f"{where}: {skip['file']} has no function {test}; "
            "the skip is stale"
        )
    if "case" in skip:
        return
    assert found.end_lineno is not None
    first = min([found.lineno, *(d.lineno for d in found.decorator_list)])
    lines = text.splitlines(keepends=True)
    lines[first - 1 : found.end_lineno] = [
        f"# ETC assembly: {test} is left out. {reason}\n"
    ]
    path.write_text("".join(lines))


def case_skips_conftest(cases: list[SkippedCase]) -> str:
    """
    Return the text of `tests/etc_upstream/conftest.py`, which skips the
    cases of parametrized tests named by `skip` entries with a `case`.
    """
    rows = "".join(f"    {case!r},\n" for case in cases)
    return (
        CASE_SKIPS_HEADER + f"SKIPPED_CASES = [\n{rows}]\n\n" + CASE_SKIPS_HOOK
    )
