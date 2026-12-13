"""
Blocks whose difficulty adjustment is held at the floor of -99.

From EIP-2 on, the difficulty of a block is that of its parent plus
`parent_difficulty // 2048` times an adjustment factor, and the factor is
never below -99. EIP-2 computes the factor as `1 - gap // 10`, where `gap`
is the number of seconds between the parent and the block. EIP-100, from
Atlantis on, computes it as `1 - gap // 9` for a parent without ommers.
Both have the same floor.

Each test has one block after a genesis with a high difficulty, so that the
difficulty the floor gives stays above the minimum difficulty. The gaps put
the factor at the floor or below it in both forms, so the block has the
same difficulty for every fork. A client without the floor, or with
another floor, computes another difficulty and rejects the block.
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
Difficulty of the genesis. After one step at the floor the difficulty is
15,966,208, far above the minimum difficulty of 131,072. Any factor above
-2032 also gives a difficulty above the minimum.
"""

FLOOR = -99

FLOOR_DIFFICULTY = GENESIS_DIFFICULTY + GENESIS_DIFFICULTY // 2048 * FLOOR
"""Difficulty of a block after the genesis whose factor is held at -99."""


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "gap",
    [
        pytest.param(
            1_000,
            id="eip2_factor_is_the_floor",
        ),
        pytest.param(
            1_010,
            id="eip2_factor_one_below_the_floor",
        ),
        pytest.param(
            20_000,
            id="factor_far_below_the_floor",
        ),
    ],
)
def test_difficulty_at_the_floor(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    gap: int,
) -> None:
    """
    A block `gap` seconds after its parent has the difficulty of the floor.

    With a gap of 1,000 seconds the EIP-2 factor is exactly -99, and the
    EIP-100 factor is -110. With 1,010 seconds the EIP-2 factor would be
    -100. With 20,000 seconds both would be below -2000.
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
