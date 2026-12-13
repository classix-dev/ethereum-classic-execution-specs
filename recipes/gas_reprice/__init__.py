"""
The Gas Reprice fork ([ECIP-1015]) raises the gas cost of IO-heavy
operations in response to the denial-of-service attacks of 2016. It is the
first Ethereum Classic fork after Ethereum left the chain with the DAO
fork, and it follows Homestead directly.

### Changes

- [EIP-150: Gas cost changes for IO-heavy operations][EIP-150]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 2,500,000 |

[ECIP-1015]: https://ecips.ethereumclassic.org/ECIPs/ecip-1015
[EIP-150]: https://eips.ethereum.org/EIPS/eip-150
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(2500000)
