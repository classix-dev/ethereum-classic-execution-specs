"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/createLargeResultFiller.yml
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
    ["src/GeneralStateTestsFiller/stCreateTest/createLargeResultFiller.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(16), ids="d{}".format)
def test_create_large_result(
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

    pre[Address(0x000000000000000000000000000000000000C0DE)] = Account(
        nonce=1, code=Bytes("600019600052602061010061010039610100516000f3")
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE, nonce=1)
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes(
            "60043560243560443561c0de3b806000600061c0de3c826001820353816101005260008460f0811460355760f581146043576051565b61012060006000f091506051565b615a1761012060006000f591505b50806000555a600155803f6002555050505050"  # noqa: E501
        ),
        storage={0: 0x60A7, 1: 0x60A7, 2: 0x60A7},
    )

    tx_data = [
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000006000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000006000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000006000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000006000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000006001"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000f30000000000000000000000000000000000000000000000000000000000006001"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000006001"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000fd0000000000000000000000000000000000000000000000000000000000006001"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000f3000000000000000000000000000000000000000000000000000000000000c000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000f3000000000000000000000000000000000000000000000000000000000000c000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f000000000000000000000000000000000000000000000000000000000000000fd000000000000000000000000000000000000000000000000000000000000c000"  # noqa: E501
        ),
        Bytes(
            "048071d300000000000000000000000000000000000000000000000000000000000000f500000000000000000000000000000000000000000000000000000000000000fd000000000000000000000000000000000000000000000000000000000000c000"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x553E6C30AF61E7A3576F31311EA8A620F80D047E,  # noqa: E501
                        1: 0x4C2FC29,  # noqa: E501
                        2: 0xD956C0ABD597440481902014A37B733358EE7685461EB1B5916EEFD83381E6D9,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x6A02E9BCDA5724B9619CC8FD0B9503853BC634D,  # noqa: E501
                        1: 0x4C2FBE5,  # noqa: E501
                        2: 0xD956C0ABD597440481902014A37B733358EE7685461EB1B5916EEFD83381E6D9,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3C429, 2: 0}),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3C3E5, 2: 0}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x553E6C30AF61E7A3576F31311EA8A620F80D047E,  # noqa: E501
                        1: 0x478B6C4,  # noqa: E501
                        2: 0xDCBCC213F0C91B71D38DEDD06C95CCB99467B9B05F275BED536DE1044F5F18FA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x6E459C2118D970998F0D539368A3B426E232EA20,  # noqa: E501
                        1: 0x478B680,  # noqa: E501
                        2: 0xDCBCC213F0C91B71D38DEDD06C95CCB99467B9B05F275BED536DE1044F5F18FA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3B6C4, 2: 0}),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3B680, 2: 0}),
            },
        },
        {
            "indexes": {"data": 8},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x12FBBC, 2: 0}),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x12FBC6, 2: 0}),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3B6B2, 2: 0}),
            },
        },
        {
            "indexes": {"data": 11},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3B66E, 2: 0}),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x12FBBD, 2: 0}),
            },
        },
        {
            "indexes": {"data": 13},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x12FBC6, 2: 0}),
            },
        },
        {
            "indexes": {"data": 14},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3A044, 2: 0}),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Mystique<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0x4C3A000, 2: 0}),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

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
