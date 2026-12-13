"""
Adaptations of the upstream `ported_static` tests for Ethereum Classic.

The assembly places this file in the copy of the suite
(`tests/etc_upstream/ported_static/conftest.py`). For the forks Ethereum
Classic has run, Frontier and Homestead included, block header fields
that the fork does not have, such as `prev_randao` and the base fee, are
dropped from the environment of a test instead of failing it: the
`state_test` fixture of the filler is wrapped, and the environment is
built again with `Environment.for_fork`, which keeps only the fields the
fork has. A legacy transaction of a test is signed without a chain
identifier (EIP-155) for the forks that lack it, as the tests that do not
say so would otherwise be signed with one and rejected. Expected results are
looked up as for Cancun (`expectations.py`).

The tests expect the fee recipient to end with a balance of 0, as the
block reward of Ethereum ended with the merge. The blockchain fixtures of
Ethereum Classic pay the block reward of the fork to the fee recipient, so
for them an expected balance of 0 of the fee recipient becomes the reward.
The fees the recipient earns are not adapted: they are a rule of the fork.
"""

from typing import Any, Callable

import pytest
from execution_testing import (
    Account,
    Environment,
    StateTestFiller,
    Transaction,
)
from execution_testing.forks import Fork

from .expectations import is_etc_fork


@pytest.fixture
def state_test(
    state_test: StateTestFiller, fork: Fork, fixture_format: Any
) -> Callable[..., Any]:
    """
    Return the `state_test` filler of the filler plugin, which builds the
    environment of a test for `fork` when Ethereum Classic has run `fork`.
    """
    if not is_etc_fork(fork):
        return state_test

    def fill(*args: Any, **kwargs: Any) -> Any:
        env = kwargs.get("env")
        if isinstance(env, Environment):
            fields = {
                name: getattr(env, name) for name in env.model_fields_set
            }
            kwargs["env"] = Environment.for_fork(fork, **fields)
        tx = kwargs.get("tx")
        if (
            isinstance(tx, Transaction)
            and int(tx.ty) == 0
            and tx.protected
            and not fork.supports_protected_txs()
        ):
            # `copy` would drop the fields the model does not dump, such
            # as `error`.
            kwargs["tx"] = tx.model_copy(update={"protected": False})
        post = kwargs.get("post")
        if (
            isinstance(post, dict)
            and getattr(fixture_format, "format_name", "") != "state_test"
        ):
            env = kwargs.get("env") or Environment()
            kwargs["post"] = _with_block_reward(post, env, fork)
        return state_test(*args, **kwargs)

    return fill


def _with_block_reward(post: dict, env: Environment, fork: Fork) -> dict:
    """
    Return `post` with the block reward of `fork` as the expected balance
    of the fee recipient of `env`, where `post` expects a balance of 0.
    """
    account = post.get(env.fee_recipient)
    if (
        isinstance(account, Account)
        and "balance" in account.model_fields_set
        and account.balance == 0
    ):
        post = {
            **post,
            env.fee_recipient: account.copy(balance=fork.get_reward()),
        }
    return post
