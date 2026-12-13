"""
The Spiral fork ([ECIP-1109]) adopts the Shanghai changes to the virtual
machine. It does not adopt withdrawals (EIP-4895), which belong to proof
of stake, or the replacement of DIFFICULTY by PREVRANDAO (EIP-4399).
SELFDESTRUCT is deprecated ([EIP-6049]), which does not change its
behaviour.

### Changes

- [EIP-3651: Warm COINBASE][EIP-3651]
- [EIP-3855: PUSH0 instruction][EIP-3855]
- [EIP-3860: Limit and meter initcode][EIP-3860]
- [EIP-6049: Deprecate SELFDESTRUCT][EIP-6049]

### Upgrade Schedule

| Network | Block      |
| ------- | ---------- |
| Mainnet | 19,250,000 |

[ECIP-1109]: https://ecips.ethereumclassic.org/ECIPs/ecip-1109
[EIP-3651]: https://eips.ethereum.org/EIPS/eip-3651
[EIP-3855]: https://eips.ethereum.org/EIPS/eip-3855
[EIP-3860]: https://eips.ethereum.org/EIPS/eip-3860
[EIP-6049]: https://eips.ethereum.org/EIPS/eip-6049
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(19250000)
