"""
The inputs of the difficulty fixtures, as plain values.

`tools/difficulty/` combines these values into the vectors of every fork
that has an activation block, and computes each expected difficulty with
the `calculate_block_difficulty` function of the fork package. The values
are chosen at the boundaries of the rules of that function, which are:

- the Frontier rule: the difficulty goes up when the block is less than 13
  seconds after its parent, and down otherwise, by the parent difficulty
  divided by 2048 (rounded down);
- the Homestead rule (EIP-2): the difficulty changes by the parent
  difficulty divided by 2048 (rounded down), times a factor of
  `1 - seconds // 10`, which is at least -99;
- the rule of EIP-100: the same, with a factor of
  `(2 if the parent has ommers else 1) - seconds // 9`, which is also at
  least -99;
- the difficulty bomb, which in Frontier and Homestead adds
  `2 ** (period - 2)` for the period `block // 100000`, from period 2 on;
- the minimum difficulty, 131072, which applies after the adjustment and
  the bomb.

Every list holds integers. Each constant says which boundary its values
cover.
"""

PARENT_TIMESTAMP = 1_000_000
"""Timestamp of the parent of a vector, unless it says otherwise."""

WIDE_PARENT_TIMESTAMP = 2**32 - 1
"""A parent timestamp that does not fit 31 bits, and is the largest of 32."""

PERIOD = 100_000
"""Blocks in a bomb period."""

PARENT_DIFFICULTIES = [
    # The minimum difficulty and its neighbours. 131136 less 64, the
    # Frontier step at this difficulty, is exactly the minimum.
    131072,
    131073,
    131135,
    131136,
    131137,
    # The last difficulty whose step is 64 and the first whose step is 65.
    133119,
    133120,
    # Remainders modulo 2048 of a difficulty far above the minimum. Times
    # 99, the remainder 20 stays under 2048 and the remainder 21 does not,
    # so the two orders of the multiplication and the division of the
    # Homestead rule differ from 21 on. 1023 and 1024 are around half the
    # divisor; 2047 is the largest remainder.
    2**50 + 0,
    2**50 + 1,
    2**50 + 20,
    2**50 + 21,
    2**50 + 1023,
    2**50 + 1024,
    2**50 + 2047,
    # Wider than 64 bits.
    2**64 - 1,
    2**64 + 21,
    2**127 + 1024,
]
"""Parent difficulties of the grid."""

SECONDS = [
    # Around the 13 second threshold of the Frontier rule.
    12,
    13,
    14,
    # The first steps of the Homestead rule (10 second steps), and its
    # floor of -99, which 1000 seconds reaches and 1010 exceeds.
    1,
    9,
    10,
    11,
    19,
    20,
    21,
    29,
    30,
    989,
    990,
    999,
    1000,
    1009,
    1010,
    # Far beyond the floor, and a time difference of 32 bits.
    100_000,
    2**32,
    # The steps of EIP-100 (9 second steps), and its floor of -99, which is
    # reached at 900 seconds without ommers in the parent and at 909 with
    # them, and passed at 909 and at 918.
    8,
    17,
    18,
    26,
    27,
    28,
    891,
    899,
    900,
    908,
    909,
    917,
    918,
]
"""Seconds between the parent and the block, in the grid."""

FACTOR_SECONDS = [10 * k for k in range(1, 102)] + [
    9 * k for k in range(1, 103)
]
"""
One time difference for each factor of the Homestead rule, from 0 down to
-99, and one past it; and one for each factor of the EIP-100 rule, from 2
down to -99, and one past it.
"""

FACTOR_DIFFICULTY = 2**50 + 2047
"""
Parent difficulty of the factor vectors: its remainder modulo 2048 is the
largest, so a different order of the multiplication and the division gives a
different result for every factor.
"""

EDGE_DIFFICULTIES = [2**50 + 21, 2**50 + 1024]
"""Parent difficulties of the vectors at the last block of a fork."""

EDGE_SECONDS = [1, 13, 20, 1010]
"""Time differences of the vectors at the last block of a fork."""

PERIOD_DIFFICULTY = 2**50 + 1024
"""Parent difficulty of the vectors around the edges of a bomb period."""

PERIOD_SECONDS = [1, 20]
"""Time differences of the vectors around the edges of a bomb period."""
