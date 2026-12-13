"""
Block and ommer rewards of the Ethereum Classic forks.

Expected values are those of Frontier.
"""

from importlib import import_module
from types import SimpleNamespace
from typing import Dict, List

import pytest
from ethereum_types.numeric import Uint

from ethereum.state import Address
from ethereum.state_mpt import State

COINBASE = Address(b"\x01" * 20)
OMMER_COINBASES = [Address(b"\x02" * 20), Address(b"\x03" * 20)]
ETC = 10**18


def rewards(
    package: str, block_number: int, ommer_ages: List[int]
) -> Dict[Address, int]:
    """Pay the rewards of a block with ommers of the given ages."""
    fork = import_module(f"ethereum.forks.{package}.fork")
    tracker = import_module(f"ethereum.forks.{package}.state_tracker")
    block_state = tracker.BlockState(pre_state=State())
    block_env = SimpleNamespace(
        state=block_state, coinbase=COINBASE, number=Uint(block_number)
    )
    ommers = tuple(
        SimpleNamespace(number=Uint(block_number - age), coinbase=coinbase)
        for age, coinbase in zip(ommer_ages, OMMER_COINBASES, strict=False)
    )
    fork.pay_rewards(block_env, ommers)
    reader = tracker.TransactionState(parent=block_state)
    return {
        address: int(tracker.get_account(reader, address).balance)
        for address in [COINBASE, *OMMER_COINBASES]
    }


@pytest.mark.parametrize("package", ["gas_reprice", "die_hard"])
def test_rewards_of_frontier(package: str) -> None:
    """
    Rewards do not depend on the block number. They are those of Frontier:
    1/32 of the block reward per ommer for the block miner, `(8 - age) / 8`
    for ommer miners.
    """
    paid = rewards(package, 5_000_001, [1, 6])
    assert paid[COINBASE] == 5 * ETC + 2 * (5 * ETC // 32)
    assert paid[OMMER_COINBASES[0]] == 7 * 5 * ETC // 8
    assert paid[OMMER_COINBASES[1]] == 2 * 5 * ETC // 8
