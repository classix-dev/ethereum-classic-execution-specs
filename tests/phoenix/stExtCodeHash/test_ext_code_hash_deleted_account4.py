"""
Test extCodeHashDeletedAccount4.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount4Filler.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount4Filler.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_deleted_account4(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test extCodeHashDeletedAccount4."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0xBBBBBBBB00000000000000000000000000000000)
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
            "6000603d80609460003960006000f560005260005160005560016020526020600060206020600073bbbbbbbb00000000000000000000000000000000620249f0f1506020600060006000600073cccccccc00000000000000000000000000000000620249f0f15060046040526020600060206040600073bbbbbbbb00000000000000000000000000000000620249f0f1500000fe73dddddddd000000000000000000000000000000003b6000526000516000602073dddddddd000000000000000000000000000000003c6000516020f300"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060003773c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783f6000515560016000510160005273c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783b60005155600051546000602073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783c6001600051016000526020516000515500"  # noqa: E501
        ),
    )
    pre[Address(0xCCCCCCCC00000000000000000000000000000000)] = Account(
        code=Bytes(
            "6020600060006000600073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa78620249f0f100"  # noqa: E501
        ),
    )
    pre[Address(0xDDDDDDDD00000000000000000000000000000000)] = Account(
        code=Bytes("73bbbbbbbb00000000000000000000000000000000ff00")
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
            storage={0: 0xC5691DC90D9FD2A2E9A5FA5BD28BF77FFD60AA78},
            balance=0xDE0B6B3A7640001,
        ),
        contract_1: Account(
            storage={
                1: 0xBC0E1B58B60BFFD44555BF2C703DA0FC6E1E3971797E9C5554512D69F45E7A52,  # noqa: E501
                2: 0x17,  # noqa: E501
                3: 0x73BBBBBBBB00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
                4: 0xBC0E1B58B60BFFD44555BF2C703DA0FC6E1E3971797E9C5554512D69F45E7A52,  # noqa: E501
                5: 0x17,  # noqa: E501
                6: 0x73BBBBBBBB00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
            },
            balance=0xDE0B6B3A7640000,
        ),
        Address(
            0xE713449C212D891357CC2966816B1D528CFB59E0
        ): Account.NONEXISTENT,
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
