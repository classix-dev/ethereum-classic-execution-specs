"""
Test pointAdd.

Ported from:
src/GeneralStateTestsFiller/stZeroKnowledge/pointAddFiller.json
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
    ["src/GeneralStateTestsFiller/stZeroKnowledge/pointAddFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(10), ids="d{}".format)
@pytest.mark.parametrize("g", range(4), ids="g{}".format)
def test_point_add(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test pointAdd."""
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
            "600035600052602035602052604035604052606035606052604060c860806000600060066207a120f260005560c85160015560e85160025500"  # noqa: E501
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
    tx_gas = [0xF4240, 0x1ADB0, 0x249F0, 0x11170]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x30644E72E131A029B85045B68181585D97816A916871CA8D3C208C16D87CFD3,  # noqa: E501
                        2: 0x15ED738C0E0A7C92E7845F96B2AE9C0A68A6A449E3538FC7FF3EBF7A5A18A2C4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": [2, 5, 6], "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": [3, 4], "gas": [0, 1, 2]},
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
            "indexes": {"data": 7, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        2: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 8, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        2: 0x18683193AE021A2F8920FED186CDE5D9B1365116865281CCF884C1F28B1DF8F,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 9, "gas": [0, 1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x59A381FEC09E29448A58AE8905F41D1EB8FF0ED755AA0F827821AEFDE02EC7D,  # noqa: E501
                        2: 0x269D2516BF8C4F5798CC1267162E59ADD561E5537A328FE0F28A252FA287A72A,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7, "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        2: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 8, "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        2: 0x18683193AE021A2F8920FED186CDE5D9B1365116865281CCF884C1F28B1DF8F,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [0, 2, 3, 4, 5, 6, 7, 8, 9], "gas": 3},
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
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
