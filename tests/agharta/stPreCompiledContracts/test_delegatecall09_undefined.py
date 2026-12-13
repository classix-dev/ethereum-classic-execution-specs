"""
Test delegatecall09Undefined.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts/delegatecall09UndefinedFiller.yml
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
        "src/GeneralStateTestsFiller/stPreCompiledContracts/delegatecall09UndefinedFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Agharta")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_delegatecall09_undefined(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test delegatecall09Undefined."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=sender,
        difficulty=1,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes("600060006000600060096001f4600055"), storage={0: 0xFE}
    )
    pre[sender] = Account(balance=0x5AF3107A4000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x15F90,
    )
    post = {
        Address(
            0x0000000000000000000000000000000000000009
        ): Account.NONEXISTENT,
        contract_0: Account(storage={0: 1}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
