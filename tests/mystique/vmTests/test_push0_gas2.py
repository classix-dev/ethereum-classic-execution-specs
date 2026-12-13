"""
Test push0Gas2.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/push0Gas2Filler.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/push0Gas2Filler.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_push0_gas2(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test push0Gas2."""
    contract_0 = Address(0x0000000000000000000000000000000000000100)
    contract_1 = Address(0x0000000000000000000000000000000000000200)
    contract_2 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5500000,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(code=Bytes("5a5f5a9091039055"))
    pre[contract_1] = Account(code=Bytes("5a60005a9091039055"))
    pre[sender] = Account(balance=0x989680)
    pre[contract_2] = Account(
        code=Bytes(
            "6000600060006000600060003560601c620186a0f16000556001600155"
        ),
    )

    tx_data = [
        Bytes("0000000000000000000000000000000000000100"),
        Bytes("0000000000000000000000000000000000000200"),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={}, balance=0),
                contract_2: Account(storage={0: 0, 1: 1}),
            },
        },
        {
            "indexes": {"data": 0},
            "network": [">=Spiral"],
            "result": {
                contract_0: Account(storage={0: 4}, balance=0),
                contract_2: Account(storage={0: 1, 1: 1}),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Mystique<Spiral", ">=Spiral"],
            "result": {
                contract_1: Account(storage={0: 5}, balance=0),
                contract_2: Account(storage={0: 1, 1: 1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_2,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x493E0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
