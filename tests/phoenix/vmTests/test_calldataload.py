"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/calldataloadFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/calldataloadFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
def test_calldataload(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000000200)
    contract_1 = Address(0x0000000000000000000000000000000000000201)
    contract_2 = Address(0x0000000000000000000000000000000000000205)
    contract_3 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[Address(0x0000000000000000000000000000000000000100)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "602560005360606001536000600060026000600061020062fffffff100"
        ),
    )
    pre[Address(0x0000000000000000000000000000000000000101)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff60005260236020536000600060216000600061020162fffffff100"  # noqa: E501
        ),
    )
    pre[Address(0x0000000000000000000000000000000000000102)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7f123456789abcdef0000000000000000000000000000000000000000000000000600052600060205360246021536000600060226000600061020562fffffff100"  # noqa: E501
        ),
    )
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("60003560005500")
    )
    pre[contract_1] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("60013560005500")
    )
    pre[contract_2] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("60053560005500")
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_3] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("600060006000600060006004356101000162fffffff100"),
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
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x2560000000000000000000000000000000000000000000000000000000000000,  # noqa: E501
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
                        0: 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF23,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0xBCDEF00000000000000000000000000000000000000000000000000024000000,  # noqa: E501
                    },
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_3,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
