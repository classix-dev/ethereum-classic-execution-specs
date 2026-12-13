"""
Monetary policy of Ethereum Classic: the block and ommer rewards of
[ECIP-1017], with the rounding of [ECIP-1039].

The recipes of the fork packages add this module to the package, and make
`fork.py` import `pay_rewards` from it in place of the Ethereum rewards
(change ECIP-1017 of `recipes/gotham/spec.toml`).

[ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
[ECIP-1039]: https://ecips.ethereumclassic.org/ECIPs/ecip-1039
"""

from typing import Protocol, Tuple

from ethereum_types.numeric import U256, Uint

from ethereum.state import Address

from . import vm
from .state_tracker import (
    TransactionState,
    create_ether,
    incorporate_tx_into_block,
)

BLOCK_REWARD = U256(5 * 10**18)
"""
Block reward of the first era. See [ECIP-1017].

[ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
"""

ERA_LENGTH = 5000000
"""
Number of blocks in an era. See [ECIP-1017].

[ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
"""


class Ommer(Protocol):
    """
    The fields of an ommer header that its reward reads. The ommers of a
    block are headers of the fork, or, in the first blocks of a fork that
    adds a header field, headers of the fork before.
    """

    @property
    def number(self) -> Uint:
        """The number of the ommer."""
        ...

    @property
    def coinbase(self) -> Address:
        """The miner of the ommer."""
        ...


def pay_rewards(
    block_env: vm.BlockEnvironment,
    ommers: Tuple[Ommer, ...],
) -> None:
    """
    Pay rewards to the block miner as well as the ommers miners, following
    the monetary policy of [ECIP-1017] with the rounding of [ECIP-1039].

    The blocks are divided in eras of ``ERA_LENGTH`` blocks, the first era
    starting at block 1. The reward of the block miner is ``BLOCK_REWARD``
    in the first era and is reduced by 20% in each following era, rounded
    down once (see `block_winner_reward`).

    For each ommer included in the block, the block miner receives an extra
    1/32 of its reward, rounded down per ommer. The miner of each ommer
    receives ``(8 - age) / 8`` of the block reward in the first era, as
    before, and the same 1/32 of the block miner's reward from the second
    era on.

    Parameters
    ----------
    block_env :
        The block scoped environment.
    ommers :
        List of ommers mentioned in the current block.

    [ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
    [ECIP-1039]: https://ecips.ethereumclassic.org/ECIPs/ecip-1039

    """
    rewards_state = TransactionState(parent=block_env.state)
    era = block_era(block_env.number)
    winner_reward = block_winner_reward(era)
    ommer_inclusion_reward = winner_reward // U256(32)

    ommer_count = U256(len(ommers))
    miner_reward = winner_reward + ommer_count * ommer_inclusion_reward
    create_ether(rewards_state, block_env.coinbase, miner_reward)

    for ommer in ommers:
        if era == 0:
            # Ommer age with respect to the current block.
            ommer_age = U256(block_env.number - ommer.number)
            ommer_miner_reward = (
                (U256(8) - ommer_age) * winner_reward
            ) // U256(8)
        else:
            ommer_miner_reward = ommer_inclusion_reward
        create_ether(rewards_state, ommer.coinbase, ommer_miner_reward)

    incorporate_tx_into_block(rewards_state)


def block_era(block_number: Uint) -> int:
    """
    Era of a block, counted from zero: blocks 1 to ``ERA_LENGTH`` are in era
    0 (the "Era 1" of [ECIP-1017]), the next ``ERA_LENGTH`` blocks in era 1,
    and so on. The genesis block is in era 0.

    [ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
    """
    number = int(block_number)
    if number == 0:
        return 0
    return (number - 1) // ERA_LENGTH


def block_winner_reward(era: int) -> U256:
    """
    Reward of the block miner in an era: ``BLOCK_REWARD`` reduced by 20% per
    era, computed as ``BLOCK_REWARD * 4**era // 5**era`` so that it is
    rounded down only once ([ECIP-1039]).

    [ECIP-1039]: https://ecips.ethereumclassic.org/ECIPs/ecip-1039
    """
    return U256(int(BLOCK_REWARD) * 4**era // 5**era)
