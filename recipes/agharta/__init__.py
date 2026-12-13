"""
The Agharta fork ([ECIP-1056]) adopts the Constantinople changes as they
were activated in Petersburg, that is without EIP-1283, and without the
reward and difficulty bomb changes of EIP-1234.

### Changes

- [EIP-145: Bitwise shifting instructions in EVM][EIP-145]
- [EIP-1014: Skinny CREATE2][EIP-1014]
- [EIP-1052: EXTCODEHASH opcode][EIP-1052]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 9,573,000 |

[ECIP-1056]: https://ecips.ethereumclassic.org/ECIPs/ecip-1056
[EIP-145]: https://eips.ethereum.org/EIPS/eip-145
[EIP-1014]: https://eips.ethereum.org/EIPS/eip-1014
[EIP-1052]: https://eips.ethereum.org/EIPS/eip-1052
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(9573000)
