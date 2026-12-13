"""Refund reduction of EIP-3529 at the activation of Mystique."""

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)

ACTIVATION_BLOCK = 5
BALANCE = 10**18

# Intrinsic gas, two pushes, and a cold SSTORE that clears a slot
# (EIP-2929, EIP-2200): 21000 + 6 + 2100 + 2900.
GAS_BEFORE_REFUND = 26_006


@pytest.mark.valid_at_transition_to("Mystique")
def test_storage_clear_refund_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    Clearing a storage slot refunds 15000 gas, capped at half the gas used,
    before the fork, and 4800 gas, capped at a fifth of the gas used, from
    the activation block on.

    One transaction in the block before the activation block and one in the
    activation block each clear a slot, with a gas price of 1. The sender
    balances show the gas used after the refund.
    """
    blocks: list[Block] = []
    post: dict[Address, Account] = {}
    for number in (ACTIVATION_BLOCK - 1, ACTIVATION_BLOCK):
        sender = pre.fund_eoa(amount=BALANCE)
        contract = pre.deploy_contract(Op.SSTORE(0, 0), storage={0: 1})
        if number < ACTIVATION_BLOCK:
            refund = min(15_000, GAS_BEFORE_REFUND // 2)
        else:
            refund = min(4_800, GAS_BEFORE_REFUND // 5)
        while len(blocks) < number - 1:
            blocks.append(Block())
        blocks.append(
            Block(
                txs=[
                    Transaction(
                        sender=sender,
                        to=contract,
                        gas_limit=100_000,
                        gas_price=1,
                    )
                ]
            )
        )
        post[sender] = Account(
            balance=BALANCE - (GAS_BEFORE_REFUND - refund), nonce=1
        )
        post[contract] = Account(storage={0: 0})
    blockchain_test(pre=pre, blocks=blocks, post=post)
