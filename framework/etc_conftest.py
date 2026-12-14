"""
Base fee of the test environments of the Ethereum Classic forks that have
one.

The assembly places this file at `tests/conftest.py` of the checkout, so it
applies to every test that `fill` collects there, upstream copies included.

The test framework gives the genesis block of a blockchain test, and the
block of a state test, a base fee of 7 when the test does not set one and
the fork has the base fee of EIP-1559, and upstream tests often set one of
their own. The forks of Ethereum Classic pin the base fee at 0 in every
block, the genesis block included (ECIP-1131), so a block with another
base fee cannot be part of their chains. For them the `state_test` and
`blockchain_test` fixtures of the filler are wrapped, and the environment
of a state test and the genesis environment of a blockchain test get a
base fee of 0, whatever the test sets. A test that needs a block with
another base fee builds it as an invalid block, with `rlp_modifier`, and
a test whose results depend on a base fee other than 0 is skipped in
`upstream-tests.toml`, or, among the ported static tests, left out by the
survey (`upstream/ported_static.toml`). The block validator rejects a
fixture whose genesis has another base fee (`framework/etc_json_loader.py`).

The blockchain fixture of a state test gets its genesis block from
`StateTest._generate_blockchain_genesis_environment`, which sets a base fee
only when the base fee of the state test is above 0, so the genesis block
would take the default of 7 (`Environment.set_fork_requirements`). The
`state_test` fixture returns a subclass of the spec type of the filler
whose genesis environment has a base fee of 0, as the first block of the
fixture has.
"""

from typing import Any, Callable, Dict

import pytest
from execution_testing import (
    BlockchainTestFiller,
    Environment,
    StateTestFiller,
)
from execution_testing.forks import Fork
from execution_testing.forks.forks import etc_forks


def pins_base_fee(fork: Fork) -> bool:
    """
    Return whether the block 0 of `fork`, or of the first fork of a
    transition, is of an Ethereum Classic fork with a base fee.
    """
    genesis_fork = fork.fork_at(block_number=0, timestamp=0)
    return (
        genesis_fork.name() in etc_forks.__all__
        and genesis_fork.header_base_fee_required()
    )


_PINNED_GENESIS: Dict[type, type] = {}
"""The subclass of each spec type of the filler, made once."""


def with_pinned_genesis(spec: StateTestFiller) -> StateTestFiller:
    """
    Return a subclass of the state test spec type `spec` whose blockchain
    fixture has a genesis block with a base fee of 0.
    """
    if spec not in _PINNED_GENESIS:

        class PinnedGenesis(spec):  # type: ignore[valid-type,misc]
            """A state test whose derived genesis block has base fee 0."""

            def _generate_blockchain_genesis_environment(
                self,
            ) -> Environment:
                env = super()._generate_blockchain_genesis_environment()
                return env.copy(base_fee_per_gas=0)

        _PINNED_GENESIS[spec] = PinnedGenesis
    return _PINNED_GENESIS[spec]


def with_zero_base_fee(env: Environment | None) -> Environment:
    """Return `env` with a base fee of 0, whatever base fee it sets."""
    if env is None:
        return Environment(base_fee_per_gas=0)
    return env.copy(base_fee_per_gas=0)


@pytest.fixture
def state_test(state_test: StateTestFiller, fork: Fork) -> Callable[..., Any]:
    """
    Return the `state_test` filler, which gives the block of a test, and
    the genesis block of its blockchain fixture, a base fee of 0 for the
    Ethereum Classic forks with a base fee.
    """
    if not pins_base_fee(fork):
        return state_test
    spec = with_pinned_genesis(state_test)

    def fill(*args: Any, **kwargs: Any) -> Any:
        kwargs["env"] = with_zero_base_fee(kwargs.get("env"))
        return spec(*args, **kwargs)

    return fill


@pytest.fixture
def blockchain_test(
    blockchain_test: BlockchainTestFiller, fork: Fork
) -> Callable[..., Any]:
    """
    Return the `blockchain_test` filler, which gives the genesis block of a
    test a base fee of 0 for the Ethereum Classic forks with a base fee.
    """
    if not pins_base_fee(fork):
        return blockchain_test

    def fill(*args: Any, **kwargs: Any) -> Any:
        kwargs["genesis_environment"] = with_zero_base_fee(
            kwargs.get("genesis_environment")
        )
        return blockchain_test(*args, **kwargs)

    return fill
