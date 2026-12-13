"""
Test doubleSelfdestructTouch.

Ported from:
src/GeneralStateTestsFiller/stSystemOperationsTest/doubleSelfdestructTouchFiller.yml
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stSystemOperationsTest/doubleSelfdestructTouchFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("v", range(3), ids="v{}".format)
def test_double_selfdestruct_touch(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, v: int
) -> None:
    """Test doubleSelfdestructTouch."""
    contract_0 = Address(0x000000000000000000000000000000000000C0DE)
    contract_1 = Address(0x0000000000000000000000000000000000E49701)
    contract_2 = Address(0x0000000000000000000000000000000000E49702)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=1,
        gas_limit=0x1C9C380,
        number=2,
        timestamp=0x3E7,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "348060011c60006000600060008461dead62011170f181830360006000600060008461dead62011170f15050505050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000DEAD)] = Account(
        code=Bytes("600054600181016000558062e4970101ff50")
    )
    pre[contract_1] = EmptyAccount()
    pre[contract_2] = EmptyAccount()
    pre[sender] = Account(balance=0x5F5E102)

    tx_value = [0, 1, 2]
    expect_entries_: list[dict] = [
        {
            "indexes": {"value": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={}, balance=0, nonce=0),
                contract_1: Account.NONEXISTENT,
                contract_2: Account.NONEXISTENT,
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"value": 1},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={}, balance=0, nonce=0),
                contract_1: Account.NONEXISTENT,
                contract_2: Account(balance=1, nonce=0),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"value": 2},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={}, balance=0, nonce=0),
                contract_1: Account(balance=1, nonce=0),
                contract_2: Account(balance=1, nonce=0),
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, v, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x989680,
        value=tx_value[v],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
