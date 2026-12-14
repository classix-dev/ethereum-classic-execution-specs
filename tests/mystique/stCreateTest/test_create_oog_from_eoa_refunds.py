"""
Test CreateOOGFromEOARefunds.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/CreateOOGFromEOARefundsFiller.yml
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
        "src/GeneralStateTestsFiller/stCreateTest/CreateOOGFromEOARefundsFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(24), ids="d{}".format)
def test_create_oog_from_eoa_refunds(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test CreateOOGFromEOARefunds."""
    contract_0 = Address(0x00000000000000000000000000000000000C0DED)
    contract_1 = Address(0x1EEB9CA3824A07C140FC01AA562A3A896F44E790)
    contract_2 = Address(0xE3476106159F87477AD639E3DDCBB6B240EFE459)
    contract_3 = Address(0xEC0E71AD0A90FFE1909D27DAC207F7680ABBA42D)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x100000000,
        number=1,
        timestamp=0x3E8,
    )

    pre[Address(0x00000000000000000000000000000000000C0DE0)] = Account(
        nonce=1,
        code=Bytes(
            "60ff60005260206000a060fa60206000a160fb60fa60206000a260fc60fb60fa60206000a360fd60fc60fb60fa60206000a4"  # noqa: E501
        ),
        storage={1: 1},
    )
    pre[Address(0x00000000000000000000000000000000000C0DE1)] = Account(
        nonce=1, code=Bytes("6001600055600060005560016000f3")
    )
    pre[Address(0x00000000000000000000000000000000000C0DEA)] = Account(
        nonce=1, code=Bytes("6000600155"), storage={1: 1}
    )
    pre[contract_0] = Account(nonce=1, code=Bytes("32ff"), storage={1: 1})
    pre[sender] = Account(balance=0x3D0900, nonce=1)

    tx_data = [
        Bytes("60016000556001600155600060015560016000f3"),
        Bytes("6001600055600160015560006001556113886000f3"),
        Bytes("600160005560016001556000600155fe"),
        Bytes("600160005560006000600060006000620c0dea5af15060016000f3"),
        Bytes("600160005560006000600060006000620c0dea5af1506113886000f3"),
        Bytes("600160005560006000600060006000620c0dea5af150fe"),
        Bytes("600160005560016001556000600060006000620c0dea5af45060016000f3"),
        Bytes(
            "600160005560016001556000600060006000620c0dea5af4506113886000f3"
        ),
        Bytes("600160005560016001556000600060006000620c0dea5af450fe"),
        Bytes(
            "6001600055600160015560006000600060006000620c0dea5af25060016000f3"
        ),
        Bytes(
            "6001600055600160015560006000600060006000620c0dea5af2506113886000f3"  # noqa: E501
        ),
        Bytes("6001600055600160015560006000600060006000620c0dea5af250fe"),
        Bytes("600160005560006000600060006000620c0ded5af15060016000f3"),
        Bytes("600160005560006000600060006000620c0ded5af1506113886000f3"),
        Bytes("600160005560006000600060006000620c0ded5af150fe"),
        Bytes("600160005560006000600060006000620c0de05af15060016000f3"),
        Bytes("600160005560006000600060006000620c0de05af1506113886000f3"),
        Bytes("600160005560006000600060006000620c0de05af150fe"),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f050600160018201f35050"  # noqa: E501
        ),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f05061138860018201f35050"  # noqa: E501
        ),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f050fe5050"  # noqa: E501
        ),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f550600160018201f35050"  # noqa: E501
        ),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f55061138860018201f35050"  # noqa: E501
        ),
        Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f550fe5050"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 3, 6, 9]},
            "network": [">=Mystique"],
            "result": {
                sender: Account(nonce=2),
                contract_3: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
            },
        },
        {
            "indexes": {"data": [1, 2, 4, 5, 7, 8, 10, 11]},
            "network": [">=Mystique"],
            "result": {
                sender: Account(balance=0, nonce=2),
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                sender: Account(nonce=2),
                contract_3: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
            },
        },
        {
            "indexes": {"data": [13, 14]},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={1: 1}, code=Bytes("32ff"), nonce=1
                ),
                sender: Account(balance=0, nonce=2),
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Mystique"],
            "result": {
                sender: Account(nonce=2),
                contract_3: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
            },
        },
        {
            "indexes": {"data": [16, 17]},
            "network": [">=Mystique"],
            "result": {
                sender: Account(balance=0, nonce=2),
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 18},
            "network": [">=Mystique"],
            "result": {
                sender: Account(nonce=2),
                contract_2: Account(storage={}, code=Bytes("00"), nonce=1),
                contract_3: Account(storage={0: 1}, code=Bytes("00"), nonce=2),
            },
        },
        {
            "indexes": {"data": [19, 20]},
            "network": [">=Mystique"],
            "result": {
                sender: Account(balance=0, nonce=2),
                contract_2: Account.NONEXISTENT,
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 21},
            "network": [">=Mystique"],
            "result": {
                contract_1: Account(storage={}, code=Bytes("00"), nonce=1),
                sender: Account(nonce=2),
                contract_3: Account(storage={0: 1}, code=Bytes("00"), nonce=2),
            },
        },
        {
            "indexes": {"data": [22, 23]},
            "network": [">=Mystique"],
            "result": {
                contract_1: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
                contract_3: Account.NONEXISTENT,
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=None,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
