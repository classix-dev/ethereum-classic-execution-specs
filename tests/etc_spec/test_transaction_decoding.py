"""
Decoding of the transactions of a block body, from Magneto on (EIP-2718).

A block body that does not decode cannot be built by the test framework,
so no fixture covers these rules.
"""

from importlib import import_module

import pytest

from ethereum.exceptions import InvalidBlock

TYPED_TRANSACTION_FORKS = ["magneto", "mystique", "spiral", "wasp"]
UNKNOWN_TRANSACTION_TYPES = {
    "magneto": [0, 2, 3, 4, 0x7F],
    "mystique": [0, 2, 3, 4, 0x7F],
    "spiral": [0, 2, 3, 4, 0x7F],
    "wasp": [0, 3, 5, 0x7F],
}
"""Transaction types that each fork does not know."""


@pytest.mark.parametrize("package", TYPED_TRANSACTION_FORKS)
def test_empty_typed_transaction(package: str) -> None:
    """A typed transaction with no bytes at all is invalid."""
    transactions = import_module(f"ethereum.forks.{package}.transactions")
    with pytest.raises(InvalidBlock):
        transactions.decode_transaction(b"")


@pytest.mark.parametrize(
    "package,transaction_type",
    [
        (package, transaction_type)
        for package, types in UNKNOWN_TRANSACTION_TYPES.items()
        for transaction_type in types
    ],
)
def test_unknown_transaction_type(package: str, transaction_type: int) -> None:
    """
    Type 1 is the only typed transaction from Magneto to Spiral. Wasp adds
    types 2 (EIP-1559) and 4 (EIP-7702), but not type 3 (EIP-4844).
    """
    transactions = import_module(f"ethereum.forks.{package}.transactions")
    exceptions = import_module(f"ethereum.forks.{package}.exceptions")
    with pytest.raises(exceptions.TransactionTypeError):
        transactions.decode_transaction(bytes([transaction_type]) + b"\xc0")
