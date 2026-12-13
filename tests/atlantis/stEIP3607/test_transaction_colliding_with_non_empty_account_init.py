"""
Account with non-empty code attempts to send tx to create a contract.

Ported from:
src/GeneralStateTestsFiller/stEIP3607/transactionCollidingWithNonEmptyAccount_initFiller.yml
"""  # noqa: E501

import pytest
from execution_testing import (
    EOA,
    Account,
    Address,
    Alloc,
    Bytes,
    Environment,
    StateTestFiller,
    Transaction,
    TransactionException,
)

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stEIP3607/transactionCollidingWithNonEmptyAccount_initFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Atlantis")
@pytest.mark.pre_alloc_mutable
@pytest.mark.exception_test
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
def test_transaction_colliding_with_non_empty_account_init(
    state_test: StateTestFiller, pre: Alloc, d: int
) -> None:
    """Account with non-empty code attempts to send tx to create a contract."""
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0xFF112233445566,
        number=1,
        timestamp=0x3E8,
    )

    pre[coinbase] = Account(nonce=1)
    pre[Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F)] = EmptyAccount()
    pre[sender] = Account(balance=0xDE0B6B3A7640000, code=Bytes("00"))
    pre[Address(0xD0D0D0D0D0D0D0D0D0D0D0D0D0D0D0D0D0D0D0D0)] = Account(
        code=Bytes("00")
    )

    tx_data = [
        Bytes("00"),
        Bytes("60206000f3"),
        Bytes(
            "600060006000600061271073d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d05af150"  # noqa: E501
        ),
        Bytes(
            "600060006000600073d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d0d05af450"
        ),
    ]

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        value=0x186A0,
        error=TransactionException.SENDER_NOT_EOA,
    )
    post: dict = {}

    state_test(env=env, pre=pre, post=post, tx=tx)
