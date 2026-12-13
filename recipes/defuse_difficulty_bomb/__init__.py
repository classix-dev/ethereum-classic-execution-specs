"""
The Defuse Difficulty Bomb fork removes the difficulty bomb
([ECIP-1041]). From this fork on, the difficulty of a block depends only on
the difficulty of its parent and the time between them.

### Changes

- [ECIP-1041: Remove Difficulty Bomb][ECIP-1041]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 5,900,000 |

[ECIP-1041]: https://ecips.ethereumclassic.org/ECIPs/ecip-1041
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(5900000)
