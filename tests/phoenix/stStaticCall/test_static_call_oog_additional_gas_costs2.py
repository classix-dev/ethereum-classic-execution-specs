"""
Test static_call_OOG_additionalGasCosts2.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_call_OOG_additionalGasCosts2Filler.json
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
        "src/GeneralStateTestsFiller/stStaticCall/static_call_OOG_additionalGasCosts2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_static_call_oog_additional_gas_costs2(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test static_call_OOG_additionalGasCosts2."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    contract_1 = Address(0x1000000000000000000000000000000000000001)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xB2D05E00,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6040600060406000731000000000000000000000000000000000000001611770fa6000555a60015500"  # noqa: E501
        ),
    )
    pre[contract_1] = EmptyAccount()
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x7530,
    )
    post = {
        contract_0: Account(storage={}),
        contract_1: Account(balance=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
