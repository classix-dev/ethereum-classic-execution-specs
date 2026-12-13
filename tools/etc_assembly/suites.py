"""
Placing the entries of `upstream-tests.toml` in the checkout.

The tests of a suite that is a directory are those upstream has in it, so
EELS can add or remove tests with nothing in the entry failing. The lock
of the upstream tests, `upstream-tests.lock`, lists the test functions of
every entry as found in the pinned checkout, by file, class and function
name: parametrized cases are not listed. The list is read with `ast`,
without importing or collecting the tests, as pytest collects them with
the configuration of `fill`: the files `test_*.py`, their functions whose
name starts with `test`, and the methods whose name starts with `test` of
their classes whose name starts with `Test`. The assembly fails when the
tests of an entry differ from the lock, and names them; after a review,
`tools/etc.py lock` writes the lock again.
"""

from __future__ import annotations

import ast
import shutil
import tomllib
from pathlib import Path
from typing import Any

from .adapter import (
    SUITE_KEYS,
    SkippedCase,
    adapt_suite,
    case_skips_conftest,
)
from .layout import (
    UPSTREAM_TESTS_DIR,
    AssemblyError,
    Layout,
    Problems,
    step,
)

TESTS_LOCK = "upstream-tests.lock"
SHOWN = 10
"""The most tests an error names, of those added and of those removed."""


def place_upstream_tests(
    layout: Layout,
    placed: list[str],
    write_lock: bool = False,
    problems: Problems | None = None,
) -> None:
    """
    Copy and adapt every entry of `upstream-tests.toml`, after a check of
    its tests against `upstream-tests.lock`, or, with `write_lock`, write
    that lock. With `problems`, a failing entry or step is recorded there
    and the next one placed.
    """
    listing = layout.root / "upstream-tests.toml"
    if not listing.exists():
        return
    with open(listing, "rb") as f:
        suites = tomllib.load(f).get("suite", [])
    listed = [suite["source"].rstrip("/") for suite in suites]
    found: dict[str, list[str]] = {}
    for name in listed:
        if (layout.eels / name).exists():
            found[name] = upstream_tests(layout.eels / name)
    if not write_lock:
        locked = read_tests_lock(layout)
        for name in sorted(set(listed) | set(locked)):
            # A listed path that is gone fails when the entry is placed.
            if name in listed and name not in found:
                continue
            with step(problems):
                check_tests(name, found.get(name), locked.get(name))
    cases: list[SkippedCase] = []
    for suite in suites:
        with step(problems):
            cases += place_suite(layout, suite, placed, problems)
    if cases:
        conftest = layout.eels / UPSTREAM_TESTS_DIR / "conftest.py"
        conftest.write_text(case_skips_conftest(cases))
    if write_lock:
        (layout.root / TESTS_LOCK).write_text(tests_lock_text(found))


def upstream_tests(source: Path) -> list[str]:
    """
    Return the tests of a suite, a directory or a file, as
    `file::function` or `file::Class::method`, with the file relative to
    the directory of the suite, or its name for a file.
    """
    if source.is_file():
        files, base = [source], source.parent
    else:
        files = sorted(
            path
            for path in source.rglob("test_*.py")
            if "__pycache__" not in path.parts
        )
        base = source
    tests = []
    for path in files:
        name = path.relative_to(base).as_posix()
        for node in ast.parse(path.read_text()).body:
            if isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef)
            ) and node.name.startswith("test"):
                tests.append(f"{name}::{node.name}")
            elif isinstance(node, ast.ClassDef) and node.name.startswith(
                "Test"
            ):
                tests += [
                    f"{name}::{node.name}::{member.name}"
                    for member in node.body
                    if isinstance(
                        member, (ast.FunctionDef, ast.AsyncFunctionDef)
                    )
                    and member.name.startswith("test")
                ]
    return tests


def read_tests_lock(layout: Layout) -> dict[str, list[str]]:
    """Return the tests of each entry recorded in the lock."""
    path = layout.root / TESTS_LOCK
    if not path.is_file():
        raise AssemblyError(
            f"no {TESTS_LOCK}; run `tools/etc.py lock` to write it"
        )
    with open(path, "rb") as f:
        tests = tomllib.load(f).get("tests", {})
    return {name: list(found) for name, found in tests.items()}


def tests_lock_text(found: dict[str, list[str]]) -> str:
    """Return the lock of the upstream tests, as TOML."""
    lines = [
        "# The test functions of each entry of upstream-tests.toml, as\n",
        "# found in the pinned EELS checkout.\n",
        "# Written by `tools/etc.py lock`.\n",
        "\n[tests]\n",
    ]
    for name, tests in sorted(found.items()):
        lines.append(f'"{name}" = [\n')
        lines += [f'    "{test}",\n' for test in tests]
        lines.append("]\n")
    return "".join(lines)


def _some(tests: list[str]) -> str:
    shown = ", ".join(tests[:SHOWN])
    more = len(tests) - SHOWN
    return shown + (f" and {more} more" if more > 0 else "")


def check_tests(
    name: str, found: list[str] | None, locked: list[str] | None
) -> None:
    """Fail if the tests of an entry differ from those of the lock."""
    if found is None:
        raise AssemblyError(
            f"{TESTS_LOCK} lists {name}, which is not an entry of "
            "upstream-tests.toml; run `tools/etc.py lock`"
        )
    if locked is None:
        raise AssemblyError(
            f"{name}: not in {TESTS_LOCK}; review its tests, then run "
            "`tools/etc.py lock`"
        )
    old, new = set(locked), set(found)
    added = [test for test in found if test not in old]
    removed = [test for test in locked if test not in new]
    if added or removed:
        changes = []
        if added:
            changes.append(f"{len(added)} added: {_some(added)}")
        if removed:
            changes.append(f"{len(removed)} removed: {_some(removed)}")
        raise AssemblyError(
            f"{name}: the upstream tests differ from {TESTS_LOCK}, "
            f"{len(locked)} locked and {len(found)} found; "
            + "; ".join(changes)
            + ". Review them, then run `tools/etc.py lock`"
        )


def place_suite(
    layout: Layout,
    suite: dict[str, Any],
    placed: list[str],
    problems: Problems | None = None,
) -> list[SkippedCase]:
    """
    Copy and adapt one entry of upstream-tests.toml. Return the skipped
    cases of parametrized tests, which a conftest skips.
    """
    eels = layout.eels
    source_rel = suite["source"].rstrip("/")
    source = eels / source_rel
    if not source.exists():
        raise AssemblyError(f"Upstream test path {source_rel} does not exist")
    if not source_rel.startswith("tests/"):
        raise AssemblyError(
            f"Upstream test path {source_rel} is not under tests/"
        )
    unknown = sorted(set(suite) - SUITE_KEYS)
    if unknown:
        raise AssemblyError(f"{source_rel}: unknown keys {unknown}")

    target_rel = f"{UPSTREAM_TESTS_DIR}/{source_rel.removeprefix('tests/')}"
    target = eels / target_rel
    if target.exists():
        raise AssemblyError(
            f"{source_rel} is listed twice, or inside another listed path"
        )

    # Package markers for the new directories, so relative imports work.
    if UPSTREAM_TESTS_DIR not in placed:
        placed.append(UPSTREAM_TESTS_DIR)
    directory = target.parent
    while directory != eels / "tests":
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "__init__.py").touch()
        directory = directory.parent

    if source.is_dir():
        shutil.copytree(
            source,
            target,
            copy_function=shutil.copy,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        files = sorted(target.rglob("*.py"))
        base = target
        upstream_base = source_rel
    else:
        shutil.copy(source, target)
        files = [target]
        base = target.parent
        upstream_base = str(Path(source_rel).parent)
    return adapt_suite(
        layout, suite, base, files, upstream_base, problems=problems
    )
