"""
Test SuicidesAndInternlCallSuicidesSuccess.

Ported from:
src/GeneralStateTestsFiller/stTransactionTest/SuicidesAndInternlCallSuicidesSuccessFiller.json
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
        "src/GeneralStateTestsFiller/stTransactionTest/SuicidesAndInternlCallSuicidesSuccessFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_suicides_and_internl_call_suicides_success(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test SuicidesAndInternlCallSuicidesSuccess."""
    contract_0 = Address(0x0000000000000000000000000000000000000001)
    contract_1 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[Address(0x0000000000000000000000000000000000000000)] = Account(
        code=Bytes("6001ff00")
    )
    pre[sender] = Account(balance=0xABA9500)
    pre[contract_1] = Account(
        balance=0x3E8, code=Bytes("600060006000600060016000600035f1506000ff00")
    )

    tx_data = [
        Bytes(
            "00000000000000000000000000000000000000000000000000000000000055f0"
        ),
        Bytes(
            "000000000000000000000000000000000000000000000000000000000000aaf0"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}, balance=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x249F0,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
