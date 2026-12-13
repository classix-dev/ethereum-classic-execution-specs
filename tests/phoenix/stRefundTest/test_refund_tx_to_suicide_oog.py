"""
Test refund_TxToSuicideOOG.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refund_TxToSuicideOOGFiller.json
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
    [
        "src/GeneralStateTestsFiller/stRefundTest/refund_TxToSuicideOOGFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_refund_tx_to_suicide_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test refund_TxToSuicideOOG."""
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
    contract_0 = Address(0xAAAE7BAEA6A6C7C4C2DFEB977EFAC326AF552AAA)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0x5F5E100)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("73095e7baea6a6c7c4c2dfeb977efac326af552d87ff00"),
        storage={1: 1},
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [
                ">=Phoenix<Magneto",
                ">=Magneto<Mystique",
                ">=Mystique",
            ],
            "result": {
                coinbase: Account(balance=0x33464),
                sender: Account(balance=0x5F2AC9C, nonce=1),
                contract_0: Account(storage={1: 1}, balance=0xDE0B6B3A7640000),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x520A,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
