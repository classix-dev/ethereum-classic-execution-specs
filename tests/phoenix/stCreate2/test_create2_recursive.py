"""
Create2 inside Create2 inside Create2.

Ported from:
src/GeneralStateTestsFiller/stCreate2/Create2RecursiveFiller.json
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
    ["src/GeneralStateTestsFiller/stCreate2/Create2RecursiveFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_create2_recursive(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Create2 inside Create2 inside Create2."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x7FFFFFFFFFFFFFFF,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(
        balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF
    )
    pre[contract_0] = Account(
        code=Bytes(
            "7d606460006000396103e85a10601b576000606460006000f5601d565b5a5b6000526000601e60026000f500"  # noqa: E501
        ),
    )

    tx_gas = [0x7EFFFFFFFFFFFFFF, 0x1240E9387C00]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                Address(0x4B17A07E119E86A0FF1FD21CDC9B4ABA196ED3F8): Account(
                    nonce=1
                ),
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix<Spiral"],
            "result": {
                Address(0x471A0E624A2AC11C82CF1FF843127F1C6AA98351): Account(
                    nonce=1
                ),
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
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
