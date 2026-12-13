"""
Test CallGoesOOGOnSecondLevel2.

Ported from:
src/GeneralStateTestsFiller/stEIP150Specific/CallGoesOOGOnSecondLevel2Filler.json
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
        "src/GeneralStateTestsFiller/stEIP150Specific/CallGoesOOGOnSecondLevel2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_call_goes_oog_on_second_level2(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test CallGoesOOGOnSecondLevel2."""
    contract_0 = Address(0x1000000000000000000000000000000000000113)
    contract_1 = Address(0x1000000000000000000000000000000000000114)
    contract_2 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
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

    pre[contract_0] = Account(
        code=Bytes(
            "5a60085560006000600060006000731000000000000000000000000000000000000114620927c0f160095500"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(code=Bytes("5a600855622fffff60002000"))
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_2] = Account(
        code=Bytes(
            "5a60085560006000600060006000731000000000000000000000000000000000000113620927c0f160095500"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_2,
        gas_price=0xA,
        gas_limit=0x27100,
    )
    post = {
        contract_0: Account(storage={}),
        contract_1: Account(storage={}),
        contract_2: Account(storage={}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
