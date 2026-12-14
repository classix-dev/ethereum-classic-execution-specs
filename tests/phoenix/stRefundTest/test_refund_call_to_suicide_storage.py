"""
Test refund_CallToSuicideStorage.

Ported from:
src/GeneralStateTestsFiller/stRefundTest/refund_CallToSuicideStorageFiller.json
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
    Storage,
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
        "src/GeneralStateTestsFiller/stRefundTest/refund_CallToSuicideStorageFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_refund_call_to_suicide_storage(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test refund_CallToSuicideStorage."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0xAAAE7BAEA6A6C7C4C2DFEB977EFAC326AF552AAA)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000600060006000600073aaae7baea6a6c7c4c2dfeb977efac326af552aaa600035f160005500"  # noqa: E501
        ),
        storage={1: 1},
    )
    pre[sender] = Account(balance=0x2540BE400)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("73095e7baea6a6c7c4c2dfeb977efac326af552d87ff00"),
        storage={1: 1},
    )

    tx_data = [
        Bytes(
            "00000000000000000000000000000000000000000000000000000000000001f4"
        ),
        Bytes(
            "0000000000000000000000000000000000000000000000000000000000010000"
        ),
    ]
    storage_0 = Storage.model_validate({0: 0})
    storage_0.set_expect_any(1)
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(
                    storage={0: 0, 1: 1}, balance=0xDE0B6B3A764000A
                ),
                sender: Account(nonce=1),
                contract_1: Account(storage=storage_0),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(
                    storage={0: 1, 1: 1}, balance=0x1BC16D674EC8000A
                ),
                sender: Account(nonce=1),
                contract_1: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x989680,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
