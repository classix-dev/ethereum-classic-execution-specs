"""The steps that adapt one copied upstream suite, in order."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from ..layout import AssemblyError, Layout, Problems, step
from .audit import audit_fork_references, leave_out_cases
from .gates import apply_variable_gate, rewrite_gates
from .imports import redirect_imports, resolve_outside_imports
from .markers import (
    apply_lowering,
    drop_bound,
    load_lowering,
    move_start,
    rewrite_markers,
    unskip,
)
from .skips import SkippedCase, apply_skip

# Keys of a suite entry of upstream-tests.toml.
SUITE_KEYS = {
    "source",
    "drop_bound",
    "lowered",
    "files",
    "redirect",
    "markers",
    "variable_gate",
    "gates",
    "not_for_etc",
    "skip",
    "unskip",
    "move_start",
}


def adapt_suite(
    layout: Layout,
    suite: dict[str, Any],
    base: Path,
    files: list[Path],
    upstream_base: str,
    *,
    lowering: dict[str, Any] | None = None,
    problems: Problems | None = None,
) -> list[SkippedCase]:
    """
    Adapt the copy of one entry of upstream-tests.toml, in the order that
    file documents. The entry's keys are applied to the test files `files`
    of the copy in `base`, a directory. `upstream_base` is the directory of
    `base` upstream, as a path in the checkout, which the suite's `source`
    lies in or is.

    `lowering`, when given, is used in place of the table named by the
    `lowered` key. Return the skipped cases of parametrized tests, as
    (file in the checkout, test, case, reason), for the conftest written by
    `case_skips_conftest`.

    With `problems`, a step that fails is recorded there and the next one
    is applied, so that every failing entry is reported at once.
    """
    where = suite["source"].rstrip("/")
    # These steps read the upstream text, so they come first.
    for path in files:
        with step(problems):
            resolve_outside_imports(
                layout,
                path,
                f"{upstream_base}/{path.relative_to(base).as_posix()}",
                where,
            )
    for bound in suite.get("drop_bound", []):
        with step(problems):
            drop_bound(base, bound, where)
    for entry in suite.get("unskip", []):
        with step(problems):
            unskip(base, entry, where)
    lowered = lowering is not None or "lowered" in suite
    if lowered and suite.get("move_start"):
        raise AssemblyError(
            f"{where}: move_start cannot be used with a table of start "
            "forks, which sets the start of every test file"
        )
    for entry in suite.get("move_start", []):
        with step(problems):
            move_start(layout, base, entry, where)
    if lowered:
        with step(problems):
            table = lowering
            name = "the table of start forks"
            if table is None:
                name = suite["lowered"]
                table = load_lowering(layout, name)
            files = apply_lowering(layout, base, files, table, name, where)
    copied = list(files)
    for name, own in suite.get("files", {}).items():
        added = base / name
        if added.exists():
            raise AssemblyError(f"{where}: {name} exists upstream")
        if not (layout.root / own).is_file():
            raise AssemblyError(
                f"{where}: the file {name} names {own}, "
                "which this repository does not have"
            )
        shutil.copy(layout.root / own, added)
        files.append(added)
    for module, name in suite.get("redirect", {}).items():
        if name not in suite.get("files", {}):
            raise AssemblyError(
                f"{where}: the redirect of {module} names {name}, "
                "which is not one of its files"
            )
        with step(problems):
            redirect_imports(layout, copied, module, base / name, where)
    with step(problems):
        rewrite_markers(layout, files, suite.get("markers", {}), where)
    for gate in suite.get("variable_gate", []):
        with step(problems):
            apply_variable_gate(layout, base, files, gate, where)
    with step(problems):
        rewrite_gates(layout, files, suite.get("gates", {}), where)
    not_for_etc = suite.get("not_for_etc", [])
    with step(problems):
        audit_fork_references(layout, files, not_for_etc, where)
    with step(problems):
        leave_out_cases(files, not_for_etc, where)
    cases: list[SkippedCase] = []
    for skip in suite.get("skip", []):
        with step(problems):
            apply_skip(base, skip, where)
            if "case" in skip:
                file = (base / skip["file"]).relative_to(layout.eels)
                reason = " ".join(skip["reason"].split())
                cases.append(
                    (file.as_posix(), skip["test"], skip["case"], reason)
                )
    return cases
