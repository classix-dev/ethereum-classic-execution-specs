"""
Test extCodeHashCreatedAndDeletedAccountRecheckInOuterCall.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashCreatedAndDeletedAccountRecheckInOuterCallFiller.json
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
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashCreatedAndDeletedAccountRecheckInOuterCallFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_created_and_deleted_account_recheck_in_outer_call(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test extCodeHashCreatedAndDeletedAccountRecheckInOuterCall."""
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
            "6010601180604460803960806000f56000526000513f6000556000513b6001556000600060006000600060005162010000f1506000513f6002556000513b6003550000fe600480600d6000396000f300fe6000ff00"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000600060006000600073deadbeef0000000000000000000000000000000062020000f15073123f4c415171383dcf6f3ac6c3b70fe321e11b5e3f60005573123f4c415171383dcf6f3ac6c3b70fe321e11b5e3b6001550000"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        Address(
            0x7BE7677A20A298FF0676AB31F91A0A923F8D9471
        ): Account.NONEXISTENT,
        contract_0: Account(
            storage={
                0: 0x73C5F15B1290FD9E66722596C2FA1E1C9341F7ACB185530DCE0BF0E0FEC7DFC6,  # noqa: E501
                1: 4,  # noqa: E501
                2: 0x73C5F15B1290FD9E66722596C2FA1E1C9341F7ACB185530DCE0BF0E0FEC7DFC6,  # noqa: E501
                3: 4,  # noqa: E501
            },
        ),
        contract_1: Account(
            storage={
                0: 0x73C5F15B1290FD9E66722596C2FA1E1C9341F7ACB185530DCE0BF0E0FEC7DFC6,  # noqa: E501
                1: 4,  # noqa: E501
            },
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
