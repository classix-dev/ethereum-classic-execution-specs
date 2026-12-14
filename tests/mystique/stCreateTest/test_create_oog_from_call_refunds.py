"""
Test CreateOOGFromCallRefunds.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/CreateOOGFromCallRefundsFiller.yml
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
        "src/GeneralStateTestsFiller/stCreateTest/CreateOOGFromCallRefundsFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(24), ids="d{}".format)
def test_create_oog_from_call_refunds(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test CreateOOGFromCallRefunds."""
    contract_0 = Address(0x00000000000000000000000000000000000C0DED)
    contract_1 = Address(0x06019547B6E360ABDAFEADE158A9667CC6106C17)
    contract_2 = Address(0x4501F8FA1E67827EBFB1F6D5510C606871C5A599)
    contract_3 = Address(0x522C2E1C5DA65010908EF9929E327FE8B6CC86DA)
    contract_4 = Address(0xAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA)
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

    pre[Address(0x000000000000000000000000000000000000001A)] = Account(
        code=Bytes("60016000556001600155600060015560016000f3")
    )
    pre[Address(0x000000000000000000000000000000000000001B)] = Account(
        code=Bytes("6001600055600160015560006001556113886000f3")
    )
    pre[Address(0x000000000000000000000000000000000000001C)] = Account(
        code=Bytes("600160005560016001556000600155fe")
    )
    pre[Address(0x000000000000000000000000000000000000002A)] = Account(
        code=Bytes("600160005560006000600060006000620c0dea5af15060016000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000002B)] = Account(
        code=Bytes("600160005560006000600060006000620c0dea5af1506113886000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000002C)] = Account(
        code=Bytes("600160005560006000600060006000620c0dea5af150fe")
    )
    pre[Address(0x000000000000000000000000000000000000003A)] = Account(
        code=Bytes(
            "600160005560016001556000600060006000620c0dea5af45060016000f3"
        ),
    )
    pre[Address(0x000000000000000000000000000000000000003B)] = Account(
        code=Bytes(
            "600160005560016001556000600060006000620c0dea5af4506113886000f3"
        ),
    )
    pre[Address(0x000000000000000000000000000000000000003C)] = Account(
        code=Bytes("600160005560016001556000600060006000620c0dea5af450fe"),
    )
    pre[Address(0x000000000000000000000000000000000000004A)] = Account(
        code=Bytes(
            "6001600055600160015560006000600060006000620c0dea5af25060016000f3"
        ),
    )
    pre[Address(0x000000000000000000000000000000000000004B)] = Account(
        code=Bytes(
            "6001600055600160015560006000600060006000620c0dea5af2506113886000f3"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000004C)] = Account(
        code=Bytes("6001600055600160015560006000600060006000620c0dea5af250fe"),
    )
    pre[Address(0x000000000000000000000000000000000000005A)] = Account(
        code=Bytes("600160005560006000600060006000620c0ded5af15060016000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000005B)] = Account(
        code=Bytes("600160005560006000600060006000620c0ded5af1506113886000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000005C)] = Account(
        code=Bytes("600160005560006000600060006000620c0ded5af150fe")
    )
    pre[Address(0x000000000000000000000000000000000000006A)] = Account(
        code=Bytes("600160005560006000600060006000620c0de05af15060016000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000006B)] = Account(
        code=Bytes("600160005560006000600060006000620c0de05af1506113886000f3"),
    )
    pre[Address(0x000000000000000000000000000000000000006C)] = Account(
        code=Bytes("600160005560006000600060006000620c0de05af150fe")
    )
    pre[Address(0x000000000000000000000000000000000000007A)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f050600160018201f35050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000007B)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f05061138860018201f35050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000007C)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c8060006000f050fe5050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000008A)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f550600160018201f35050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000008B)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f55061138860018201f35050"  # noqa: E501
        ),
    )
    pre[Address(0x000000000000000000000000000000000000008C)] = Account(
        code=Bytes(
            "600160005560016001556000600155620c0de1803b8060006000843c60008160006000f550fe5050"  # noqa: E501
        ),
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
    pre[contract_4] = Account(
        nonce=1,
        code=Bytes(
            "600435803b8060006000843c8060006000f06000811415601b57fe5b505050"
        ),
    )

    tx_data = [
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
            "693c6139000000000000000000000000000000000000000000000000000000000000002a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000002b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000002c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000004a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000004b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000004c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000005a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000005b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000005c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000006a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000006b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000006c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000007a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000007b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000007c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000008a"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000008b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000008c"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 3, 6, 9]},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [1, 2, 4, 5, 7, 8, 10, 11]},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_2: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [13, 14]},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(
                    storage={1: 1}, code=Bytes("32ff"), nonce=1
                ),
                contract_2: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account(storage={0: 1}, code=Bytes("00"), nonce=1),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [16, 17]},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 18},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account(storage={0: 1}, code=Bytes("00"), nonce=2),
                contract_3: Account(storage={}, code=Bytes("00"), nonce=1),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [19, 20]},
            "network": [">=Mystique"],
            "result": {
                contract_2: Account.NONEXISTENT,
                contract_3: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 21},
            "network": [">=Mystique"],
            "result": {
                contract_1: Account(storage={}, code=Bytes("00"), nonce=1),
                contract_2: Account(storage={0: 1}, code=Bytes("00"), nonce=2),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [22, 23]},
            "network": [">=Mystique"],
            "result": {
                contract_1: Account.NONEXISTENT,
                contract_2: Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_4,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
