"""
Test static_CallGoesOOGOnSecondLevel2.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_CallGoesOOGOnSecondLevel2Filler.json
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
        "src/GeneralStateTestsFiller/stStaticCall/static_CallGoesOOGOnSecondLevel2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_static_call_goes_oog_on_second_level2(
    state_test: StateTestFiller, pre: Alloc, d: int
) -> None:
    """Test static_CallGoesOOGOnSecondLevel2."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[Address(0x1000000000000000000000000000000000000113)] = Account(
        code=Bytes("5a6008526000600060006000600035620927c0fa60095200")
    )
    pre[Address(0x1000000000000000000000000000000000000114)] = Account(
        code=Bytes("600160015500")
    )
    pre[Address(0x2000000000000000000000000000000000000114)] = Account(
        code=Bytes(
            "5b61c3506080511015601c5760013b506001608051016080526000565b00"
        ),
    )
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_0] = Account(
        code=Bytes(
            "6000356000526000600060206000731000000000000000000000000000000000000113620927c0fa600055600160015500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000114"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000114"
        ),
    ]

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x27100,
    )
    post = {
        contract_0: Account(storage={0: 0, 1: 0}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
