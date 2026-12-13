"""
Decoding of the transactions of a block body, from Magneto on (EIP-2718).

A block body that does not decode cannot be built by the test framework,
so no fixture covers these rules.
"""

from importlib import import_module

import pytest

from ethereum.exceptions import InvalidBlock

TYPED_TRANSACTION_FORKS = ["magneto", "mystique", "spiral"]


@pytest.mark.parametrize("package", TYPED_TRANSACTION_FORKS)
def test_empty_typed_transaction(package: str) -> None:
    """A typed transaction with no bytes at all is invalid."""
    transactions = import_module(f"ethereum.forks.{package}.transactions")
    with pytest.raises(InvalidBlock):
        transactions.decode_transaction(b"")


@pytest.mark.parametrize("package", TYPED_TRANSACTION_FORKS)
@pytest.mark.parametrize("transaction_type", [0, 2, 3, 4, 0x7F])
def test_unknown_transaction_type(package: str, transaction_type: int) -> None:
    """Type 1 is the only typed transaction of Magneto and later forks."""
    transactions = import_module(f"ethereum.forks.{package}.transactions")
    exceptions = import_module(f"ethereum.forks.{package}.exceptions")
    with pytest.raises(exceptions.TransactionTypeError):
        transactions.decode_transaction(bytes([transaction_type]) + b"\xc0")
