"""
Expected results of the upstream `ported_static` tests for Ethereum
Classic.

The assembly places this file in the copy of the suite
(`tests/etc_upstream/ported_static/expectations.py`), and the copied tests
import `resolve_expect_post` and `resolve_expect_post_fork` from it instead
of `tests.ported_static.post_state_resolution` (`redirect` in
`upstream-tests.toml`). For the forks Ethereum Classic has run, Frontier
and Homestead included, expected results written for a range of Ethereum
forks are looked up as for Cancun, the first fork the upstream tests apply
to. The fill still checks them against what the fork computes, and the
fixture records what the fork computes: a test whose expectations do not
hold for a fork fails, and is left out of that fork in
`upstream/ported_static.toml`.
"""

from execution_testing.exceptions import TransactionExceptionInstanceOrList
from execution_testing.forks import Cancun, Fork
from execution_testing.forks.forks import etc_forks

from tests.ported_static import post_state_resolution

SHARED_FORKS = ("Frontier", "Homestead")
"""Forks that Ethereum Classic shares with Ethereum."""
ETC_FORKS = {*SHARED_FORKS, *etc_forks.__all__}
"""Forks that Ethereum Classic has run: the shared ones and its own."""


def is_etc_fork(fork: Fork) -> bool:
    """Return whether `fork` is one that Ethereum Classic has run."""
    return fork.name() in ETC_FORKS


def expectation_fork(fork: Fork) -> Fork:
    """Return the fork whose expected results apply to `fork`."""
    return Cancun if is_etc_fork(fork) else fork


def resolve_expect_post(
    expect_entries: list[dict],
    d: int,
    g: int,
    v: int,
    fork: Fork,
) -> tuple[dict, TransactionExceptionInstanceOrList | None]:
    """
    Resolve the expected post-state for the given d, g, v and fork, with
    the expected results that apply to the fork.
    """
    return post_state_resolution.resolve_expect_post(
        expect_entries, d, g, v, expectation_fork(fork)
    )


def resolve_expect_post_fork(
    expect_entries: list[dict],
    fork: Fork,
) -> tuple[dict, TransactionExceptionInstanceOrList | None]:
    """
    Resolve the expected post-state for the given fork only, with the
    expected results that apply to the fork.
    """
    return post_state_resolution.resolve_expect_post_fork(
        expect_entries, expectation_fork(fork)
    )
