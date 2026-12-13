"""
Test push0Gas.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/push0GasFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/push0GasFiller.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
def test_push0_gas(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test push0Gas."""
    contract_0 = Address(0x0000000000000000000000000000000000000100)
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

    pre[contract_0] = Account(code=Bytes("5a6000555f5a6000540360015500"))
    pre[sender] = Account(balance=0x989680)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {},
            "network": [">=Spiral"],
            "result": {
                contract_0: Account(storage={0: 0x13496, 1: 0x565B}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
