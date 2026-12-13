"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refundMaxFiller.yml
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
    ["src/GeneralStateTestsFiller/stRefundTest/refundMaxFiller.yml"]
)
@pytest.mark.valid_from("Magneto")
@pytest.mark.valid_until("Magneto")
@pytest.mark.pre_alloc_mutable
def test_refund_max(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x1000000,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xE8D848B7E8, nonce=1)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        nonce=1,
        code=Bytes(
            "6000806000558060015580600255806003558060045580600555806006558060075550"  # noqa: E501
        ),
        storage={
            0: 0x60A7,
            1: 0x60A7,
            2: 0x60A7,
            3: 0x60A7,
            4: 0x60A7,
            5: 0x60A7,
            6: 0x60A7,
            7: 0x60A7,
        },
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Mystique"],
            "result": {
                sender: Account(balance=0xE8D55F6338),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto<Mystique"],
            "result": {
                sender: Account(balance=0xE8D676E200),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        access_list=[],
        gas_price=0x3E8,
        data=Bytes("00"),
        gas_limit=0x27B028,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
