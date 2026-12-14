"""
Test refund_multimpleSuicide.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refund_multimpleSuicideFiller.json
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
        "src/GeneralStateTestsFiller/stRefundTest/refund_multimpleSuicideFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_refund_multimple_suicide(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test refund_multimpleSuicide."""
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
            "606060405260e060020a600035046309e587a58114610031578063c04062261461004d578063dd4f1f2a1461005a575b005b61002f3373ffffffffffffffffffffffffffffffffffffffff16ff5b6100f5600061010961005e565b61002f5b60003090508073ffffffffffffffffffffffffffffffffffffffff166309e587a56040518160e060020a0281526004018090506000604051808303816000876161da5a03f1156100025750604080517f09e587a500000000000000000000000000000000000000000000000000000000815290516004828101926000929190829003018183876161da5a03f1156100025750505050565b604080519115158252519081900360200190f35b5060019056"  # noqa: E501
        ),
    )
    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0x623A7C0)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x28938),
                sender: Account(balance=0x6211E88, nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto<Mystique"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x271C8),
                sender: Account(balance=0x62135F8, nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                coinbase: Account(balance=0x4E386),
                sender: Account(balance=0x61EC43A, nonce=1),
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
