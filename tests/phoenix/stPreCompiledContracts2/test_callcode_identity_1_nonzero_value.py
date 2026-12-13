"""
Test CALLCODEIdentity_1_nonzeroValue.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEIdentity_1_nonzeroValueFiller.json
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
        "src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEIdentity_1_nonzeroValueFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_callcode_identity_1_nonzero_value(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test CALLCODEIdentity_1_nonzeroValue."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xBEBC200,
        code=Bytes("60206000600060006013600462030d40f260025560005160005500"),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x592A8,
        value=0x186A0,
    )
    post = {
        contract_0: Account(storage={0: 0, 2: 1}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
