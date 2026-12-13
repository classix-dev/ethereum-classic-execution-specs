"""
The Magneto fork ([ECIP-1103]) adopts the Berlin changes.

### Changes

- [EIP-2565: ModExp Gas Cost][EIP-2565]
- [EIP-2718: Typed Transaction Envelope][EIP-2718]
- [EIP-2929: Gas cost increases for state access opcodes][EIP-2929]
- [EIP-2930: Optional access lists][EIP-2930]

### Upgrade Schedule

| Network | Block      |
| ------- | ---------- |
| Mainnet | 13,189,133 |

[ECIP-1103]: https://ecips.ethereumclassic.org/ECIPs/ecip-1103
[EIP-2565]: https://eips.ethereum.org/EIPS/eip-2565
[EIP-2718]: https://eips.ethereum.org/EIPS/eip-2718
[EIP-2929]: https://eips.ethereum.org/EIPS/eip-2929
[EIP-2930]: https://eips.ethereum.org/EIPS/eip-2930
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(13189133)
