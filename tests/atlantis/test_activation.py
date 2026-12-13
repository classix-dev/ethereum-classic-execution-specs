"""Activation of Atlantis (ECIP-1054) at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)

ACTIVATION_BLOCK = 5


@pytest.mark.valid_at_transition_to("Atlantis")
def test_returndatasize_available_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `RETURNDATASIZE` is an invalid instruction before the fork and is
    available from the activation block on (EIP-211).

    Each block calls a contract that runs `RETURNDATASIZE` and then stores 1
    under the block number. Before the activation block the call fails and
    stores nothing.
    """
    sender = pre.fund_eoa()
    code = Op.RETURNDATASIZE + Op.POP + Op.SSTORE(Op.NUMBER, 1)
    contract = pre.deploy_contract(code)
    blocks = [
        Block(txs=[Transaction(sender=sender, to=contract, gas_limit=100_000)])
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 0 if number < ACTIVATION_BLOCK else 1
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )
