"""
Block and ommer rewards of the Ethereum Classic forks: ECIP-1017 sets them
from Gotham on, with the rounding of ECIP-1039.

Expected values come from ECIP-1017 and ECIP-1039.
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


GOTHAM_AND_LATER = [
    "gotham",
    "defuse_difficulty_bomb",
    "atlantis",
    "agharta",
    "phoenix",
    "thanos",
    "magneto",
    "mystique",
    "spiral",
    "wasp",
]


@pytest.mark.parametrize("package", GOTHAM_AND_LATER)
@pytest.mark.parametrize(
    "block_number,era",
    [
        (0, 0),
        (1, 0),
        (4_999_999, 0),
        (5_000_000, 0),
        (5_000_001, 1),
        (9_999_999, 1),
        (10_000_000, 1),
        (10_000_001, 2),
        (15_000_001, 3),
        (100_000_001, 20),
        (123_456_789, 24),
    ],
)
def test_block_era(package: str, block_number: int, era: int) -> None:
    """Eras are 5,000,000 blocks long and the first one ends at 5,000,000."""
    rewards_module = import_module(f"ethereum.forks.{package}.ecip1017")
    assert rewards_module.block_era(Uint(block_number)) == era


@pytest.mark.parametrize("package", GOTHAM_AND_LATER)
@pytest.mark.parametrize(
    "era,reward",
    [
        (0, 5 * ETC),
        (1, 4 * ETC),
        (2, 3_200_000_000_000_000_000),
        (3, 2_560_000_000_000_000_000),
        (4, 2_048_000_000_000_000_000),
        # Era 22 of ECIP-1039, where rounding once and rounding per era
        # first differ. Rounding once gives this value.
        (21, 46_116_860_184_273_879),
    ],
)
def test_block_winner_reward(package: str, era: int, reward: int) -> None:
    """The reward drops by 20% per era and is rounded down once."""
    rewards_module = import_module(f"ethereum.forks.{package}.ecip1017")
    assert int(rewards_module.block_winner_reward(era)) == reward


@pytest.mark.parametrize("package", GOTHAM_AND_LATER)
def test_first_era_rewards(package: str) -> None:
    """
    In the first era, rewards are those of Frontier: 1/32 of the block
    reward per ommer for the block miner, `(8 - age) / 8` for ommer miners.
    """
    paid = rewards(package, 5_000_000, [1, 6])
    assert paid[COINBASE] == 5 * ETC + 2 * (5 * ETC // 32)
    assert paid[OMMER_COINBASES[0]] == 7 * 5 * ETC // 8
    assert paid[OMMER_COINBASES[1]] == 2 * 5 * ETC // 8


@pytest.mark.parametrize("package", GOTHAM_AND_LATER)
@pytest.mark.parametrize(
    "block_number,winner,ommer",
    [
        (5_000_001, 4 * ETC, 125_000_000_000_000_000),
        (10_000_001, 3_200_000_000_000_000_000, 100_000_000_000_000_000),
        (15_000_001, 2_560_000_000_000_000_000, 80_000_000_000_000_000),
    ],
)
def test_later_era_rewards(
    package: str, block_number: int, winner: int, ommer: int
) -> None:
    """
    From the second era on, each ommer miner receives 1/32 of the block
    miner's reward, whatever the ommer's age, and the block miner receives
    the same amount per included ommer.
    """
    paid = rewards(package, block_number, [1, 6])
    assert paid[COINBASE] == winner + 2 * ommer
    assert paid[OMMER_COINBASES[0]] == ommer
    assert paid[OMMER_COINBASES[1]] == ommer


@pytest.mark.parametrize("package", ["gas_reprice", "die_hard"])
def test_rewards_before_gotham(package: str) -> None:
    """Before Gotham, rewards do not depend on the block number."""
    paid = rewards(package, 5_000_001, [1, 6])
    assert paid[COINBASE] == 5 * ETC + 2 * (5 * ETC // 32)
    assert paid[OMMER_COINBASES[0]] == 7 * 5 * ETC // 8
    assert paid[OMMER_COINBASES[1]] == 2 * 5 * ETC // 8
