"""
Test dynamicAccountOverwriteEmpty.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/dynamicAccountOverwriteEmptyFiller.yml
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
    Storage,
    Transaction,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stExtCodeHash/dynamicAccountOverwriteEmptyFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_dynamic_account_overwrite_empty(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test dynamicAccountOverwriteEmpty."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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
            "73c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783f60005573c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783b60015560206000600073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783c6000516002556000600060006000600073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa7861c350f26003556000603d8061010a60003960006000f5600a5573c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783f60045573c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783b60055560206000600073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa783c6000516006556000600060006000600073c5691dc90d9fd2a2e9a5fa5bd28bf77ffd60aa7861c350f26007550000fe73dddddddd000000000000000000000000000000003b6000526000516000602073dddddddd000000000000000000000000000000003c6000516020f300"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[Address(0xC5691DC90D9FD2A2E9A5FA5BD28BF77FFD60AA78)] = Account(
        storage={1: 1}
    )
    pre[Address(0xDDDDDDDD00000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("600b60505500")
    )

    storage_0 = Storage.model_validate(
        {
            0: 0,  # noqa: E501
            1: 0,  # noqa: E501
            2: 0,  # noqa: E501
            3: 1,  # noqa: E501
            4: 0xAFB4262A485015B7F05F32FEBB4F902C20EADC40B9C449C3106A4554C403B014,  # noqa: E501
            5: 6,  # noqa: E501
            6: 0x600B605055000000000000000000000000000000000000000000000000000000,  # noqa: E501
            7: 1,  # noqa: E501
            0xA: 0xC5691DC90D9FD2A2E9A5FA5BD28BF77FFD60AA78,  # noqa: E501
        }
    )
    storage_0.set_expect_any(0x50)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        contract_0: Account(storage=storage_0, balance=0xDE0B6B3A7640001),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
