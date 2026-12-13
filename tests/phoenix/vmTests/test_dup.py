"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/VMTests/vmTests/dupFiller.yml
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
    ["src/GeneralStateTestsFiller/VMTests/vmTests/dupFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(16), ids="d{}".format)
def test_dup(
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
    contract_16 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601080600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601081600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_2] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601082600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_3] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601083600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_4] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601084600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_5] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601085600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_6] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601086600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_7] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601087600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_8] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601088600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_9] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f601089600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_10] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108a600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_11] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108b600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_12] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108c600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_13] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108d600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_14] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108e600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[contract_15] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "6000600160026003600460056006600760086009600a600b600c600d600e600f60108f600055600155600255600355600455600555600655600755600855600955600a55600b55600c55600d55600e55600f55"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0x100000000000)
    pre[contract_16] = Account(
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
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x10,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(
                    storage={
                        0: 0xF,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0xE,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(
                    storage={
                        0: 0xD,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account(
                    storage={
                        0: 0xC,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(
                    storage={
                        0: 0xB,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account(
                    storage={
                        0: 0xA,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(
                    storage={
                        0: 9,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 8},
            "network": [">=Phoenix"],
            "result": {
                contract_8: Account(
                    storage={
                        0: 8,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Phoenix"],
            "result": {
                contract_9: Account(
                    storage={
                        0: 7,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Phoenix"],
            "result": {
                contract_10: Account(
                    storage={
                        0: 6,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 11},
            "network": [">=Phoenix"],
            "result": {
                contract_11: Account(
                    storage={
                        0: 5,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Phoenix"],
            "result": {
                contract_12: Account(
                    storage={
                        0: 4,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 13},
            "network": [">=Phoenix"],
            "result": {
                contract_13: Account(
                    storage={
                        0: 3,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 14},
            "network": [">=Phoenix"],
            "result": {
                contract_14: Account(
                    storage={
                        0: 2,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Phoenix"],
            "result": {
                contract_15: Account(
                    storage={
                        0: 1,
                        1: 0x10,
                        2: 0xF,
                        3: 0xE,
                        4: 0xD,
                        5: 0xC,
                        6: 0xB,
                        7: 0xA,
                        8: 9,
                        9: 8,
                        0xA: 7,
                        0xB: 6,
                        0xC: 5,
                        0xD: 4,
                        0xE: 3,
                        0xF: 2,
                    }
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_16,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
