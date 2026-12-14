"""
Suicide to a dynamic created contract, oog on create.

Ported from:
src/GeneralStateTestsFiller/stCallCreateCallCodeTest/createInitOOGforCREATEFiller.json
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
        "src/GeneralStateTestsFiller/stCallCreateCallCodeTest/createInitOOGforCREATEFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_create_init_oo_gfor_create(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Suicide to a dynamic created contract, oog on create."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("605a600053600160006001f0ff00")
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_gas = [0xCF1C, 0xF4240]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(nonce=0),
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                Address(0xD2571607E241ECF590ED94B12D87C94BABE36DB6): Account(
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
        value=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
