"""
Test SuicidesStopAfterSuicide.

Ported from:
src/GeneralStateTestsFiller/stTransactionTest/SuicidesStopAfterSuicideFiller.json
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
        "src/GeneralStateTestsFiller/stTransactionTest/SuicidesStopAfterSuicideFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
def test_suicides_stop_after_suicide(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test SuicidesStopAfterSuicide."""
    contract_0 = Address(0x0000000000000000000000000000000000000000)
    contract_1 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x186A0,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(balance=0x456, code=Bytes("6001ff00"))
    pre[sender] = Account(balance=0x7459280)
    pre[contract_1] = Account(
        balance=0x2710, code=Bytes("6000ff600060006000600060006000617530f100")
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(storage={}),
                sender: Account(nonce=1),
                contract_1: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x146F4,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
