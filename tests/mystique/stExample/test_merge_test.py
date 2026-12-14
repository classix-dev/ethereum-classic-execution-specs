"""
Example of PoS merge state test.

Ported from:
src/GeneralStateTestsFiller/stExample/mergeTestFiller.yml
"""

import pytest
from execution_testing import (
    EOA,
    AccessList,
    Account,
    Address,
    Alloc,
    Bytes,
    Environment,
    StateTestFiller,
    Transaction,
    TransactionException,
)
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stExample/mergeTestFiller.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.exception_test
def test_merge_test(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Example of PoS merge state test."""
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

    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        nonce=1,
        code=Bytes("3a600055486001554460025500"),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account(nonce=1),
            },
            "expect_exception": {
                ">=Mystique": TransactionException.TYPE_2_TX_PRE_FORK
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        access_list=[AccessList(address=contract_0, storage_keys=[0, 1])],
        max_fee_per_gas=0x7D0,
        max_priority_fee_per_gas=0xA,
        data=Bytes("00"),
        gas_limit=0x3D0900,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
