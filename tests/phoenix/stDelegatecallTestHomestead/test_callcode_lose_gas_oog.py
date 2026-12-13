"""
Test CallcodeLoseGasOOG.

Ported from:
src/GeneralStateTestsFiller/stDelegatecallTestHomestead/CallcodeLoseGasOOGFiller.json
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
        "src/GeneralStateTestsFiller/stDelegatecallTestHomestead/CallcodeLoseGasOOGFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(3), ids="g{}".format)
def test_callcode_lose_gas_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Test CallcodeLoseGasOOG."""
    contract_0 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x7FFFFFFFFFFFFFFF,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[Address(0xAAAF5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        balance=0x1B58
    )
    pre[contract_0] = Account(
        balance=0x400,
        code=Bytes(
            "600160005401600055600060006000600073bbbf5374fce5edbc8e2a8697c15331677e6ebf0b620186a060005402600101f46001556103e86000540260010160025500"  # noqa: E501
        ),
    )

    tx_gas = [0x28976, 0x26266, 0x927C0]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 1, 2: 0x3E9}),
            },
        },
        {
            "indexes": {"gas": 2},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 1, 2: 0x3E9}),
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0, 2: 0}),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=tx_gas[g],
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
