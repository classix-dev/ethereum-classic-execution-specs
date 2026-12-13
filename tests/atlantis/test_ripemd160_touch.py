"""
The RIPEMD160 exemption of EIP-161 state clearing.

A call that fails normally reverts the touches it made. A failed call to the
RIPEMD160 precompile (0x03), or a failed call whose subcalls touched 0x03,
keeps the touch of 0x03, so an empty account at 0x03 is deleted at the end
of the transaction. Clients adopted this to preserve the
history of Ethereum block 2,675,119, and Ethereum Classic clients apply it
from Atlantis, the fork that adopts EIP-161.

Empty accounts cannot be given in the pre-state, so the first block, before
Atlantis, creates the empty account at 0x03 with a successful call.

When the framework checks the post-state it treats an empty account as
absent, so it cannot tell whether 0x03 was deleted. The fixture can: 0x03
is in its post-state, and in its state root, only if it was not deleted.

The other forks, which cannot create an empty account, get the account
with a storage slot in the pre-state instead. Storage does not count for
EIP-161, which calls an account empty when it has no balance, no nonce and
no code, so the account is empty, the framework does not take it for an
empty one, and it is in the post-state as long as it is not deleted.
"""

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    StateTestFiller,
    Transaction,
)

ACTIVATION_BLOCK = 5
RIPEMD160 = Address(0x03)


@pytest.mark.valid_at_transition_to("Atlantis")
@pytest.mark.parametrize("touch", ["failed_call", "failed_caller", "none"])
def test_failed_call_deletes_empty_ripemd160(
    blockchain_test: BlockchainTestFiller, pre: Alloc, touch: str
) -> None:
    """
    After the activation block, a failed call to the empty account at 0x03
    deletes it, and so does a successful call to 0x03 made by a call that
    fails. A transaction that does not touch 0x03 leaves it.
    """
    sender = pre.fund_eoa()
    create = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(gas=100_000, address=RIPEMD160))
    )
    if touch == "failed_call":
        code = Op.SSTORE(0, Op.CALL(gas=1, address=RIPEMD160))
    elif touch == "failed_caller":
        caller = pre.deploy_contract(
            Op.POP(Op.CALL(gas=100_000, address=RIPEMD160)) + Op.INVALID
        )
        code = Op.SSTORE(0, Op.CALL(gas=200_000, address=caller))
    else:
        code = Op.SSTORE(0, 2)
    later = pre.deploy_contract(code + Op.SSTORE(1, 1))
    blocks = [Block(txs=[Transaction(sender=sender, to=create)])]
    blocks += [Block() for _ in range(ACTIVATION_BLOCK - 2)]
    blocks.append(Block(txs=[Transaction(sender=sender, to=later)]))
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={
            create: Account(storage={0: 1}),
            later: Account(storage={0: 2 if touch == "none" else 0, 1: 1}),
        },
    )


@pytest.mark.valid_from("Atlantis")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("touch", ["failed_call", "failed_caller", "none"])
def test_failed_call_deletes_empty_ripemd160_in_fork(
    state_test: StateTestFiller, pre: Alloc, touch: str
) -> None:
    """
    In a transaction of the fork, a failed call to the empty account at
    0x03 deletes it, and so does a successful call to 0x03 made by a call
    that fails. A transaction that does not touch 0x03 leaves it.
    """
    pre[RIPEMD160] = Account(storage={1: 1})
    if touch == "failed_call":
        code = Op.SSTORE(0, Op.CALL(gas=1, address=RIPEMD160))
    elif touch == "failed_caller":
        caller = pre.deploy_contract(
            Op.POP(Op.CALL(gas=100_000, address=RIPEMD160)) + Op.INVALID
        )
        code = Op.SSTORE(0, Op.CALL(gas=200_000, address=caller))
    else:
        code = Op.SSTORE(0, 2)
    contract = pre.deploy_contract(code + Op.SSTORE(1, 1))
    tx = Transaction(sender=pre.fund_eoa(), to=contract, gas_limit=500_000)
    state_test(
        pre=pre,
        tx=tx,
        post={
            contract: Account(storage={0: 2 if touch == "none" else 0, 1: 1}),
            RIPEMD160: (
                Account(storage={1: 1})
                if touch == "none"
                else Account.NONEXISTENT
            ),
        },
    )
