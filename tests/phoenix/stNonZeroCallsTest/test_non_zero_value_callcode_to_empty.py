"""
Test NonZeroValue_CALLCODE_ToEmpty.

Ported from:
src/GeneralStateTestsFiller/stNonZeroCallsTest/NonZeroValue_CALLCODE_ToEmptyFiller.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stNonZeroCallsTest/NonZeroValue_CALLCODE_ToEmptyFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_non_zero_value_callcode_to_empty(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test NonZeroValue_CALLCODE_ToEmpty."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_0] = Account(
        balance=0x64,
        code=Bytes(
            "5a6000526000600060006000600173c94f5374fce5edbc8e2a8697c15331677e6ebf0b61ea60f26001555a6000510360645500"  # noqa: E501
        ),
    )
    pre[contract_1] = EmptyAccount()

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={1: 1, 0x64: 0x6B2B}),
                contract_1: Account(storage={}, code=b"", balance=0, nonce=0),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={1: 1, 0x64: 0x7ACB}),
                contract_1: Account(storage={}, code=b"", balance=0, nonce=0),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x927C0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
