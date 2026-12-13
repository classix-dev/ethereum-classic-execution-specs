"""
Test extCodeHashChangedAccount.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashChangedAccountFiller.json
"""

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
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashChangedAccountFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_changed_account(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test extCodeHashChangedAccount."""
    contract_0 = Address(0xDEADBEEF00000000000000000000000000000000)
    contract_1 = Address(0xDEADBEEF00000000000000000000000000000001)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73deadbeef000000000000000000000000000000013f60005573deadbeef000000000000000000000000000000013b60015560006000600060006103e873deadbeef0000000000000000000000000000000162010000f15073deadbeef000000000000000000000000000000013f60025573deadbeef000000000000000000000000000000013b6003550000"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("600060006000f05061123460005500")
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000002)] = Account(
        balance=0xDE0B6B3A7640000
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        contract_0: Account(
            storage={
                0: 0xE632E0DF9DBA0723DA1642EC61B48D5D69F8BB794BB1E0875FC2171F7627C47B,  # noqa: E501
                1: 0xF,  # noqa: E501
                2: 0xE632E0DF9DBA0723DA1642EC61B48D5D69F8BB794BB1E0875FC2171F7627C47B,  # noqa: E501
                3: 0xF,  # noqa: E501
            },
        ),
        contract_1: Account(
            storage={0: 0x1234}, balance=0xDE0B6B3A76403E8, nonce=1
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
