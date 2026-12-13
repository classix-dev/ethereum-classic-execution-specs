"""Activation of Defuse Difficulty Bomb at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Transaction,
)


@pytest.mark.valid_at_transition_to("DefuseDifficultyBomb")
def test_chain_continues_through_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    Blocks before, at and after the activation block are valid.

    The rules this fork changes only apply at block numbers no test reaches,
    so this test checks that a client switches to the fork at the block the
    fixture names and keeps accepting blocks.
    """
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)
    blocks = [
        Block(txs=[Transaction(sender=sender, to=recipient, value=1)])
        for _ in range(6)
    ]
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={recipient: Account(balance=6)},
    )
