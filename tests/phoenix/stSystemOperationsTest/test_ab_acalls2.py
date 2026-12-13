"""
Test ABAcalls2.

Ported from:
src/GeneralStateTestsFiller/stSystemOperationsTest/ABAcalls2Filler.json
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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stSystemOperationsTest/ABAcalls2Filler.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ab_acalls2(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test ABAcalls2."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0x945304EB96065B2A98B57A48A06AE28D285A71B5)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x2540BE400,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6001600054016000556000600060006000600173945304eb96065b2a98b57a48a06ae28d285a71b5620186a05a03f100"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        code=Bytes(
            "6001600054016000556000600060006000600073095e7baea6a6c7c4c2dfeb977efac326af552d87620186a05a03f100"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 0xC4}),
                contract_1: Account(storage={0: 0xC4}),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0xC9}),
                contract_1: Account(storage={0: 0xC9}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x3B9ACA00,
        value=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
