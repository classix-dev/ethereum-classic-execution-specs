"""
The Gotham fork sets the monetary policy of Ethereum Classic ([ECIP-1017]):
from block 5,000,001 on, block and ommer rewards are reduced by 20% every
5,000,000 blocks, and ommer miners receive the same reward as the block miner
receives for including an ommer. [ECIP-1039] specifies how these rewards are
rounded.

### Changes

- [ECIP-1017: Monetary Policy and Final Modification to the Ethereum Classic
  Emission Schedule][ECIP-1017]
- [ECIP-1039: Monetary policy rounding specification][ECIP-1039]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 5,000,000 |

The rewards of the first era are those of the previous forks, so the first
block with different rewards is 5,000,001.

[ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
[ECIP-1039]: https://ecips.ethereumclassic.org/ECIPs/ecip-1039
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(5000000)
