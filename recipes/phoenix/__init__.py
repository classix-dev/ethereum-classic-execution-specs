"""
The Phoenix fork ([ECIP-1088]) adopts the Istanbul changes.

### Changes

- [EIP-152: Add BLAKE2 compression function `F` precompile][EIP-152]
- [EIP-1108: Reduce alt_bn128 precompile gas costs][EIP-1108]
- [EIP-1344: ChainID opcode][EIP-1344]
- [EIP-1884: Repricing for trie-size-dependent opcodes][EIP-1884]
- [EIP-2028: Transaction data gas cost reduction][EIP-2028]
- [EIP-2200: Structured Definitions for Net Gas Metering][EIP-2200]

### Upgrade Schedule

| Network | Block      |
| ------- | ---------- |
| Mainnet | 10,500,839 |

[ECIP-1088]: https://ecips.ethereumclassic.org/ECIPs/ecip-1088
[EIP-152]: https://eips.ethereum.org/EIPS/eip-152
[EIP-1108]: https://eips.ethereum.org/EIPS/eip-1108
[EIP-1344]: https://eips.ethereum.org/EIPS/eip-1344
[EIP-1884]: https://eips.ethereum.org/EIPS/eip-1884
[EIP-2028]: https://eips.ethereum.org/EIPS/eip-2028
[EIP-2200]: https://eips.ethereum.org/EIPS/eip-2200
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(10500839)
