"""
Test pointAddTrunc.

Ported from:
src/GeneralStateTestsFiller/stZeroKnowledge/pointAddTruncFiller.json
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
    ["src/GeneralStateTestsFiller/stZeroKnowledge/pointAddTruncFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(10), ids="d{}".format)
@pytest.mark.parametrize("g", range(4), ids="g{}".format)
def test_point_add_trunc(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test pointAddTrunc."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x68795C4AA09D6F4ED3E5DEDDF8C2AD3049A601DA),
        difficulty=0x20000,
        gas_limit=0x3D37EF,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)
    pre[contract_0] = Account(
        code=Bytes(
            "600035600052602035602052604035604052606035606052604060c860406000600060066207a120f260005560c85160015560e85160025500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "0000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25919bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba"  # noqa: E501
        ),
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba"  # noqa: E501
        ),
        Bytes(
            "0f25919bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba"  # noqa: E501
        ),
        Bytes(
            "0f25919bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25919bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba"  # noqa: E501
        ),
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba"  # noqa: E501
        ),
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba1de49a4b0233273bba8146af82042d004f2085ec982397db0d97da17204cc2860217327ffc463919bef80cc166d09c6172639d8589799928761bcd9f22c903d4"  # noqa: E501
        ),
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba00000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
    ]
    tx_gas = [0xF4240, 0x1ADB0, 0x30D40, 0x13880]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1, 2: 2}),
            },
        },
        {
            "indexes": {"data": 1, "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xF25929BCB43D5A57391564615C9E70A992B10EAFA4DB109709649CF48C50DD2,  # noqa: E501
                        2: 0x16DA2F5CB6BE7A0AA72C440C53C9BBDFEC6C36C7D515536431B3A865468ACBBA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [5, 6], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": 3, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xF25929BCB43D5A57391564615C9E70A992B10EAFA4DB109709649CF48C50DD2,  # noqa: E501
                        2: 0x16DA2F5CB6BE7A0AA72C440C53C9BBDFEC6C36C7D515536431B3A865468ACBBA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 4, "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": [7, 8, 9], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xF25929BCB43D5A57391564615C9E70A992B10EAFA4DB109709649CF48C50DD2,  # noqa: E501
                        2: 0x16DA2F5CB6BE7A0AA72C440C53C9BBDFEC6C36C7D515536431B3A865468ACBBA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [2, 3, 7, 8, 9], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xF25929BCB43D5A57391564615C9E70A992B10EAFA4DB109709649CF48C50DD2,  # noqa: E501
                        2: 0x16DA2F5CB6BE7A0AA72C440C53C9BBDFEC6C36C7D515536431B3A865468ACBBA,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [5, 6], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": [0, 2, 3, 5, 6, 7, 8, 9], "gas": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": [1, 4], "gas": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
