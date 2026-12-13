"""
Test extCodeHashPrecompiles.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashPrecompilesFiller.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashPrecompilesFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(9), ids="d{}".format)
def test_ext_code_hash_precompiles(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test extCodeHashPrecompiles."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("60146000600c376000513f6000556000513b60015500"),
        storage={0: 0xAB, 1: 0xAB},
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_data = [
        Bytes("095e7baea6a6c7c4c2dfeb977efac326af552d87"),
        Bytes("0000000000000000000000000000000000000001"),
        Bytes("0000000000000000000000000000000000000002"),
        Bytes("0000000000000000000000000000000000000003"),
        Bytes("0000000000000000000000000000000000000004"),
        Bytes("0000000000000000000000000000000000000005"),
        Bytes("0000000000000000000000000000000000000006"),
        Bytes("0000000000000000000000000000000000000007"),
        Bytes("0000000000000000000000000000000000000008"),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xE5FBFC8AB6F527DF72B0A0EA8E0605DCC45E3CEA1C7F2437B8C06592F7957451,  # noqa: E501
                        1: 0x16,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640001,
                ),
            },
        },
        {
            "indexes": {"data": [1, 2, 3, 4, 5, 6, 7, 8]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={0: 0, 1: 0}, balance=0xDE0B6B3A7640001
                ),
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
