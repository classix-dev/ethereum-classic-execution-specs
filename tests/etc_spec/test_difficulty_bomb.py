"""
Difficulty bomb of the Ethereum Classic forks: ECIP-1010 pauses it, ECIP-1041
removes it.

The expected bomb values are those listed in ECIP-1010.
"""

from importlib import import_module

import pytest
from ethereum_types.numeric import U256, Uint

PARENT_DIFFICULTY = 10**15
"""Large enough that the minimum difficulty does not apply."""

DEFUSE_AND_LATER = [
    "defuse_difficulty_bomb",
]
"""Forks without a difficulty bomb."""


def difficulty_of(
    package: str,
    block_number: int,
    parent_difficulty: int,
    seconds: int = 10,
) -> int:
    """
    Return the difficulty of a block of `package`, `seconds` after its
    parent.
    """
    fork = import_module(f"ethereum.forks.{package}.fork")
    difficulty = fork.calculate_block_difficulty(
        Uint(block_number),
        U256(1_000_000 + seconds),
        U256(1_000_000),
        Uint(parent_difficulty),
    )
    return int(difficulty)


def difficulty_change(
    package: str, block_number: int, seconds: int = 10
) -> int:
    """
    Return the difference between the difficulty of a block of `package`
    and the difficulty of its parent.
    """
    difficulty = difficulty_of(
        package, block_number, PARENT_DIFFICULTY, seconds
    )
    return difficulty - PARENT_DIFFICULTY


def bomb(package: str, block_number: int) -> int:
    """
    Return what the bomb adds to the difficulty of a block of `package`.

    The block is 10 seconds after its parent, so the adjustment to the
    parent difficulty is zero and the difference is the bomb alone.
    """
    return difficulty_change(package, block_number)


@pytest.mark.parametrize(
    "block_number,expected",
    [
        (1, 0),
        (100_000, 0),
        (200_000, 2**0),
        (300_000, 2**1),
        (2_000_000, 2**18),
        (2_500_000, 2**23),
        (3_000_000, 2**28),
        (4_000_000, 2**38),
    ],
)
def test_bomb_before_pause(block_number: int, expected: int) -> None:
    """Gas Reprice has the bomb of Homestead (ECIP-1010, current formula)."""
    assert bomb("gas_reprice", block_number) == expected


@pytest.mark.parametrize("package", ["die_hard", "gotham"])
@pytest.mark.parametrize(
    "block_number,expected",
    [
        (2_500_000, 2**23),
        (2_999_999, 2**27),
        (3_000_000, 2**28),
        (4_000_000, 2**28),
        (4_999_999, 2**28),
        (5_000_000, 2**28),
        (5_200_000, 2**30),
        (6_000_000, 2**38),
    ],
)
def test_bomb_paused(package: str, block_number: int, expected: int) -> None:
    """
    Die Hard pauses the bomb between blocks 3,000,000 and 5,000,000 and
    delays it by 20 periods afterwards. Gotham keeps that rule.
    """
    assert bomb(package, block_number) == expected


@pytest.mark.parametrize("package", DEFUSE_AND_LATER)
@pytest.mark.parametrize(
    "block_number", [1, 200_000, 3_000_000, 5_900_000, 20_000_000]
)
def test_bomb_removed(package: str, block_number: int) -> None:
    """Defuse Difficulty Bomb removes the bomb at any block number."""
    assert bomb(package, block_number) == 0


@pytest.mark.parametrize(
    "package", ["gas_reprice", "die_hard", "gotham", *DEFUSE_AND_LATER]
)
@pytest.mark.parametrize("seconds,steps", [(9, 1), (10, 0), (19, 0), (20, -1)])
def test_difficulty_adjustment(package: str, seconds: int, steps: int) -> None:
    """
    The difficulty moves by `parent_difficulty // 2048` times
    `max(1 - seconds // 10, -99)` (EIP-2), plus the bomb, which is zero at
    block 1.
    """
    assert difficulty_change(package, 1, seconds) == steps * (
        PARENT_DIFFICULTY // 2048
    )


@pytest.mark.parametrize(
    "parent_difficulty,seconds,expected",
    [
        # The step is `parent_difficulty // 2048`, which is rounded before
        # the factor is applied: 2**50 + 21 has the step 2**39. Applying the
        # factor first, and then dividing, would give 99 * 2**39 + 1 for the
        # factor -99.
        (2**50 + 21, 1, 2**50 + 21 + 2**39),
        (2**50 + 21, 20, 2**50 + 21 - 2**39),
        (2**50 + 21, 990, 2**50 + 21 - 98 * 2**39),
        (2**50 + 21, 1000, 2**50 + 21 - 99 * 2**39),
        (2**50 + 21, 1010, 2**50 + 21 - 99 * 2**39),
        (2**50 + 2047, 20, 2**50 + 2047 - 2**39),
        # 133119 // 2048 is 64, and 133120 // 2048 is 65.
        (133119, 1, 133119 + 64),
        (133119, 20, 133119 - 64),
        (133120, 1, 133120 + 65),
        # The minimum difficulty: 131072 // 2048 is 64.
        (131072, 1, 131072 + 64),
        (131072, 20, 131072),
        (131137, 20, 131073),
    ],
)
def test_eip2_values_computed_by_hand(
    parent_difficulty: int, seconds: int, expected: int
) -> None:
    """
    Gas Reprice rounds the step down before it applies the factor of EIP-2.

    The expected values are computed by hand, not by the specification, so
    that an error in the rounding of the specification itself is found:
    the difficulty fixtures take their values from it.
    """
    assert difficulty_of("gas_reprice", 1, parent_difficulty, seconds) == (
        expected
    )
