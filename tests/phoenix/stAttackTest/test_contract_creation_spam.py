"""
Test ContractCreationSpam.

Ported from:
src/GeneralStateTestsFiller/stAttackTest/ContractCreationSpamFiller.json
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
        "src/GeneralStateTestsFiller/stAttackTest/ContractCreationSpamFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_contract_creation_spam(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test ContractCreationSpam."""
    contract_0 = Address(0x0000000000000000000000000000000000000001)
    contract_1 = Address(0x0000000000000000000000000000000000000002)
    contract_2 = Address(0x0000000000000000000000000000000000000003)
    contract_3 = Address(0x0000000000000000000000000000000000000004)
    contract_4 = Address(0x0000000000000000000000000000000000000005)
    contract_5 = Address(0x0000000000000000000000000000000000000006)
    contract_6 = Address(0x0000000000000000000000000000000000000015)
    contract_7 = Address(0x000000000000000000000000000000000000006E)
    contract_8 = Address(0x0000000000000000000000000000000000002170)
    contract_9 = Address(0x6A0A0FC761C612C340A0E98D33B37A75E5268472)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x174876E800,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_9] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "7f6004600c60003960046000f3600035ff00000000000000000000000000000000600052602060006000f0600054805b6001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1506001018060005260008060208180876006f1505a616000106200002f57600055"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xC9F2C9CD04674EDEA40000000)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account.NONEXISTENT,
                contract_2: Account.NONEXISTENT,
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                contract_6: Account.NONEXISTENT,
                contract_7: Account.NONEXISTENT,
                contract_8: Account.NONEXISTENT,
                contract_9: Account(storage={0: 0}, nonce=0),
                sender: Account(storage={}, nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account.NONEXISTENT,
                contract_2: Account.NONEXISTENT,
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                contract_6: Account.NONEXISTENT,
                contract_7: Account.NONEXISTENT,
                contract_8: Account.NONEXISTENT,
                contract_9: Account(storage={0: 0x10C20}, nonce=1),
                sender: Account(storage={}, nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_9,
        gas_price=0xA,
        gas_limit=0x989680,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
