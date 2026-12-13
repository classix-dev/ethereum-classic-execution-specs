"""
Test pointMulAdd.

Ported from:
src/GeneralStateTestsFiller/stZeroKnowledge/pointMulAddFiller.json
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
    ["src/GeneralStateTestsFiller/stZeroKnowledge/pointMulAddFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(9), ids="d{}".format)
@pytest.mark.parametrize("g", range(4), ids="g{}".format)
def test_point_mul_add(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test pointMulAdd."""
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
            "60003560005260203560205260403560405260603560605260803560805260a03560a05260c03560c052604061012c60806000600060066207a120f2600055604061019060606080600060076207a120f260015561012c51600a5561014c51600b55610190516014556101b051601555601454600a5414600255601554600b541460035500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1de49a4b0233273bba8146af82042d004f2085ec982397db0d97da17204cc2860217327ffc463919bef80cc166d09c6172639d8589799928761bcd9f22c903d40f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0f25929bcb43d5a57391564615c9e70a992b10eafa4db109709649cf48c50dd216da2f5cb6be7a0aa72c440c53c9bbdfec6c36c7d515536431b3a865468acbba0000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "1f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db81f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c49018683193ae021a2f8920fed186cde5d9b1365116865281ccf884c1f28b1df8f1f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c49018683193ae021a2f8920fed186cde5d9b1365116865281ccf884c1f28b1df8f0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "1f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db81f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db81f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db80000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "1f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db8000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c49018683193ae021a2f8920fed186cde5d9b1365116865281ccf884c1f28b1df8f30644e72e131a029b85045b68181585d2833e84879b9709143e1f593f0000000"  # noqa: E501
        ),
        Bytes(
            "1f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db81f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c492eddcb59a6517e86bfbe35c9691479fffc6e0580000ca2706c983ff7afcb1db81f4d1d80177b1377743d1901f70d7389be7f7a35a35bfd234a8aaee615b88c49018683193ae021a2f8920fed186cde5d9b1365116865281ccf884c1f28b1df8f30644e72e131a029b85045b68181585d2833e84879b9709143e1f593efffffff"  # noqa: E501
        ),
        Bytes(
            "1de49a4b0233273bba8146af82042d004f2085ec982397db0d97da17204cc2860217327ffc463919bef80cc166d09c6172639d8589799928761bcd9f22c903d4000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001de49a4b0233273bba8146af82042d004f2085ec982397db0d97da17204cc2860217327ffc463919bef80cc166d09c6172639d8589799928761bcd9f22c903d40000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000230644e72e131a029b85045b68181585d2833e84879b9709143e1f593f0000000"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000130644e72e131a029b85045b68181585d97816a916871ca8d3c208c16d87cfd45000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
    ]
    tx_gas = [0x1E8480, 0x15F90, 0x1ADB0, 0x2EE00]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        0xB: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                        0x14: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        0x15: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        0xB: 0x18683193AE021A2F8920FED186CDE5D9B1365116865281CCF884C1F28B1DF8F,  # noqa: E501
                        0x14: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        0x15: 0x18683193AE021A2F8920FED186CDE5D9B1365116865281CCF884C1F28B1DF8F,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1, 2: 1, 3: 1}),
            },
        },
        {
            "indexes": {"data": 3, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x255E468453D7636CC1563E43F7521755F95E6C56043C7321B4AE04E772945FB0,  # noqa: E501
                        0xB: 0x225C5F1623620FD84BFBAB2D861A9D1E570F7727C540F403085998EBAF407C4,  # noqa: E501
                        0x14: 0x255E468453D7636CC1563E43F7521755F95E6C56043C7321B4AE04E772945FB0,  # noqa: E501
                        0x15: 0x225C5F1623620FD84BFBAB2D861A9D1E570F7727C540F403085998EBAF407C4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 4, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        0xB: 0x2EDDCB59A6517E86BFBE35C9691479FFFC6E0580000CA2706C983FF7AFCB1DB8,  # noqa: E501
                        0x14: 0x1F4D1D80177B1377743D1901F70D7389BE7F7A35A35BFD234A8AAEE615B88C49,  # noqa: E501
                        0x15: 0x2EDDCB59A6517E86BFBE35C9691479FFFC6E0580000CA2706C983FF7AFCB1DB8,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 5, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x255E468453D7636CC1563E43F7521755F95E6C56043C7321B4AE04E772945FB0,  # noqa: E501
                        0xB: 0x225C5F1623620FD84BFBAB2D861A9D1E570F7727C540F403085998EBAF407C4,  # noqa: E501
                        0x14: 0x255E468453D7636CC1563E43F7521755F95E6C56043C7321B4AE04E772945FB0,  # noqa: E501
                        0x15: 0x225C5F1623620FD84BFBAB2D861A9D1E570F7727C540F403085998EBAF407C4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        2: 1,  # noqa: E501
                        3: 1,  # noqa: E501
                        0xA: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        0xB: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                        0x14: 0x1DE49A4B0233273BBA8146AF82042D004F2085EC982397DB0D97DA17204CC286,  # noqa: E501
                        0x15: 0x217327FFC463919BEF80CC166D09C6172639D8589799928761BCD9F22C903D4,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7, "gas": [0, 3]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 1,  # noqa: E501
                        0xA: 0x30644E72E131A029B85045B68181585D97816A916871CA8D3C208C16D87CFD3,  # noqa: E501
                        0xB: 0x15ED738C0E0A7C92E7845F96B2AE9C0A68A6A449E3538FC7FF3EBF7A5A18A2C4,  # noqa: E501
                        0x14: 1,  # noqa: E501
                        0x15: 0x30644E72E131A029B85045B68181585D97816A916871CA8D3C208C16D87CFD45,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 8, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1, 2: 1, 3: 1}),
            },
        },
        {
            "indexes": {"gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": [0, 1, 3, 4, 5, 6], "gas": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}),
            },
        },
        {
            "indexes": {"data": [2, 8], "gas": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1, 2: 1, 3: 1}),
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
