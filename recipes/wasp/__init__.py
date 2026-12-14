"""
The Wasp fork adds the EIP-1559 transactions, transient storage, `MCOPY`,
the restriction of `SELFDESTRUCT` and the set code transactions of EIP-7702
to Ethereum Classic, on its proof of work rules (ECIP-1132).

The fee market of EIP-1559 is adopted with the base fee pinned at 0
(ECIP-1131): every block, the activation block included, has a base fee of
0, which is not computed from the parent, so nothing is burned and the
coinbase receives the whole price of the gas of a transaction. The gas
target of a block is its gas limit (an elasticity multiplier of 1), so the
gas limit does not double at activation. A header has 16 fields, the 15
of Spiral and the base fee, and an ommer is validated under the rules of
its own number, so a block can include an ommer numbered before the
activation block, without a base fee. The `BASEFEE` instruction (EIP-3198)
is not adopted. EIP-7702 is adopted without the other changes of Prague,
such as the calldata floor of EIP-7623. There are no blob transactions
(EIP-4844), no beacon block root (EIP-4788), no history contract
(EIP-2935), no withdrawals and no requests.

### Changes

- [EIP-1153: Transient storage opcodes][EIP-1153]
- [EIP-1559: Fee market change][EIP-1559], with the base fee pinned at 0
  (ECIP-1131)
- [EIP-5656: MCOPY instruction][EIP-5656]
- [EIP-6780: SELFDESTRUCT only in same transaction][EIP-6780]
- [EIP-7702: Set EOA account code][EIP-7702]

### Upgrade Schedule

Not scheduled. `FORK_CRITERIA` is `Unscheduled`, which orders Wasp after
every fork with an activation block. A chain configuration that schedules
Wasp gives it its activation block, before which the ommers of a block have
no base fee.

[EIP-1153]: https://eips.ethereum.org/EIPS/eip-1153
[EIP-1559]: https://eips.ethereum.org/EIPS/eip-1559
[EIP-5656]: https://eips.ethereum.org/EIPS/eip-5656
[EIP-6780]: https://eips.ethereum.org/EIPS/eip-6780
[EIP-7702]: https://eips.ethereum.org/EIPS/eip-7702
"""

from ethereum.fork_criteria import ForkCriteria, Unscheduled

FORK_CRITERIA: ForkCriteria = Unscheduled(order_index=0)
