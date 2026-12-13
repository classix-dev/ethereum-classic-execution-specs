"""
Test eoaEmpty.

Ported from:
src/GeneralStateTestsFiller/stSpecialTest/eoaEmptyFiller.yml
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
    TransactionException,
)
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stSpecialTest/eoaEmptyFiller.yml"]
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize(
    "d, g, v",
    [
        pytest.param(0, 0, 0, id="d0-g0-v0"),
        pytest.param(0, 0, 1, id="d0-g0-v1", marks=pytest.mark.exception_test),
        pytest.param(0, 1, 0, id="d0-g1-v0"),
        pytest.param(0, 1, 1, id="d0-g1-v1"),
        pytest.param(1, 0, 0, id="d1-g0-v0"),
        pytest.param(1, 0, 1, id="d1-g0-v1", marks=pytest.mark.exception_test),
        pytest.param(1, 1, 0, id="d1-g1-v0"),
        pytest.param(1, 1, 1, id="d1-g1-v1"),
    ],
)
def test_eoa_empty(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int, v: int
) -> None:
    """Test eoaEmpty."""
    contract_0 = Address(0x000000000000000000000000000000000000C0DE)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5500000,
        number=1,
        timestamp=0x3E8,
    )

    pre[Address(0x000000000000000000000000000000000000BAD1)] = Account(
        balance=1
    )
    pre[Address(0x000000000000000000000000000000000000BAD2)] = Account(nonce=1)
    pre[Address(0x000000000000000000000000000000000000BAD3)] = Account(
        balance=1, nonce=1
    )
    pre[Address(0x000000000000000000000000000000000000BAD4)] = Account(
        storage={0xDEAD: 0xBEEF}
    )
    pre[contract_0] = Account(
        nonce=1,
        code=Bytes(
            "32806000558031603155803b603b55803f603f55600181013f61013f5561bad13f61bad15561bad23f61bad25561bad33f61bad35561bad43f61bad4555a6000600060006000600435865af1505a810360f1555a90506000600060006000600061dead5af1505a810360ff555050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000DEAD)] = Account(
        balance=0x2710, nonce=1, code=Bytes("32ff")
    )
    pre[sender] = Account(balance=0x3B9ACA00)

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
    ]
    tx_gas = [0x989680, 0x98967F]
    tx_value = [0, 0x64]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0, "value": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x7F,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0, "value": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x1AAB,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"gas": 0, "value": 1},
            "network": [">=Mystique"],
            "result": {},
            "expect_exception": {
                ">=Mystique": TransactionException.INSUFFICIENT_ACCOUNT_FUNDS
            },
        },
        {
            "indexes": {"data": 0, "gas": 1, "value": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0x64,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x7F,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 1, "gas": 1, "value": 0},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0x64,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x1AAB,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 0, "gas": 1, "value": 1},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x7F,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 1, "gas": 1, "value": 1},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xA94F5374FCE5EDBC8E2A8697C15331677E6EBF0B,  # noqa: E501
                        0x31: 0,  # noqa: E501
                        0x3B: 0,  # noqa: E501
                        0x3F: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xF1: 0x1AAB,  # noqa: E501
                        0xFF: 0x1DCF,  # noqa: E501
                        0x13F: 0,  # noqa: E501
                        0xBAD1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD2: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        0xBAD4: 0,  # noqa: E501
                    },
                ),
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, g, v, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0x64,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        value=tx_value[v],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
