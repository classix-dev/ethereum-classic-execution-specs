"""
Fee market transactions (EIP-1559, type 2) on Ethereum Classic.

Magneto adopts typed transactions (EIP-2718) and access list transactions
(type 1), but not EIP-1559: a type 2 transaction is invalid until Wasp
adopts it (see `tests/wasp`).
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Transaction,
    TransactionException,
)


@pytest.mark.exception_test
@pytest.mark.valid_from("Magneto")
@pytest.mark.valid_until("Spiral")
def test_fee_market_transaction_invalid(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """A block with a type 2 transaction is invalid."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        ty=2,
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=1,
        error=TransactionException.TYPE_2_TX_PRE_FORK,
    )
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[tx],
                exception=TransactionException.TYPE_2_TX_PRE_FORK,
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )
