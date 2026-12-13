"""
Test CREATE2_HighNonceDelegatecall.

Ported from:
src/GeneralStateTestsFiller/stCreate2/CREATE2_HighNonceDelegatecallFiller.yml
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
        "src/GeneralStateTestsFiller/stCreate2/CREATE2_HighNonceDelegatecallFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Atlantis")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize(
    "d",
    [
        pytest.param(0, id="d0"),
        pytest.param(1, id="d1"),
        pytest.param(2, id="d2"),
        pytest.param(3, id="d3"),
        pytest.param(4, id="d4"),
        pytest.param(5, id="d5"),
        pytest.param(6, id="d6"),
        pytest.param(7, id="d7"),
        pytest.param(8, id="d8"),
        pytest.param(9, id="d9"),
        pytest.param(10, id="d10"),
        pytest.param(11, id="d11"),
    ],
)
def test_create2_high_nonce_delegatecall(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test CREATE2_HighNonceDelegatecall."""
    contract_0 = Address(0x000000000000000000000000FFFFFFFFFFFFFFFE)
    contract_1 = Address(0x000000000000000000000000FFFFFFFFFFFFFFFF)
    contract_2 = Address(0x049C7FABE0954923499FD0AFA1F2FBE44B5DA679)
    contract_3 = Address(0x04E9A8460199E670FFB592F93A2F74BDCB44B0BD)
    contract_4 = Address(0x65546B5AC39D0D9BA23994D776FF0678A66B1374)
    contract_5 = Address(0x721C813D049DC6FF41DBF256B5FC788E63BC6D70)
    contract_6 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )
    code_0 = Bytes(
        "60003561ffff54706005600c60003960056000f3600160015560005260006000831415603257601160116020036000f090505b600183141560485781601160116020036000f590505b806002556000811115605d576001820161ffff555b8060005260206000f3505050"  # noqa: E501
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5500000,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        nonce=0xFFFFFFFFFFFFFFFE,
        code=code_0,
        storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
    )
    pre[contract_1] = Account(
        nonce=0xFFFFFFFFFFFFFFFF,
        code=code_0,
        storage={0xFFFF: 0xFFFFFFFFFFFFFFFF},
    )
    pre[sender] = Account(balance=0x3B9ACA00)
    pre[contract_6] = Account(
        nonce=0xFFFFFFFFFFFFFFFE,
        code=Bytes(
            "60043560243560443560643561ffff545b838110156047576460016000f3600052600560056020036000f06000811115603b576001820161ffff555b505b61ffff5490506010565b508060005260008414156065576020600060206000856103e85a03f4505b600184141560805760206000602060006000866103e85a03f2505b6002841415609b5760206000602060006000866103e85a03f1505b60005180600155600081111560bd5760006000600060006000856103e85a03f1505b5050505050"  # noqa: E501
        ),
        storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
    )

    tx_data = [
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000fffffffffffffffe000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000fffffffffffffffe0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "917694f90000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000ffffffffffffffff000000000000000000000000000000000000000000000000ffffffffffffffff0000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [6, 7, 8, 9]},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
                contract_1: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={1: 0, 2: 0, 0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={
                        2: 0x49C7FABE0954923499FD0AFA1F2FBE44B5DA679,
                        0xFFFF: 0xFFFFFFFFFFFFFFFF,
                    },
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_1: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_2: Account(storage={1: 1}, code=Bytes("6001600155")),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={
                        1: 0x49C7FABE0954923499FD0AFA1F2FBE44B5DA679,
                        0xFFFF: 0xFFFFFFFFFFFFFFFF,
                    },
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
            },
        },
        {
            "indexes": {"data": 11},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
                contract_1: Account(
                    storage={2: 0, 0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={1: 0, 0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
            },
        },
        {
            "indexes": {"data": [0, 1, 2, 3]},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
                contract_1: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={
                        1: 0xD061B08A84EBC70FE797F9BD62F4269EF8274A13,
                        2: 0xD061B08A84EBC70FE797F9BD62F4269EF8274A13,
                        0xFFFF: 0xFFFFFFFFFFFFFFFF,
                    },
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                Address(0xD061B08A84EBC70FE797F9BD62F4269EF8274A13): Account(
                    storage={1: 1}, code=Bytes("6001600155")
                ),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={
                        2: 0x49C7FABE0954923499FD0AFA1F2FBE44B5DA679,
                        0xFFFF: 0xFFFFFFFFFFFFFFFF,
                    },
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_1: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_2: Account(storage={1: 1}, code=Bytes("6001600155")),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={
                        1: 0x49C7FABE0954923499FD0AFA1F2FBE44B5DA679,
                        0xFFFF: 0xFFFFFFFFFFFFFFFE,
                    },
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Homestead"],
            "result": {
                contract_0: Account(
                    storage={0xFFFF: 0xFFFFFFFFFFFFFFFE},
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
                contract_1: Account(
                    storage={2: 0, 0xFFFF: 0xFFFFFFFFFFFFFFFF},
                    nonce=0xFFFFFFFFFFFFFFFF,
                ),
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account.NONEXISTENT,
                sender: Account(nonce=1),
                contract_6: Account(
                    storage={1: 0, 0xFFFF: 0xFFFFFFFFFFFFFFFE},
                    nonce=0xFFFFFFFFFFFFFFFE,
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_6,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x42C1D80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
