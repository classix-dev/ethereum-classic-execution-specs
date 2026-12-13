"""Activation of Spiral (ECIP-1109) at a block number."""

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


@pytest.mark.valid_at_transition_to("Spiral")
def test_push0_available_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `PUSH0` is an invalid instruction before the fork and is available from
    the activation block on (EIP-3855).

    Each block calls a contract that runs `PUSH0` and then stores 1 under the
    block number. Before the activation block the call fails and stores
    nothing.
    """
    sender = pre.fund_eoa()
    code = Op.PUSH0 + Op.POP + Op.SSTORE(Op.NUMBER, 1)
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
