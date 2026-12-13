"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/pushFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/pushFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(32), ids="d{}".format)
def test_push(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000000100)
    contract_1 = Address(0x0000000000000000000000000000000000000101)
    contract_2 = Address(0x0000000000000000000000000000000000000102)
    contract_3 = Address(0x0000000000000000000000000000000000000103)
    contract_4 = Address(0x0000000000000000000000000000000000000104)
    contract_5 = Address(0x0000000000000000000000000000000000000105)
    contract_6 = Address(0x0000000000000000000000000000000000000106)
    contract_7 = Address(0x0000000000000000000000000000000000000107)
    contract_8 = Address(0x0000000000000000000000000000000000000108)
    contract_9 = Address(0x0000000000000000000000000000000000000109)
    contract_10 = Address(0x000000000000000000000000000000000000010A)
    contract_11 = Address(0x000000000000000000000000000000000000010B)
    contract_12 = Address(0x000000000000000000000000000000000000010C)
    contract_13 = Address(0x000000000000000000000000000000000000010D)
    contract_14 = Address(0x000000000000000000000000000000000000010E)
    contract_15 = Address(0x000000000000000000000000000000000000010F)
    contract_16 = Address(0x0000000000000000000000000000000000000110)
    contract_17 = Address(0x0000000000000000000000000000000000000111)
    contract_18 = Address(0x0000000000000000000000000000000000000112)
    contract_19 = Address(0x0000000000000000000000000000000000000113)
    contract_20 = Address(0x0000000000000000000000000000000000000114)
    contract_21 = Address(0x0000000000000000000000000000000000000115)
    contract_22 = Address(0x0000000000000000000000000000000000000116)
    contract_23 = Address(0x0000000000000000000000000000000000000117)
    contract_24 = Address(0x0000000000000000000000000000000000000118)
    contract_25 = Address(0x0000000000000000000000000000000000000119)
    contract_26 = Address(0x000000000000000000000000000000000000011A)
    contract_27 = Address(0x000000000000000000000000000000000000011B)
    contract_28 = Address(0x000000000000000000000000000000000000011C)
    contract_29 = Address(0x000000000000000000000000000000000000011D)
    contract_30 = Address(0x000000000000000000000000000000000000011E)
    contract_31 = Address(0x000000000000000000000000000000000000011F)
    contract_32 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("60ff600055")
    )
    pre[contract_1] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("61eeff600055")
    )
    pre[contract_2] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("62ddeeff600055")
    )
    pre[contract_3] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("63ccddeeff600055")
    )
    pre[contract_4] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("64bbccddeeff600055")
    )
    pre[contract_5] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("65aabbccddeeff600055")
    )
    pre[contract_6] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("6699aabbccddeeff600055")
    )
    pre[contract_7] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("678899aabbccddeeff600055")
    )
    pre[contract_8] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("68778899aabbccddeeff600055")
    )
    pre[contract_9] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("6966778899aabbccddeeff600055")
    )
    pre[contract_10] = Account(
        balance=0xBA1A9CE0BA1A9CE, code=Bytes("6a5566778899aabbccddeeff600055")
    )
    pre[contract_11] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("6b445566778899aabbccddeeff600055"),
    )
    pre[contract_12] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("6c33445566778899aabbccddeeff600055"),
    )
    pre[contract_13] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("6d2233445566778899aabbccddeeff600055"),
    )
    pre[contract_14] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("6e112233445566778899aabbccddeeff600055"),
    )
    pre[contract_15] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("6f00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_16] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("70ff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_17] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("71eeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_18] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("72ddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_19] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("73ccddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_20] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("74bbccddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_21] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("75aabbccddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_22] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("7699aabbccddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_23] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("778899aabbccddeeff00112233445566778899aabbccddeeff600055"),
    )
    pre[contract_24] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "78778899aabbccddeeff00112233445566778899aabbccddeeff600055"
        ),
    )
    pre[contract_25] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7966778899aabbccddeeff00112233445566778899aabbccddeeff600055"
        ),
    )
    pre[contract_26] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7a5566778899aabbccddeeff00112233445566778899aabbccddeeff600055"
        ),
    )
    pre[contract_27] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7b445566778899aabbccddeeff00112233445566778899aabbccddeeff600055"
        ),
    )
    pre[contract_28] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7c33445566778899aabbccddeeff00112233445566778899aabbccddeeff600055"  # noqa: E501
        ),
    )
    pre[contract_29] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7d2233445566778899aabbccddeeff00112233445566778899aabbccddeeff600055"  # noqa: E501
        ),
    )
    pre[contract_30] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7e112233445566778899aabbccddeeff00112233445566778899aabbccddeeff600055"  # noqa: E501
        ),
    )
    pre[contract_31] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "7f00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff600055"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0x100000000000)
    pre[contract_32] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes("60006000600060006000600435610100015af100"),
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000008"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000009"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000d"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000e"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000000f"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000011"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000012"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000013"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000014"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000015"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000016"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000017"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000018"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000019"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001d"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001e"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000001f"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0xFF}),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(storage={0: 0xEEFF}),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(storage={0: 0xDDEEFF}),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(storage={0: 0xCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account(storage={0: 0xBBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(storage={0: 0xAABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account(storage={0: 0x99AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(storage={0: 0x8899AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 8},
            "network": [">=Phoenix"],
            "result": {
                contract_8: Account(storage={0: 0x778899AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Phoenix"],
            "result": {
                contract_9: Account(storage={0: 0x66778899AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Phoenix"],
            "result": {
                contract_10: Account(storage={0: 0x5566778899AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 11},
            "network": [">=Phoenix"],
            "result": {
                contract_11: Account(storage={0: 0x445566778899AABBCCDDEEFF}),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Phoenix"],
            "result": {
                contract_12: Account(
                    storage={0: 0x33445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 13},
            "network": [">=Phoenix"],
            "result": {
                contract_13: Account(
                    storage={0: 0x2233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 14},
            "network": [">=Phoenix"],
            "result": {
                contract_14: Account(
                    storage={0: 0x112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Phoenix"],
            "result": {
                contract_15: Account(
                    storage={0: 0x112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 16},
            "network": [">=Phoenix"],
            "result": {
                contract_16: Account(
                    storage={0: 0xFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 17},
            "network": [">=Phoenix"],
            "result": {
                contract_17: Account(
                    storage={0: 0xEEFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 18},
            "network": [">=Phoenix"],
            "result": {
                contract_18: Account(
                    storage={0: 0xDDEEFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 19},
            "network": [">=Phoenix"],
            "result": {
                contract_19: Account(
                    storage={0: 0xCCDDEEFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 20},
            "network": [">=Phoenix"],
            "result": {
                contract_20: Account(
                    storage={0: 0xBBCCDDEEFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 21},
            "network": [">=Phoenix"],
            "result": {
                contract_21: Account(
                    storage={0: 0xAABBCCDDEEFF00112233445566778899AABBCCDDEEFF}
                ),
            },
        },
        {
            "indexes": {"data": 22},
            "network": [">=Phoenix"],
            "result": {
                contract_22: Account(
                    storage={
                        0: 0x99AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 23},
            "network": [">=Phoenix"],
            "result": {
                contract_23: Account(
                    storage={
                        0: 0x8899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 24},
            "network": [">=Phoenix"],
            "result": {
                contract_24: Account(
                    storage={
                        0: 0x778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 25},
            "network": [">=Phoenix"],
            "result": {
                contract_25: Account(
                    storage={
                        0: 0x66778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 26},
            "network": [">=Phoenix"],
            "result": {
                contract_26: Account(
                    storage={
                        0: 0x5566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 27},
            "network": [">=Phoenix"],
            "result": {
                contract_27: Account(
                    storage={
                        0: 0x445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 28},
            "network": [">=Phoenix"],
            "result": {
                contract_28: Account(
                    storage={
                        0: 0x33445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 29},
            "network": [">=Phoenix"],
            "result": {
                contract_29: Account(
                    storage={
                        0: 0x2233445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 30},
            "network": [">=Phoenix"],
            "result": {
                contract_30: Account(
                    storage={
                        0: 0x112233445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 31},
            "network": [">=Phoenix"],
            "result": {
                contract_31: Account(
                    storage={
                        0: 0x112233445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF,  # noqa: E501
                    },
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_32,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
