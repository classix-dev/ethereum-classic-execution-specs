"""Activation of Phoenix (ECIP-1088) at a block number."""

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
CHAIN_ID = 61


@pytest.mark.valid_at_transition_to("Phoenix")
def test_chainid_available_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `CHAINID` is an invalid instruction before the fork and returns 61, the
    chain identifier of Ethereum Classic mainnet, from the activation block
    on (EIP-1344).

    Each block calls a contract that stores the result of `CHAINID` under
    the block number. Before the activation block the call fails and stores
    nothing.
    """
    sender = pre.fund_eoa()
    contract = pre.deploy_contract(Op.SSTORE(Op.NUMBER, Op.CHAINID))
    blocks = [
        Block(txs=[Transaction(sender=sender, to=contract, gas_limit=100_000)])
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 0 if number < ACTIVATION_BLOCK else CHAIN_ID
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )
