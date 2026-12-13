"""
The pause of the difficulty bomb of [ECIP-1010].

The recipes of the fork packages that have the pause add this module to the
package, and make `calculate_block_difficulty` of `fork.py` call
`bomb_periods` (change ECIP-1010 of `recipes/die_hard/spec.toml`).

[ECIP-1010]: https://ecips.ethereumclassic.org/ECIPs/ecip-1010
"""

from ethereum_types.numeric import Uint

BOMB_PAUSE_BLOCK = 3000000
"""
First block at which the difficulty bomb stops growing. See [ECIP-1010].

[ECIP-1010]: https://ecips.ethereumclassic.org/ECIPs/ecip-1010
"""

BOMB_CONTINUE_BLOCK = 5000000
"""
First block at which the difficulty bomb grows again, delayed by the length
of the pause. See [ECIP-1010].

[ECIP-1010]: https://ecips.ethereumclassic.org/ECIPs/ecip-1010
"""


def bomb_periods(block_number: Uint) -> int:
    """
    Number of periods of 100,000 blocks the difficulty bomb has grown by,
    paused between `BOMB_PAUSE_BLOCK` and `BOMB_CONTINUE_BLOCK` and delayed
    by the length of the pause afterwards. See [ECIP-1010].

    The bomb adds `2 ** bomb_periods(block_number)` to the difficulty when
    the number of periods is not negative.

    [ECIP-1010]: https://ecips.ethereumclassic.org/ECIPs/ecip-1010
    """
    number = int(block_number)
    if number < BOMB_PAUSE_BLOCK:
        return (number // 100000) - 2
    if number < BOMB_CONTINUE_BLOCK:
        return (BOMB_PAUSE_BLOCK // 100000) - 2
    delay = (BOMB_CONTINUE_BLOCK - BOMB_PAUSE_BLOCK) // 100000
    return (number // 100000) - delay - 2
