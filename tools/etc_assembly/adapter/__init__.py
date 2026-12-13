"""
The adaptation of reused upstream test files, driven by the entries of
`upstream-tests.toml`.

`adapt_suite` applies every key of one entry, in the documented order, to
a copy of the suite. The steps are also public, one function each, which
works on the files of the copy:

    resolve_outside_imports, redirect_imports       imports
    drop_bound, unskip, move_start                  markers of one test
    apply_lowering, rewrite_markers                 markers of the files
    rewrite_gates, apply_variable_gate              comparisons with forks
    audit_fork_references, leave_out_cases          what must not remain
    apply_skip, case_skips_conftest                 tests left out

Python source is located with `ast` and edited at the positions of the
nodes it found (see `source`), so a comment or a string is never rewritten.
"""

from .audit import audit_fork_references, leave_out_cases
from .gates import apply_variable_gate, rewrite_gates
from .imports import redirect_imports, resolve_outside_imports
from .markers import (
    apply_lowering,
    drop_bound,
    move_start,
    rewrite_markers,
    unskip,
)
from .pipeline import SUITE_KEYS, adapt_suite
from .skips import SkippedCase, apply_skip, case_skips_conftest

__all__ = [
    "SUITE_KEYS",
    "SkippedCase",
    "adapt_suite",
    "apply_lowering",
    "apply_skip",
    "apply_variable_gate",
    "audit_fork_references",
    "case_skips_conftest",
    "drop_bound",
    "leave_out_cases",
    "move_start",
    "redirect_imports",
    "resolve_outside_imports",
    "rewrite_gates",
    "rewrite_markers",
    "unskip",
]
