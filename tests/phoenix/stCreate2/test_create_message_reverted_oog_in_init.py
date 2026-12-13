"""
Test CreateMessageRevertedOOGInInit.

Ported from:
src/GeneralStateTestsFiller/stCreate2/CreateMessageRevertedOOGInInitFiller.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stCreate2/CreateMessageRevertedOOGInInitFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_create_message_reverted_oog_in_init(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Test CreateMessageRevertedOOGInInit."""
    contract_0 = Address(0xF3059E18A327C662766F6BA11808C400635847EF)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xE8D4A51000,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0x2DC6C0)
    pre[Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = EmptyAccount()

    tx_gas = [0x1ADB0, 0x249F0]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                sender: Account(nonce=1),
                contract_0: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix"],
            "result": {
                sender: Account(nonce=1),
                contract_0: Account(
                    storage={0: 0xC, 1: 0xD}, balance=0, nonce=1
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=Bytes("69600c600055600d6001556000526000600a60166000f500"),
        gas_limit=tx_gas[g],
        value=0x64,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
