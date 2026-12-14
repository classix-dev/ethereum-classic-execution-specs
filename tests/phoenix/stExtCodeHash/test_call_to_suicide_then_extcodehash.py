"""
Https://github.com/ethereum/tests/issues/652.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/callToSuicideThenExtcodehashFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/callToSuicideThenExtcodehashFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
def test_call_to_suicide_then_extcodehash(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Https://github.com/ethereum/tests/issues/652."""
    contract_0 = Address(0x0000000000000000000000000000000000000025)
    contract_1 = Address(0x1000000000000000000000000000000000000000)
    contract_2 = Address(0xDEAD000000000000000000000000000000000001)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xB2D05E00,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_1] = Account(
        code=Bytes("604060006040600060006000355af200"), storage={1: 0x1122}
    )
    pre[Address(0x1000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "6000600060006000600073dead00000000000000000000000000000000000162028488f160005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x2000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "6000600060006000600073dead00000000000000000000000000000000000162028488f260005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x3000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "600060006000600073dead00000000000000000000000000000000000162028488f460005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x4000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "600060006000600073dead00000000000000000000000000000000000162028488fa60005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_2] = Account(balance=0x14B230CE3, code=Bytes("6025ff00"))

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000003000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000004000000000000000000000000000000000000001"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=0x14B230CE3),
                contract_1: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x2F715723D7CDE71586406B2995D4FC62ACC9CE1ADB8DF087CC8D4502D047D3CA,  # noqa: E501
                    },
                    balance=1,
                ),
                contract_2: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [1, 2]},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account.NONEXISTENT,
                contract_2: Account(balance=0x14B230CE3),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account(
                    storage={
                        0: 0,  # noqa: E501
                        1: 0x2F715723D7CDE71586406B2995D4FC62ACC9CE1ADB8DF087CC8D4502D047D3CA,  # noqa: E501
                    },
                    balance=1,
                ),
                contract_2: Account(balance=0x14B230CE3),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x493E0,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
