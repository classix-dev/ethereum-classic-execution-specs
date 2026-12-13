"""
Test transactionCollidingWithNonEmptyAccount_send.

Ported from:
src/GeneralStateTestsFiller/stEIP3607/transactionCollidingWithNonEmptyAccount_sendFiller.yml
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
        "src/GeneralStateTestsFiller/stEIP3607/transactionCollidingWithNonEmptyAccount_sendFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.exception_test
def test_transaction_colliding_with_non_empty_account_send(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test transactionCollidingWithNonEmptyAccount_send."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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

    pre[contract_0] = EmptyAccount()
    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0xDE0B6B3A7640000, code=Bytes("6000600155"))

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=0x186A0,
        error=TransactionException.SENDER_NOT_EOA,
    )
    post: dict = {}

    state_test(env=env, pre=pre, post=post, tx=tx)
