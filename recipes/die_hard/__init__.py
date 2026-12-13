"""
The Die Hard fork adds replay protection with the Ethereum Classic chain
identifier (61), raises the cost of the `EXP` instruction, and pauses the
growth of the difficulty bomb ([ECIP-1010]).

### Changes

- [EIP-155: Simple replay attack protection][EIP-155]
- [EIP-160: EXP cost increase][EIP-160]
- [ECIP-1010: Delay Difficulty Bomb Explosion][ECIP-1010]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 3,000,000 |

[ECIP-1010]: https://ecips.ethereumclassic.org/ECIPs/ecip-1010
[EIP-155]: https://eips.ethereum.org/EIPS/eip-155
[EIP-160]: https://eips.ethereum.org/EIPS/eip-160
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(3000000)
