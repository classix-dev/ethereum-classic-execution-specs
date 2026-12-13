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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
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
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test delegatecall09Undefined."""
    contract_0 = Address(0x0000000000000000000000000000000000000009)
    contract_1 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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

    pre[contract_1] = Account(
        code=Bytes("600060006000600060096001f4600055"), storage={0: 0xFE}
    )
    pre[sender] = Account(balance=0x5AF3107A4000)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Agharta<Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account(storage={0: 1}),
            },
        },
        {
            "indexes": {},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account(storage={}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x15F90,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
