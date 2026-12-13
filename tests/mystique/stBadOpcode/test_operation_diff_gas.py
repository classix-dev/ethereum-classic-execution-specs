"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stBadOpcode/operationDiffGasFiller.yml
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
    ["src/GeneralStateTestsFiller/stBadOpcode/operationDiffGasFiller.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(11), ids="d{}".format)
def test_operation_diff_gas(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[Address(0x000000000000000000000000000000000000CA11)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("63deadbeef6000526101006000f3"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DE20)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("61beef60002050")
    )
    pre[Address(0x0000000000000000000000000000000000C0DE3B)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("61ca11803b60006000833c50"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DE51)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("61beef5150")
    )
    pre[Address(0x0000000000000000000000000000000000C0DE52)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("60ff61beef52")
    )
    pre[Address(0x0000000000000000000000000000000000C0DE53)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("60ff61beef53")
    )
    pre[Address(0x0000000000000000000000000000000000C0DEF0)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("61020060006000f0600055"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DEF1)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("61010060006101006000600061ca115af150"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DEF2)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("61010060006101006000600061ca115af250"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DEF4)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("6101006000610100600061ca115af450"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DEF5)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("615a1761020060006000f5600055"),
    )
    pre[Address(0x0000000000000000000000000000000000C0DEFA)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("6101006000610100600061ca115afa50"),
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE, nonce=1)
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes(
            "60243560443560043562c0de000160005b6000811415603157600060006000600060008689f1905082840193505b6010565b82840360005550505050"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f400000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000fa00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d3000000000000000000000000000000000000000000000000000000000000005100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d3000000000000000000000000000000000000000000000000000000000000005200000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d3000000000000000000000000000000000000000000000000000000000000005300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d3000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
        Bytes(
            "048071d3000000000000000000000000000000000000000000000000000000000000003b00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000064"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0xD3B8}),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0xD41C}),
            },
        },
        {
            "indexes": {"data": [2, 3, 4, 5]},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0xA8C}),
            },
        },
        {
            "indexes": {"data": [6, 7, 8]},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0x23F0}),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0xAF0}),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0x47E0}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
