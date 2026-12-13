"""
Pytest plugin for the runs of `tools/survey_ported_static.py`: reset the
cost caches of every `Bytecode` after a test that did not pass.

The EELS `Bytecode` stores the fork of a cost (`_gas_cost_fork_` and the
like) before it computes the cost. If the computation raises, the object
keeps that fork with a partial value, and the next call with the same fork
returns the partial value without raising. A computation that raises fails
the test that made it, so resetting the caches after every test that did
not pass leaves a clean state for the next test of the worker. A test that
passes costs nothing.

Load it with `-p survey_cost_cache_reset`, with `tools/` in `PYTHONPATH`.
`fill` and CI do not use it: a normal run stops at the first exception.
"""

from __future__ import annotations

import gc

from execution_testing.vm import Bytecode

SUFFIX = "_fork_"


def cache_attributes() -> list[str]:
    """
    Return the cache attributes of `Bytecode`, read from the class: every
    `_<x>_fork_` and the `_<x>_` that goes with it.
    """
    forks = [
        name
        for name in vars(Bytecode)
        if name.startswith("_") and name.endswith(SUFFIX)
    ]
    return [
        attribute
        for fork in forks
        for attribute in (fork[: -len(SUFFIX)] + "_", fork)
    ]


def reset_cost_caches() -> None:
    """Set the cost caches of every live `Bytecode` back to None."""
    attributes = cache_attributes()
    for obj in gc.get_objects():
        if not isinstance(obj, Bytecode):
            continue
        held = getattr(obj, "__dict__", {})
        for name in attributes:
            if name in held:
                setattr(obj, name, None)


def pytest_runtest_logreport(report) -> None:  # type: ignore[no-untyped-def]
    """Reset the caches after a phase that failed or errored."""
    if report.failed or (
        report.when == "call"
        and hasattr(report, "wasxfail")
        and not report.passed
    ):
        reset_cost_caches()
