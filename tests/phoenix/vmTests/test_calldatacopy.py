"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/calldatacopyFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/calldatacopyFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(8), ids="d{}".format)
def test_calldatacopy(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000000100)
    contract_1 = Address(0x0000000000000000000000000000000000000101)
    contract_2 = Address(0x0000000000000000000000000000000000000102)
    contract_3 = Address(0x0000000000000000000000000000000000000103)
    contract_4 = Address(0x0000000000000000000000000000000000000104)
    contract_5 = Address(0x0000000000000000000000000000000000000105)
    contract_6 = Address(0x0000000000000000000000000000000000000110)
    contract_7 = Address(0x0000000000000000000000000000000000000111)
    contract_8 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("60026001600037600051600055596000f300"),
    )
    pre[contract_1] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("60016001600037600051600055596000f300"),
    )
    pre[contract_2] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("60006001600037600051600055596000f300"),
    )
    pre[contract_3] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("60006000600037600051600055596000f300"),
    )
    pre[contract_4] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "60ff7ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa600037600051600055596000f300"  # noqa: E501
        ),
    )
    pre[contract_5] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "60097ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa600037600051600055596000f300"  # noqa: E501
        ),
    )
    pre[contract_6] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("60016001556001600237")
    )
    pre[contract_7] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6005565b005b6042601f536101036000601f3760005180606014600357640badc0ffee60ff55"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_8] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "701234567890abcdef01234567890abcdef0600052604060206010600f60006004356101000162fffffff15060205160005560405160015500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000011"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x3456000000000000000000000000000000000000000000000000000000000000,  # noqa: E501
                    },
                ),
                contract_8: Account(
                    storage={
                        0: 0x3456000000000000000000000000000000000000000000000000000000000000,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(
                    storage={
                        0: 0x3400000000000000000000000000000000000000000000000000000000000000,  # noqa: E501
                    },
                ),
                contract_8: Account(
                    storage={
                        0: 0x3400000000000000000000000000000000000000000000000000000000000000,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(storage={0: 0}),
                contract_8: Account(storage={0: 0}),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(storage={0: 0}),
                contract_8: Account(storage={0: 0}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account(storage={0: 0}),
                contract_8: Account(storage={0: 0}),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(storage={0: 0}),
                contract_8: Account(storage={0: 0}),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account(storage={1: 0}),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(storage={0xFF: 0xBADC0FFEE}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_8,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
