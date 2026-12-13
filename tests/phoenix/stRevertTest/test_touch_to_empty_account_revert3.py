"""
Test TouchToEmptyAccountRevert3.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/TouchToEmptyAccountRevert3Filler.json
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

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stRevertTest/TouchToEmptyAccountRevert3Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_touch_to_empty_account_revert3(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test TouchToEmptyAccountRevert3."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    contract_1 = Address(0xBA4F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )
    code_0 = Bytes("731000000000000000000000000000000000000000ff00")

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = EmptyAccount()
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        code=Bytes(
            "6000600060006000600073e94f5374fce5edbc8e2a8697c15331677e6ebf0b620186a0f1600255622fffff60002000"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        code=Bytes(
            "6000600060006000600073d94f5374fce5edbc8e2a8697c15331677e6ebf0b6201fbd0f16000556000600060006000600073b94f5374fce5edbc8e2a8697c15331677e6ebf0b6201fbd0f160015500"  # noqa: E501
        ),
    )
    pre[Address(0xD94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        code=code_0
    )
    pre[Address(0xE94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        code=code_0
    )

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x30D40,
    )
    post = {
        contract_0: Account.NONEXISTENT,
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
