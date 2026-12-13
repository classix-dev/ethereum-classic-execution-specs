"""
Test ZeroValue_SUICIDE_ToEmpty_OOGRevert.

Ported from:
src/GeneralStateTestsFiller/stZeroCallsRevert/ZeroValue_SUICIDE_ToEmpty_OOGRevertFiller.json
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

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stZeroCallsRevert/ZeroValue_SUICIDE_ToEmpty_OOGRevertFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_zero_value_suicide_to_empty_oog_revert(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test ZeroValue_SUICIDE_ToEmpty_OOGRevert."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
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

    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_0] = Account(
        code=Bytes(
            "6000600060006000600073d94f5374fce5edbc8e2a8697c15331677e6ebf0b61c350f150600c600255600c600355600c60045500"  # noqa: E501
        ),
    )
    pre[contract_1] = EmptyAccount()
    pre[Address(0xD94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        code=Bytes("73c94f5374fce5edbc8e2a8697c15331677e6ebf0bff00")
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x124F8,
    )
    post = {
        sender: Account(nonce=1),
        contract_0: Account(storage={}),
        contract_1: Account(storage={}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
