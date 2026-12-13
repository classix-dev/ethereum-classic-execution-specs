"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/calldatasizeFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/calldatasizeFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(20), ids="d{}".format)
def test_calldatasize(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000000100)
    contract_1 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("3660005500")
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_1] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "602435600020600052600060006004356000600061010062fffffff100"
        ),
    )

    tx_data = [
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000110000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000210000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000310000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000001010000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000110000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000210000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000310000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000001010000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000110000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000210000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000310000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000001010000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000110000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000210000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000310000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000001010000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 5, 10, 15]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 2}),
            },
        },
        {
            "indexes": {"data": [1, 6, 11, 16]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x11}),
            },
        },
        {
            "indexes": {"data": [2, 7, 12, 17]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x21}),
            },
        },
        {
            "indexes": {"data": [3, 8, 13, 18]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x31}),
            },
        },
        {
            "indexes": {"data": [4, 9, 14, 19]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x101}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
