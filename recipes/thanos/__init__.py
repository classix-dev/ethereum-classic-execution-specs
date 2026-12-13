"""
The Thanos fork ([ECIP-1099]) doubles the length of the proof-of-work
epoch, from 30,000 to 60,000 blocks, so that the Ethash dataset grows at
half the rate. The resulting algorithm is called Etchash (see `etchash`).
The execution rules do not change.

### Changes

- [ECIP-1099: Calibrate Epoch Duration][ECIP-1099]

### Upgrade Schedule

| Network | Block      |
| ------- | ---------- |
| Mainnet | 11,700,000 |

[ECIP-1099]: https://ecips.ethereumclassic.org/ECIPs/ecip-1099
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(11700000)
