"""
The Atlantis fork ([ECIP-1054]) adopts the state trie clearing and contract
code size limit of Spurious Dragon and the Byzantium changes, except the
reward and difficulty bomb changes of EIP-649. Ethereum Classic keeps the
rewards of [ECIP-1017] and has no difficulty bomb.

### Changes

- [EIP-100: Change difficulty adjustment to target mean block time including
  uncles][EIP-100]
- [EIP-140: REVERT instruction][EIP-140]
- [EIP-161: State trie clearing][EIP-161]
- [EIP-170: Contract code size limit][EIP-170]
- [EIP-196: Precompiled contracts for addition and scalar multiplication on
  the elliptic curve alt_bn128][EIP-196]
- [EIP-197: Precompiled contracts for optimal ate pairing check on the
  elliptic curve alt_bn128][EIP-197]
- [EIP-198: Big integer modular exponentiation][EIP-198]
- [EIP-211: New opcodes: RETURNDATASIZE and RETURNDATACOPY][EIP-211]
- [EIP-214: New opcode STATICCALL][EIP-214]
- [EIP-658: Embedding transaction status code in receipts][EIP-658]

### Upgrade Schedule

| Network | Block     |
| ------- | --------- |
| Mainnet | 8,772,000 |

[ECIP-1054]: https://ecips.ethereumclassic.org/ECIPs/ecip-1054
[ECIP-1017]: https://ecips.ethereumclassic.org/ECIPs/ecip-1017
[EIP-100]: https://eips.ethereum.org/EIPS/eip-100
[EIP-140]: https://eips.ethereum.org/EIPS/eip-140
[EIP-161]: https://eips.ethereum.org/EIPS/eip-161
[EIP-170]: https://eips.ethereum.org/EIPS/eip-170
[EIP-196]: https://eips.ethereum.org/EIPS/eip-196
[EIP-197]: https://eips.ethereum.org/EIPS/eip-197
[EIP-198]: https://eips.ethereum.org/EIPS/eip-198
[EIP-211]: https://eips.ethereum.org/EIPS/eip-211
[EIP-214]: https://eips.ethereum.org/EIPS/eip-214
[EIP-658]: https://eips.ethereum.org/EIPS/eip-658
"""

from ethereum.fork_criteria import ByBlockNumber, ForkCriteria

FORK_CRITERIA: ForkCriteria = ByBlockNumber(8772000)
