"""Activation of Magneto (ECIP-1103) at a block number."""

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


@pytest.mark.valid_at_transition_to("Magneto")
def test_cold_balance_cost_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `BALANCE` of an account not accessed before in the transaction costs 700
    gas before the fork (EIP-1884) and 2600 gas from the activation block on
    (EIP-2929).

    Each block stores, under its number, the gas used by `PUSH20`,
    `BALANCE`, `POP` and `GAS`: 7 gas plus the cost of `BALANCE`.
    """
    sender = pre.fund_eoa()
    other = pre.fund_eoa(amount=1)
    code = (
        Op.GAS
        + Op.BALANCE(other)
        + Op.POP
        + Op.GAS
        + Op.SWAP1
        + Op.SUB
        + Op.NUMBER
        + Op.SSTORE
    )
    contract = pre.deploy_contract(code)
    blocks = [
        Block(txs=[Transaction(sender=sender, to=contract, gas_limit=100_000)])
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 7 + (700 if number < ACTIVATION_BLOCK else 2600)
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )
