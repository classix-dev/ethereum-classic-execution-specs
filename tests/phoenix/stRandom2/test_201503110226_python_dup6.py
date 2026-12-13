"""
Test 201503110226PYTHON_DUP6.

Ported from:
src/GeneralStateTestsFiller/stRandom2/201503110226PYTHON_DUP6Filler.json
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
        "src/GeneralStateTestsFiller/stRandom2/201503110226PYTHON_DUP6Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_201503110226_python_dup6(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test 201503110226PYTHON_DUP6."""
    contract_0 = Address(0x0F572E5295C57F15886F9B263E2F6D2D6C7B5EC6)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x38D7EA4C68000,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("45414443434042405b85")
    )
    pre[sender] = Account(balance=0x1038BEEC8FEECA2598)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0x5AF3107A4000,
        gas_limit=0x186A0,
        value=0xDE0B6B3A7640000,
    )
    post = {
        contract_0: Account(
            storage={},
            code=Bytes("45414443434042405b85"),
            balance=0x1BC16D674EC80000,
            nonce=0,
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
