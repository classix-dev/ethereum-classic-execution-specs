"""
Test extCodeHashSubcallOOG.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSubcallOOGFiller.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSubcallOOGFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(6), ids="d{}".format)
def test_ext_code_hash_subcall_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test extCodeHashSubcallOOG."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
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
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600060003562055730f2506000513f6001556000513b6002556020600060006000513c6000516003556000600060006000600060005161c350f260045500"  # noqa: E501
        ),
    )
    pre[Address(0x2000000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600073a000000000000000000000000000000000000000620249f0f15060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0x2100000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600073a000000000000000000000000000000000000000620249f0f25060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0x2200000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "602060006000600073a000000000000000000000000000000000000000620249f0f45060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0x3000000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600073a100000000000000000000000000000000000000620249f0f15060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0x3100000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6020600060006000600073a1000000000000000000000000000000000000006203d090f25060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0x3200000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "602060006000600073a100000000000000000000000000000000000000620249f0f45060206000f300"  # noqa: E501
        ),
    )
    pre[Address(0xA000000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000600f80601a60003960006000f560005260206000f30000fe6460206020556000526005601bf300"  # noqa: E501
        ),
    )
    pre[Address(0xA100000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000600f80606060003960006000f56000526001600155600160025560016003556001600455600160055560016006556001600755600160085560016009556001600a556001600b556001600c556001600d556001600e5560206000f30000fe6460206020556000526005601bf300"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_data = [
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000002100000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000002200000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000003000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000003100000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000003200000000000000000000000000000000000000"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 0x9FF1F274B33E3B56EDD7734520CBCDF2699FC1DC78B51644CDC56CA65BEBEEAE,  # noqa: E501
                        2: 5,  # noqa: E501
                        3: 0x6020602055000000000000000000000000000000000000000000000000000000,  # noqa: E501
                        4: 1,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [3, 4, 5]},
            "network": [">=Phoenix"],
            "result": {
                Address(
                    0x62AE0B997C8230E321B19D06B7004F25E1AC0637
                ): Account.NONEXISTENT,
                Address(
                    0xC566C94B132CE77D6E67ADD86C5A74E808578876
                ): Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
