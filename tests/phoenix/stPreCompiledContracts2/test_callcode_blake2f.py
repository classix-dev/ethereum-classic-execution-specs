"""
Test CALLCODEBlake2f.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEBlake2fFiller.json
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
        "src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEBlake2fFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize(
    "d, g",
    [
        pytest.param(0, 0, id="d0-g0"),
        pytest.param(0, 1, id="d0-g1"),
        pytest.param(0, 2, id="d0-g2"),
        pytest.param(0, 3, id="d0-g3"),
        pytest.param(1, 0, id="d1-g0"),
        pytest.param(1, 1, id="d1-g1"),
        pytest.param(1, 2, id="d1-g2"),
        pytest.param(1, 3, id="d1-g3"),
        pytest.param(2, 0, id="d2-g0"),
        pytest.param(2, 1, id="d2-g1"),
        pytest.param(2, 2, id="d2-g2"),
        pytest.param(2, 3, id="d2-g3"),
        pytest.param(3, 0, id="d3-g0"),
        pytest.param(3, 1, id="d3-g1"),
        pytest.param(3, 2, id="d3-g2"),
        pytest.param(3, 3, id="d3-g3"),
        pytest.param(4, 0, id="d4-g0"),
        pytest.param(4, 1, id="d4-g1"),
        pytest.param(4, 2, id="d4-g2"),
        pytest.param(4, 3, id="d4-g3"),
        pytest.param(5, 0, id="d5-g0"),
        pytest.param(5, 1, id="d5-g1"),
        pytest.param(5, 2, id="d5-g2"),
        pytest.param(5, 3, id="d5-g3"),
        pytest.param(6, 0, id="d6-g0"),
        pytest.param(6, 1, id="d6-g1"),
        pytest.param(6, 2, id="d6-g2"),
        pytest.param(6, 3, id="d6-g3"),
        pytest.param(7, 0, id="d7-g0"),
        pytest.param(7, 1, id="d7-g1"),
        pytest.param(7, 2, id="d7-g2"),
        pytest.param(7, 3, id="d7-g3"),
        pytest.param(8, 0, id="d8-g0"),
        pytest.param(8, 1, id="d8-g1"),
        pytest.param(8, 2, id="d8-g2"),
        pytest.param(8, 3, id="d8-g3"),
        pytest.param(9, 0, id="d9-g0", marks=pytest.mark.slow),
        pytest.param(9, 1, id="d9-g1"),
        pytest.param(9, 2, id="d9-g2"),
        pytest.param(9, 3, id="d9-g3"),
        pytest.param(10, 0, id="d10-g0"),
        pytest.param(10, 1, id="d10-g1"),
        pytest.param(10, 2, id="d10-g2"),
        pytest.param(10, 3, id="d10-g3"),
    ],
)
def test_callcode_blake2f(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test CALLCODEBlake2f."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x2540BE400,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "36600060003760406103e8366000600060095af26001556103e8516002556104085160035500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0x3635C9ADC5DEA00000)

    tx_data = [
        Bytes(""),
        Bytes(
            "00000c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "000000000c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "0000000c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "0000000048c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "0000000c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "0000000c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "0000000148c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "007a120048c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e1319cde05b61626300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000300000000000000000000000000000001"  # noqa: E501
        ),
        Bytes("000c"),
    ]
    tx_gas = [0x5F5E100, 0x15F90, 0x1ADB0, 0x30D40]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": [0, 1, 2, 3, 9, 10], "gas": [1, 2, 3]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": [1, 2, 3], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0x8C9BCF367E6096A3BA7CA8485AE67BB2BF894FE72F36E3CF1361D5F3AF54FA5,  # noqa: E501
                        3: 0xD282E6AD7F520E511F6C3E2B8C68059B9442BE0454267CE079217E1319CDE05B,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0xBA80A53F981C4D0D6A2797B69F12F6E94C212F14685AC4B74B12BB6FDBFFA2D1,  # noqa: E501
                        3: 0x7D87C5392AAB792DC252D5DE4533CC9518D38AA8DBF1925AB92386EDD4009923,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0x75AB69D3190A562C51AEF8D88F1C2775876944407270C42C9844252C26D28752,  # noqa: E501
                        3: 0x98743E7F6D5EA2F2D3E8D226039CD31B4E426AC4F2D3D666A610C2116FDE4735,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0xB63A380CB2897D521994A85234EE2C181B5F844D2C624C002677E9703449D2FB,  # noqa: E501
                        3: 0xA551B3A8333BCDF5F2F7E08993D53923DE3D64FCC68C034E717B9293FED7A421,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 8},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0x8C9BCF367E6096A3BA7CA8485AE67BB2BF894FE72F36E3CF1361D5F3AF54FA5,  # noqa: E501
                        3: 0xD182E6AD7F520E511F6C3E2B8C68059B6BBD41FBABD9831F79217E1319CDE05B,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 9, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        1: 1,  # noqa: E501
                        2: 0x6D2CE9E534D50E18FF866AE92D70CCEBA79BBCD14C63819FE48752C8ACA87A4B,  # noqa: E501
                        3: 0xB7DCC230D22A4047F0486CFCFB50A17B24B2899EB8FCA370F22240ADB5170189,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 10, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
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
