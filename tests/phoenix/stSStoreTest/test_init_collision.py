"""
Test InitCollision.

Ported from:
src/GeneralStateTestsFiller/stSStoreTest/InitCollisionFiller.json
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
    ["src/GeneralStateTestsFiller/stSStoreTest/InitCollisionFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
def test_init_collision(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test InitCollision."""
    contract_0 = Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F)
    contract_1 = Address(0x7B9F5332C245E5C60923427EEB34E5ADFBA6470E)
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

    pre[contract_0] = Account(storage={1: 1})
    pre[contract_1] = Account(storage={1: 1})
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[Address(0xDEA0000000000000000000000000000000000000)] = Account(
        code=Bytes(
            "6001600155600060015560016002556000600255600160035560006003556001600455600060045560016005556000600555600160065560006006556001600755600060075560016008556000600855600160095560006009556001600a556000600a556001600b556000600b556001600c556000600c556001600d556000600d556001600e556000600e556001600f556000600f5560016010556000601055600160015500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes("6000600155600160015500"),
        Bytes("6000600b80601360003960006000f5500000fe6000600155600160015500"),
        Bytes(
            "6000600b80601860003960006000f55060006000fd0000fe6000600155600160015500"  # noqa: E501
        ),
        Bytes(
            "6000600b80603860003960006000f5506000600060006000600073dea000000000000000000000000000000000000062030d40f1500000fe6000600155600160015500"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={1: 1}, nonce=1),
                contract_1: Account(storage={1: 1}, nonce=0),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={1: 0}, nonce=2),
                contract_1: Account(storage={1: 1}, nonce=1),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={1: 1}, nonce=0),
                contract_1: Account(storage={1: 1}, nonce=0),
            },
        },
        {
            "indexes": {"data": 3, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={1: 0}, nonce=2),
                contract_1: Account(storage={1: 1}, nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x30D40,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
