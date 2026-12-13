"""
Test TransactionCollisionToEmpty.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/TransactionCollisionToEmptyFiller.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stCreateTest/TransactionCollisionToEmptyFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
@pytest.mark.parametrize("v", range(2), ids="v{}".format)
def test_transaction_collision_to_empty(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int, v: int
) -> None:
    """Test TransactionCollisionToEmpty."""
    contract_0 = Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F)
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

    tx_gas = [0x927C0, 0xD2F0]
    tx_value = [0, 1]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={1: 1}, nonce=1),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}, nonce=0),
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, g, v, fork)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=Bytes("6001600155"),
        gas_limit=tx_gas[g],
        value=tx_value[v],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
