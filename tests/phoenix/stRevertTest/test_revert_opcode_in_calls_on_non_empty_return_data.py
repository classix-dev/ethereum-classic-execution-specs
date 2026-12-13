"""
Test RevertOpcodeInCallsOnNonEmptyReturnData.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertOpcodeInCallsOnNonEmptyReturnDataFiller.json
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
        "src/GeneralStateTestsFiller/stRevertTest/RevertOpcodeInCallsOnNonEmptyReturnDataFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_revert_opcode_in_calls_on_non_empty_return_data(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test RevertOpcodeInCallsOnNonEmptyReturnData."""
    contract_0 = Address(0x094F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xB0005374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_2 = Address(0xB1005374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_3 = Address(0xB2005374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_4 = Address(0xB3005374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_5 = Address(0xB3305374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_6 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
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
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f150600060006000600060006000356203f7a0f1600a5500"  # noqa: E501
        ),
        storage={0xA: 0xFF},
    )
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_1] = Account(
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f1506000600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b61c350f16000553d60025500"  # noqa: E501
        ),
    )
    pre[contract_2] = Account(
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f1506000600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b61c350f26000553d60025500"  # noqa: E501
        ),
    )
    pre[contract_3] = Account(
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f150600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b61c350f46000553d60025500"  # noqa: E501
        ),
    )
    pre[contract_4] = Account(
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f1506000600060006000600073b3305374fce5edbc8e2a8697c15331677e6ebf0b620186a0f16000553d60025500"  # noqa: E501
        ),
    )
    pre[contract_5] = Account(
        balance=1,
        code=Bytes(
            "6000600060006000600073ffff5374fce5edbc8e2a8697c15331677e6ebf0b6000f1506000600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b61c350f16004553d60055500"  # noqa: E501
        ),
    )
    pre[contract_6] = Account(
        balance=1, code=Bytes("600c60015560016000fd600d60035500")
    )
    pre[Address(0xFFFF5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        balance=1, code=Bytes("600c60015260406000f300")
    )

    tx_data = [
        Bytes(
            "000000000000000000000000b0005374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
        Bytes(
            "000000000000000000000000b1005374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
        Bytes(
            "000000000000000000000000b2005374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
        Bytes(
            "000000000000000000000000b3005374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
    ]
    tx_gas = [0xD1F60, 0x6D60]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0xA: 1}),
                contract_1: Account(storage={2: 1}, nonce=0),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 0, "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(storage={}),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0xA: 1}),
                contract_2: Account(storage={2: 1}, nonce=0),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 1, "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(storage={}),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0xA: 1}),
                contract_3: Account(storage={2: 1}, nonce=0),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 2, "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(storage={}),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 3, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0xA: 1}),
                contract_4: Account(storage={0: 1}, nonce=0),
                contract_5: Account(storage={5: 1}, nonce=0),
                contract_6: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 3, "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0xA: 0xFF}),
                contract_4: Account(storage={0: 0}, nonce=0),
                contract_5: Account(storage={5: 0}, nonce=0),
                contract_6: Account(storage={}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
