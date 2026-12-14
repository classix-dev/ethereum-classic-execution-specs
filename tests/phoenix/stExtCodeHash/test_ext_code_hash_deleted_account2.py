"""
Test extCodeHashDeletedAccount2.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount2Filler.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount2Filler.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_deleted_account2(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test extCodeHashDeletedAccount2."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0xAAAAAAAA00000000000000000000000000000000)
    contract_2 = Address(0xBBBBBBBB00000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "60016000526020600060206000600073bbbbbbbb00000000000000000000000000000000620249f0f1506020600060006000600073aaaaaaaa00000000000000000000000000000000620249f0f15060046020526020600060206020600073bbbbbbbb00000000000000000000000000000000620249f0f100"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("73deadbeef0000000000000000000000000000000031ff00"),
    )
    pre[contract_2] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060003773aaaaaaaa000000000000000000000000000000003f6000515573aaaaaaaa000000000000000000000000000000003b602052600160005101600052602051600051556001600051016000526020516000604073aaaaaaaa000000000000000000000000000000003c6040516000515500"  # noqa: E501
        ),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(storage={}, balance=0xDE0B6B3A7640001),
                contract_1: Account.NONEXISTENT,
                contract_2: Account(
                    storage={
                        1: 0x94E08C34847A4E52A3E523B70A5D9B2151155BD0BC10F7B7C550BDA63229C756,  # noqa: E501
                        2: 0x18,  # noqa: E501
                        3: 0x73DEADBEEF0000000000000000000000000000000031FF000000000000000000,  # noqa: E501
                        4: 0x94E08C34847A4E52A3E523B70A5D9B2151155BD0BC10F7B7C550BDA63229C756,  # noqa: E501
                        5: 0x18,  # noqa: E501
                        6: 0x73DEADBEEF0000000000000000000000000000000031FF000000000000000000,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640000,
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
