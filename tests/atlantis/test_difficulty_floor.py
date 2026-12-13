"""
Blocks whose EIP-100 difficulty adjustment reaches the floor of -99.

From Atlantis on, the adjustment factor of the difficulty is
`1 - gap // 9` for a parent without ommers (EIP-100), where `gap` is the
number of seconds between the parent and the block, and it is never below
-99. The gaps of these tests put the factor at the floor or one below it.
EIP-2, the rule before Atlantis, gives -89 for both gaps, so a client that
keeps EIP-2, or has another floor, rejects the block.
"""

import pytest
from execution_testing import (
    Alloc,
    Block,
    BlockchainTestFiller,
    Environment,
    Header,
)

GENESIS_TIMESTAMP = 1_000
GENESIS_DIFFICULTY = 2**24
"""
Difficulty of the genesis, high enough that the difficulty after one step
at the floor, 15,966,208, is far above the minimum difficulty of 131,072.
"""

FLOOR = -99

FLOOR_DIFFICULTY = GENESIS_DIFFICULTY + GENESIS_DIFFICULTY // 2048 * FLOOR
"""Difficulty of a block after the genesis whose factor is held at -99."""


@pytest.mark.valid_from("Atlantis")
@pytest.mark.parametrize(
    "gap",
    [
        pytest.param(900, id="factor_is_the_floor"),
        pytest.param(909, id="factor_one_below_the_floor"),
    ],
)
def test_difficulty_at_the_floor(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    gap: int,
) -> None:
    """
    A block `gap` seconds after its parent has the difficulty of the floor.

    With a gap of 900 seconds the factor is exactly -99. With 909 seconds it
    would be -100.
    """
    blockchain_test(
        genesis_environment=Environment(
            timestamp=GENESIS_TIMESTAMP,
            difficulty=GENESIS_DIFFICULTY,
        ),
        pre=pre,
        blocks=[
            Block(
                timestamp=GENESIS_TIMESTAMP + gap,
                header_verify=Header(difficulty=FLOOR_DIFFICULTY),
            ),
        ],
        post={},
    )
