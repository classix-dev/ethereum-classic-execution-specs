"""
Test static_callcodecall_10_SuicideEnd.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_callcodecall_10_SuicideEndFiller.json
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
        "src/GeneralStateTestsFiller/stStaticCall/static_callcodecall_10_SuicideEndFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_static_callcodecall_10_suicide_end(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test static_callcodecall_10_SuicideEnd."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x1C9C380,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000356000526040600060406000731000000000000000000000000000000000000001620249f0f46000555a60015500"  # noqa: E501
        ),
    )
    pre[Address(0x1000000000000000000000000000000000000001)] = Account(
        balance=0x2540BE400,
        code=Bytes(
            "604060006040600060003561c350fa50731000000000000000000000000000000000000000ff00"  # noqa: E501
        ),
    )
    pre[Address(0x1000000000000000000000000000000000000002)] = Account(
        balance=0x2540BE400, code=Bytes("600160025200")
    )
    pre[Address(0x2000000000000000000000000000000000000002)] = Account(
        balance=0x2540BE400, code=Bytes("600160025500")
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000002"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000002"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 1]},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x2DC6C0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
