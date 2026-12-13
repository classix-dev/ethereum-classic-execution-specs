"""
Test extCodeHashInInitCode.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashInInitCodeFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashInInitCodeFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_ext_code_hash_in_init_code(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test extCodeHashInInitCode."""
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("11223344")
    )

    tx_data = [
        Bytes(
            "73b94f5374fce5edbc8e2a8697c15331677e6ebf0b3f60005573b94f5374fce5edbc8e2a8697c15331677e6ebf0b3b60015500"  # noqa: E501
        ),
        Bytes(
            "6000603380601360003960006000f5500000fe73b94f5374fce5edbc8e2a8697c15331677e6ebf0b3f60005573b94f5374fce5edbc8e2a8697c15331677e6ebf0b3b60015500"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F): Account(
                    storage={
                        0: 0x36712AA4D0DD2F64A9AE6AC09555133A157C74DDF7C079A70C33E8B4BF70DD73,  # noqa: E501
                        1: 4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                Address(0xD89B2FE30E76DC80D2E93F7DB8D32F5865BDAD83): Account(
                    storage={
                        0: 0x36712AA4D0DD2F64A9AE6AC09555133A157C74DDF7C079A70C33E8B4BF70DD73,  # noqa: E501
                        1: 4,  # noqa: E501
                    },
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
