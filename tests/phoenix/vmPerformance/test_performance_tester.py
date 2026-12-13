"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmPerformance/performanceTesterFiller.yml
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
    [
        "src/GeneralStateTestsFiller/VMTests/vmPerformance/performanceTesterFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(5), ids="d{}".format)
def test_performance_tester(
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

    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes(
            "608060405234801561001057600080fd5b506004361061004c5760003560e01c80632839e9281461005157806361047ff414610081578063c6c2ea17146100b1578063faa073f8146100e1575b600080fd5b61006b6004803603810190610066919061025d565b610111565b60405161007891906102ac565b60405180910390f35b61009b60048036038101906100969190610230565b61018a565b6040516100a891906102ac565b60405180910390f35b6100cb60048036038101906100c69190610230565b6101e3565b6040516100d891906102ac565b60405180910390f35b6100fb60048036038101906100f6919061025d565b6101fe565b60405161010891906102ac565b60405180910390f35b60008083141561012f5760018261012891906102c7565b9050610184565b60008214156101565761014f600184610148919061031d565b6001610111565b9050610184565b610181600184610166919061031d565b61017c85600186610177919061031d565b610111565b610111565b90505b92915050565b60008082148061019a5750600182145b156101a7578190506101de565b6101bc6002836101b7919061031d565b61018a565b6101d16001846101cc919061031d565b61018a565b6101db91906102c7565b90505b919050565b60006101ee8261018a565b6000819055506160a79050919050565b600061020a8383610111565b600081905550600054905092915050565b60008135905061022a8161038f565b92915050565b6000602082840312156102465761024561038a565b5b60006102548482850161021b565b91505092915050565b600080604083850312156102745761027361038a565b5b60006102828582860161021b565b92505060206102938582860161021b565b9150509250929050565b6102a681610351565b82525050565b60006020820190506102c1600083018461029d565b92915050565b60006102d282610351565b91506102dd83610351565b9250827fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff038211156103125761031161035b565b5b828201905092915050565b600061032882610351565b915061033383610351565b9250828210156103465761034561035b565b5b828203905092915050565b6000819050919050565b7f4e487b7100000000000000000000000000000000000000000000000000000000600052601160045260246000fd5b600080fd5b61039881610351565b81146103a357600080fd5b5056fea264697066735822122054ff3c5c016e97a973ce45a341f16ffb243e70c6bfe2036f1a364ec871bb40a164736f6c63430008050033"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "c6c2ea17000000000000000000000000000000000000000000000000000000000000000a"  # noqa: E501
        ),
        Bytes(
            "c6c2ea170000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "faa073f800000000000000000000000000000000000000000000000000000000000000030000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "faa073f800000000000000000000000000000000000000000000000000000000000000030000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "faa073f800000000000000000000000000000000000000000000000000000000000000030000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x37}),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x3DB}),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0xD}),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x1D}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0x3D}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
