"""
The Mystique fork ([ECIP-1104]) adopts the refund reduction and the new
code prefix rule of London. It does not adopt the fee market of EIP-1559
or the BASEFEE instruction of EIP-3198.

### Changes

- [EIP-3529: Reduction in refunds][EIP-3529]
- [EIP-3541: Reject new contract code starting with the 0xEF byte][EIP-3541]

### Upgrade Schedule

| Network | Block      |
| ------- | ---------- |
| Mainnet | 14,525,000 |

[ECIP-1104]: https://ecips.ethereumclassic.org/ECIPs/ecip-1104
[EIP-3529]: https://eips.ethereum.org/EIPS/eip-3529
[EIP-3541]: https://eips.ethereum.org/EIPS/eip-3541
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(14525000)
