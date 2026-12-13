"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/suicideFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/suicideFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Magneto")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
def test_suicide(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[Address(0x0000000000000000000000000000000000000100)] = Account(
        balance=0xFF000000000000, code=Bytes("33ff00")
    )
    pre[Address(0x0000000000000000000000000000000000000101)] = Account(
        balance=0x100000000000, code=Bytes("61deadff00")
    )
    pre[Address(0x0000000000000000000000000000000000000102)] = Account(
        balance=0x100000000000, code=Bytes("30ff00")
    )
    pre[sender] = Account(balance=0x5AF3107A4000)
    pre[contract_0] = Account(
        balance=0x100000000000, code=Bytes("600060006000600060006004355af100")
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000101"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000102"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Mystique"],
            "result": {
                sender: Account(balance=0x5AF31075D9DE),
                contract_0: Account(balance=0xFF100000000000),
            },
        },
        {
            "indexes": {"data": 0},
            "network": [">=Magneto<Mystique"],
            "result": {
                sender: Account(balance=0x5AF310780CEA),
                contract_0: Account(balance=0xFF100000000000),
            },
        },
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Magneto"],
            "result": {
                sender: Account(balance=0x5AF310783206),
                contract_0: Account(balance=0xFF100000000000),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                Address(0x000000000000000000000000000000000000DEAD): Account(
                    balance=0x100000000000
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(balance=0x100000000000),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
