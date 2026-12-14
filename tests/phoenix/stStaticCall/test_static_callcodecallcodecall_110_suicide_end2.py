"""
Test static_callcodecallcodecall_110_SuicideEnd2.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_callcodecallcodecall_110_SuicideEnd2Filler.json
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
        "src/GeneralStateTestsFiller/stStaticCall/static_callcodecallcodecall_110_SuicideEnd2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("v", range(2), ids="v{}".format)
def test_static_callcodecallcodecall_110_suicide_end2(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, v: int
) -> None:
    """Test static_callcodecallcodecall_110_SuicideEnd2."""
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
            "604060006040600034731000000000000000000000000000000000000001620249f0f26000555a60015500"  # noqa: E501
        ),
    )
    pre[Address(0x1000000000000000000000000000000000000001)] = Account(
        balance=0x2540BE400,
        code=Bytes(
            "604060006040600034731000000000000000000000000000000000000002620186a0f200"  # noqa: E501
        ),
    )
    pre[Address(0x1000000000000000000000000000000000000002)] = Account(
        balance=0x2540BE400,
        code=Bytes(
            "604060006040600073100000000000000000000000000000000000000361c350fa50731000000000000000000000000000000000000001ff00"  # noqa: E501
        ),
    )
    pre[Address(0x1000000000000000000000000000000000000003)] = Account(
        balance=0x2540BE400, code=Bytes("600160035200")
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_value = [0, 1]
    expect_entries_: list[dict] = [
        {
            "indexes": {"value": [0, 1]},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, v, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x2DC6C0,
        value=tx_value[v],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
