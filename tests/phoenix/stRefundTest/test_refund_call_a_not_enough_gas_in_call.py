"""
Test refund_CallA_notEnoughGasInCall.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refund_CallA_notEnoughGasInCallFiller.json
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
        "src/GeneralStateTestsFiller/stRefundTest/refund_CallA_notEnoughGasInCallFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_refund_call_a_not_enough_gas_in_call(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test refund_CallA_notEnoughGasInCall."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
    contract_1 = Address(0xAAAE7BAEA6A6C7C4C2DFEB977EFAC326AF552AAA)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000600060006000600073aaae7baea6a6c7c4c2dfeb977efac326af552aaa61138df160005500"  # noqa: E501
        ),
        storage={1: 1},
    )
    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0xF4240)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("600060015500"), storage={1: 1}
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={1: 1}, balance=0xDE0B6B3A764000A),
                coinbase: Account(balance=0x4335A),
                sender: Account(balance=0xB0EDC, nonce=1),
                contract_1: Account(storage={1: 1}),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto<Mystique", ">=Mystique"],
            "result": {
                contract_0: Account(storage={1: 1}, balance=0xDE0B6B3A764000A),
                coinbase: Account(balance=0x4B442),
                sender: Account(balance=0xA8DF4, nonce=1),
                contract_1: Account(storage={1: 1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x14C08,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
