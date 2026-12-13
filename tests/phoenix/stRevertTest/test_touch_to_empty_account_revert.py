"""
Test TouchToEmptyAccountRevert.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/TouchToEmptyAccountRevertFiller.json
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
        "src/GeneralStateTestsFiller/stRevertTest/TouchToEmptyAccountRevertFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_touch_to_empty_account_revert(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test TouchToEmptyAccountRevert."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    contract_1 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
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

    pre[contract_0] = EmptyAccount()
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_1] = Account(
        code=Bytes(
            "6000600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b617530f1600055600160025500"  # noqa: E501
        ),
    )
    pre[Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        code=Bytes(
            "60006000600060006000731000000000000000000000000000000000000000617530f160015500"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x11170,
    )
    post = {
        contract_0: Account(storage={}, code=b"", balance=0, nonce=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
