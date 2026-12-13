"""Activation of Gas Reprice (ECIP-1015) at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)
from execution_testing.forks import Fork

ACTIVATION_BLOCK = 5


@pytest.mark.valid_at_transition_to("GasReprice")
def test_balance_cost_changes_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    `BALANCE` costs 20 gas before the fork and 400 gas from the activation
    block on (EIP-150).

    Each block stores, under its number, the gas used by `ADDRESS`,
    `BALANCE`, `POP` and `GAS`: 6 gas plus the cost of `BALANCE`.
    """
    sender = pre.fund_eoa()
    code = (
        Op.GAS
        + Op.BALANCE(Op.ADDRESS)
        + Op.POP
        + Op.GAS
        + Op.SWAP1
        + Op.SUB
        + Op.NUMBER
        + Op.SSTORE
    )
    contract = pre.deploy_contract(code)
    blocks = [
        Block(
            txs=[
                Transaction(
                    sender=sender,
                    to=contract,
                    gas_limit=100_000,
                    protected=fork.transitions_from().supports_protected_txs(),
                )
            ]
        )
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 6 + (20 if number < ACTIVATION_BLOCK else 400)
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )
