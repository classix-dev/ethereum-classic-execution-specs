"""
Test refund_singleSuicide.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refund_singleSuicideFiller.json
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
        "src/GeneralStateTestsFiller/stRefundTest/refund_singleSuicideFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_refund_single_suicide(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test refund_singleSuicide."""
    contract_0 = Address(0x1000000000000000000000000000000000000001)
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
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
            "606060405260e060020a600035046309e587a58114602e5780632e4699ed146049578063c040622614609b575b005b602c3373ffffffffffffffffffffffffffffffffffffffff16ff5b602c5b60003090508073ffffffffffffffffffffffffffffffffffffffff166309e587a56040518160e060020a0281526004018090506000604051808303816000876161da5a03f11560025750505050565b60a5600060b9604c565b604080519115158252519081900360200190f35b5060019056"  # noqa: E501
        ),
    )
    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0x1C9C380)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x215DE),
                sender: Account(balance=0x1C7ADA2, nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto<Mystique"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x20A26),
                sender: Account(balance=0x1C7B95A, nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x4144C),
                sender: Account(balance=0x1C5AF34, nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=Bytes("c0406226"),
        gas_limit=0x493E0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
