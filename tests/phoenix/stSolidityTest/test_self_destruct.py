"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stSolidityTest/SelfDestructFiller.yml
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
    ["src/GeneralStateTestsFiller/stSolidityTest/SelfDestructFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
def test_self_destruct(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000000001)
    contract_1 = Address(0x0000000000000000000000000000000000000002)
    contract_2 = Address(0x0000000000000000000000000000000000000003)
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

    pre[contract_0] = Account(balance=1)
    pre[contract_1] = Account(balance=1)
    pre[contract_2] = Account(balance=1)
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_3] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "608060405234801561001057600080fd5b506004361061002b5760003560e01c80634cbe9d7214610030575b600080fd5b61004a60048036038101906100459190610280565b61004c565b005b600060018214156100cf5773dead00000000000000000000000000000000000190508073ffffffffffffffffffffffffffffffffffffffff1663b0bea7256040518163ffffffff1660e01b8152600401600060405180830381600087803b1580156100b657600080fd5b505af11580156100ca573d6000803e3d6000fd5b505050505b60028214156101505773dead00000000000000000000000000000000000290508073ffffffffffffffffffffffffffffffffffffffff1663b0bea7256040518163ffffffff1660e01b8152600401600060405180830381600087803b15801561013757600080fd5b505af115801561014b573d6000803e3d6000fd5b505050505b60038214156101d15773dead00000000000000000000000000000000000390508073ffffffffffffffffffffffffffffffffffffffff1663b0bea7256040518163ffffffff1660e01b8152600401600060405180830381600087803b1580156101b857600080fd5b505af11580156101cc573d6000803e3d6000fd5b505050505b73dead00000000000000000000000000000000000173ffffffffffffffffffffffffffffffffffffffff163160018190555073dead00000000000000000000000000000000000273ffffffffffffffffffffffffffffffffffffffff163160028190555073dead00000000000000000000000000000000000373ffffffffffffffffffffffffffffffffffffffff16316003819055505050565b60008135905061027a816102bc565b92915050565b600060208284031215610296576102956102b7565b5b60006102a48482850161026b565b91505092915050565b6000819050919050565b600080fd5b6102c5816102ad565b81146102d057600080fd5b5056fea2646970667358221220d02e5129ac22d6194d3f0aa3f9378febb5435794b4760a3b69b54e6dd477caba64736f6c63430008050033"  # noqa: E501
        ),
    )
    pre[Address(0xDEAD000000000000000000000000000000000001)] = Account(
        balance=0xFFFFFFFFFFFFFF,
        code=Bytes(
            "60806040526004361060265760003560e01c80632c3f2bf314602b578063b0bea72514603f575b600080fd5b348015603657600080fd5b50603d6047565b005b60456061565b005b600273ffffffffffffffffffffffffffffffffffffffff16ff5b3073ffffffffffffffffffffffffffffffffffffffff16632c3f2bf36040518163ffffffff1660e01b8152600401600060405180830381600087803b15801560a857600080fd5b505af115801560bb573d6000803e3d6000fd5b50505050600173ffffffffffffffffffffffffffffffffffffffff16fffea2646970667358221220b1289c6fc4fa3b244345540665588e75530c11dd7f7effd9e4ccae088064338264736f6c63430008050033"  # noqa: E501
        ),
    )
    pre[Address(0xDEAD000000000000000000000000000000000002)] = Account(
        balance=0xFFFFFFFFFFFFFF,
        code=Bytes(
            "60806040526004361060265760003560e01c80632c3f2bf314602b578063b0bea72514603f575b600080fd5b348015603657600080fd5b50603d6047565b005b60456060565b005b3073ffffffffffffffffffffffffffffffffffffffff16ff5b3073ffffffffffffffffffffffffffffffffffffffff16632c3f2bf36040518163ffffffff1660e01b8152600401600060405180830381600087803b15801560a757600080fd5b505af115801560ba573d6000803e3d6000fd5b50505050600373ffffffffffffffffffffffffffffffffffffffff16fffea264697066735822122074777d5f9c3f8f2f7cc4daa598fcb2e772365c547b9b80469dee065d6cdffad664736f6c63430008050033"  # noqa: E501
        ),
    )
    pre[Address(0xDEAD000000000000000000000000000000000003)] = Account(
        balance=0xFFFFFFFFFFFFFF,
        code=Bytes(
            "60806040526004361060265760003560e01c80632c3f2bf314602b578063b0bea72514603f575b600080fd5b348015603657600080fd5b50603d6047565b005b60456060565b005b3073ffffffffffffffffffffffffffffffffffffffff16ff5b3073ffffffffffffffffffffffffffffffffffffffff16632c3f2bf36040518163ffffffff1660e01b8152600401600060405180830381600087803b15801560a757600080fd5b505af115801560ba573d6000803e3d6000fd5b505050503073ffffffffffffffffffffffffffffffffffffffff16fffea264697066735822122079e430c1420ee46a0c9bce0266668bc740895091f7b09b4fde83f08960cf2b7b64736f6c63430008050033"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "4cbe9d720000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "4cbe9d720000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "4cbe9d720000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(balance=0x100000000000000),
                contract_2: Account(balance=1),
                contract_3: Account(
                    storage={1: 0, 2: 0xFFFFFFFFFFFFFF, 3: 0xFFFFFFFFFFFFFF}
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(balance=1),
                contract_2: Account(balance=1),
                contract_3: Account(
                    storage={1: 0xFFFFFFFFFFFFFF, 2: 0, 3: 0xFFFFFFFFFFFFFF}
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(balance=1),
                contract_2: Account(balance=1),
                contract_3: Account(
                    storage={1: 0xFFFFFFFFFFFFFF, 2: 0xFFFFFFFFFFFFFF, 3: 0}
                ),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_3,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
