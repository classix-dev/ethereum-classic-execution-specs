"""
Test CallRecursiveBombLog.

Ported from:
src/GeneralStateTestsFiller/stSystemOperationsTest/CallRecursiveBombLogFiller.json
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
        "src/GeneralStateTestsFiller/stSystemOperationsTest/CallRecursiveBombLogFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_call_recursive_bomb_log(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test CallRecursiveBombLog."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0x945304EB96065B2A98B57A48A06AE28D285A71B5)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x174876E800,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0x1312D00,
        code=Bytes(
            "6000600060006000601773945304eb96065b2a98b57a48a06ae28d285a71b56305f5e100f100"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "7fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff60005260206000a060016000540160005560006000600060006000306161a85a03f160015500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_1: Account(storage={0: 0x13A, 1: 1}),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_1: Account(storage={0: 0x141, 1: 1}),
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x2540BE400,
        value=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
