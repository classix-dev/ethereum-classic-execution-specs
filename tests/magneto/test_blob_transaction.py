"""
Blob transactions (EIP-4844, type 3) on Ethereum Classic.

Magneto adopts typed transactions (EIP-2718) and access list transactions
(type 1), but no Ethereum Classic fork adopts EIP-4844, so a type 3
transaction is invalid at every fork: before Magneto because typed
transactions do not exist yet, and from Magneto on because type 3 is not one
of the transaction types.

The same transaction is sent in the three forms of fixture that can hold an
invalid transaction. They reach the check of the transaction type in
different places of a client: a block is also rejected for its blob fields,
and a transaction test only asks for the transaction on its own, so the
state test is the one where nothing but the signature check of the type
stands between the transaction and its execution.
"""

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    Block,
    BlockchainTestFiller,
    Environment,
    Hash,
    StateTestFiller,
    Transaction,
    TransactionException,
    TransactionTestFiller,
)


def blob_transaction(pre: Alloc, recipient: Address) -> Transaction:
    """Return a type 3 transaction, which must be invalid."""
    return Transaction(
        ty=3,
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        gas_limit=100_000,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=1,
        max_fee_per_blob_gas=1,
        blob_versioned_hashes=[Hash(0x01 << 248)],
        error=TransactionException.TYPE_3_TX_PRE_FORK,
    )


def blob_transaction_block_invalid(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """Fill a block with a type 3 transaction, which must be invalid."""
    recipient = pre.fund_eoa(amount=0)
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[blob_transaction(pre, recipient)],
                exception=TransactionException.TYPE_3_TX_PRE_FORK,
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Magneto")
def test_blob_transaction_block_invalid_with_typed_transactions(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """A block with a type 3 transaction is invalid from Magneto on."""
    blob_transaction_block_invalid(blockchain_test, pre)


@pytest.mark.exception_test
@pytest.mark.valid_until("Thanos")
def test_blob_transaction_block_invalid_before_typed_transactions(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """A block with a type 3 transaction is invalid before Magneto."""
    blob_transaction_block_invalid(blockchain_test, pre)


@pytest.mark.exception_test
@pytest.mark.valid_from("Frontier")
def test_blob_transaction_rejected(
    transaction_test: TransactionTestFiller, pre: Alloc
) -> None:
    """A type 3 transaction is rejected on its own, outside of a block."""
    transaction_test(
        pre=pre,
        tx=blob_transaction(pre, pre.fund_eoa(amount=0)),
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Frontier")
def test_blob_transaction_state_test_rejected(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """A state test with a type 3 transaction expects it to fail."""
    state_test(
        env=Environment(),
        pre=pre,
        post={},
        tx=blob_transaction(pre, pre.fund_eoa(amount=0)),
    )
