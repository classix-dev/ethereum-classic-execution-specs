"""
Test extCodeHashDeletedAccount.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccountFiller.yml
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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccountFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_deleted_account(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test extCodeHashDeletedAccount."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0xAAAAAAAA00000000000000000000000000000000)
    contract_2 = Address(0xDEADBEEF00000000000000000000000000000000)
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

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600073deadbeef00000000000000000000000000000000620249f0f1506020600060003e6000516000556020600060006000600073deadbeef00000000000000000000000000000001620249f0f1506020600060003e6000516001556020600060006000600073deadbeef00000000000000000000000000000002620249f0f1506020600060003e6000516002556020600060006000600073aaaaaaaa00000000000000000000000000000000620249f0f1506020600060006000600073deadbeef00000000000000000000000000000000620249f0f1506020600060003e6000516003556020600060006000600073deadbeef00000000000000000000000000000001620249f0f1506020600060003e6000516004556020600060006000600073deadbeef00000000000000000000000000000002620249f0f1506020600060003e60005160055500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("73deadbeef00000000000000000000000000000000ff00"),
    )
    pre[contract_2] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73aaaaaaaa000000000000000000000000000000003f60005260206000f300"
        ),
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000001)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73aaaaaaaa000000000000000000000000000000003b60005260206000f300"
        ),
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000002)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73aaaaaaaa000000000000000000000000000000003b6000600073aaaaaaaa000000000000000000000000000000003c60206000f300"  # noqa: E501
        ),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xAA174F6647C45E8A984F39062CA89CCC3588C787D91106CFD57DF387BD504EFC,  # noqa: E501
                        1: 0x17,  # noqa: E501
                        2: 0x73DEADBEEF00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
                        3: 0xAA174F6647C45E8A984F39062CA89CCC3588C787D91106CFD57DF387BD504EFC,  # noqa: E501
                        4: 0x17,  # noqa: E501
                        5: 0x73DEADBEEF00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640001,
                ),
                contract_1: Account.NONEXISTENT,
                contract_2: Account(balance=0x1BC16D674EC80000),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
