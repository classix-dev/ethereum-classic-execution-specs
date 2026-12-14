"""
Test suicideCallerAddresTooBigLeft.

Ported from:
src/GeneralStateTestsFiller/stSystemOperationsTest/suicideCallerAddresTooBigLeftFiller.json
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
        "src/GeneralStateTestsFiller/stSystemOperationsTest/suicideCallerAddresTooBigLeftFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
def test_suicide_caller_addres_too_big_left(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test suicideCallerAddresTooBigLeft."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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
        balance=0xDE0B6B3A7640000,
        code=Bytes("3360005574aaa94f5374fce5edbc8e2a8697c15331677e6ebf0bff00"),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0xF4240,
        value=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
