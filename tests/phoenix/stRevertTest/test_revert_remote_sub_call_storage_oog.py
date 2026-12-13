"""
Test RevertRemoteSubCallStorageOOG.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertRemoteSubCallStorageOOGFiller.yml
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
        "src/GeneralStateTestsFiller/stRevertTest/RevertRemoteSubCallStorageOOGFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_revert_remote_sub_call_storage_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test RevertRemoteSubCallStorageOOG."""
    contract_0 = Address(0xA000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "608060405234801561001057600080fd5b50600436106100415760003560e01c806354d1405f14610046578063b28175c414610050578063c04062261461005a575b600080fd5b61004e610064565b005b610058610110565b005b610062610116565b005b6000604051610072906101b6565b604051809103906000f08015801561008e573d6000803e3d6000fd5b5090508073ffffffffffffffffffffffffffffffffffffffff166373027f6d306040518263ffffffff1660e01b81526004016100ca91906101d2565b600060405180830381600087803b1580156100e457600080fd5b505af11580156100f8573d6000803e3d6000fd5b50505050600360025560038055622fffff6000205050565b60028055565b6000604051610124906101b6565b604051809103906000f080158015610140573d6000803e3d6000fd5b5090508073ffffffffffffffffffffffffffffffffffffffff166373027f6d306040518263ffffffff1660e01b815260040161017c91906101d2565b600060405180830381600087803b15801561019657600080fd5b505af11580156101aa573d6000803e3d6000fd5b50505050600360025550565b6102bd8061022083390190565b6101cc816101ed565b82525050565b60006020820190506101e760008301846101c3565b92915050565b60006101f8826101ff565b9050919050565b600073ffffffffffffffffffffffffffffffffffffffff8216905091905056fe608060405234801561001057600080fd5b5061029d806100206000396000f3fe608060405234801561001057600080fd5b506004361061002b5760003560e01c806373027f6d14610030575b600080fd5b61004a6004803603810190610045919061015b565b61004c565b005b6000808273ffffffffffffffffffffffffffffffffffffffff166040516024016040516020818303038152906040527fb28175c4000000000000000000000000000000000000000000000000000000007bffffffffffffffffffffffffffffffffffffffffffffffffffffffff19166020820180517bffffffffffffffffffffffffffffffffffffffffffffffffffffffff83818316178352505050506040516100f691906101b9565b6000604051808303816000865af19150503d8060008114610133576040519150601f19603f3d011682016040523d82523d6000602084013e610138565b606091505b509150915081600155505050565b60008135905061015581610250565b92915050565b6000602082840312156101715761017061024b565b5b600061017f84828501610146565b91505092915050565b6000610193826101d0565b61019d81856101db565b93506101ad818560208601610218565b80840191505092915050565b60006101c58284610188565b915081905092915050565b600081519050919050565b600081905092915050565b60006101f1826101f8565b9050919050565b600073ffffffffffffffffffffffffffffffffffffffff82169050919050565b60005b8381101561023657808201518184015260208101905061021b565b83811115610245576000848401525b50505050565b600080fd5b610259816101e6565b811461026457600080fd5b5056fea2646970667358221220cc1ec16eb99809c9355ac2b0f47ebae18fde51d99162aae9a29e9584f704020e64736f6c63430008050033a2646970667358221220491d64a548a533c8625113959109ba509b7f33ac2b24353dba53ecf0207985ef64736f6c63430008050033"  # noqa: E501
        ),
        storage={2: 0xFF},
    )
    pre[sender] = Account(balance=0xE8D4A51000)

    tx_data = [
        Bytes("c0406226"),
        Bytes("54d1405f"),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={2: 3}),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={2: 0xFF}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x155CC0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
