"""
Test Create2OOGFromCallRefunds.

Ported from:
src/GeneralStateTestsFiller/stCreate2/Create2OOGFromCallRefundsFiller.yml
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
        "src/GeneralStateTestsFiller/stCreate2/Create2OOGFromCallRefundsFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Mystique")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(24), ids="d{}".format)
def test_create2_oog_from_call_refunds(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test Create2OOGFromCallRefunds."""
    contract_0 = Address(0x00000000000000000000000000000000000C0DED)
    contract_1 = Address(0xAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA)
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
    pre[contract_1] = Account(
        nonce=1,
        code=Bytes(
            "600435803b8060006000843c60008160006000f56000811415601d57fe5b505050"  # noqa: E501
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
            "indexes": {"data": 0},
            "network": [">=Mystique"],
            "result": {
                sender: Account(nonce=2),
                Address(0xFD42CDB16E045D07D42D33997F2AF230BED60C2E): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
            },
        },
        {
            "indexes": {"data": 3},
            "network": [">=Mystique"],
            "result": {
                Address(0x1E647A11C18B7C6A917EBB06F193AB0815006CB1): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Mystique"],
            "result": {
                Address(0x87D438AF054F0F314DC2CC5DF43E59E4EFB96797): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Mystique"],
            "result": {
                Address(0x541104D83926C62C7D40F8E6C9F4F58BD234A6D6): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [1, 2, 4, 5, 7, 8, 10, 11]},
            "network": [">=Mystique"],
            "result": {
                Address(
                    0x0566DC8DABC80FAD3ED9AB2B4309EBFD98894F44
                ): Account.NONEXISTENT,
                Address(
                    0x4D80F1150EE236ADFAAB47C70DF90E757CEF1141
                ): Account.NONEXISTENT,
                Address(
                    0x55305CC46BDAF1E755A05A771D55CFEC3FEDEF90
                ): Account.NONEXISTENT,
                Address(
                    0x6175BA9976476425B1CDA8E1DA479768FB429542
                ): Account.NONEXISTENT,
                Address(
                    0x66E1CC2616A273450621C8CC5E91D8CFD92494FA
                ): Account.NONEXISTENT,
                Address(
                    0x8DFF0E448F1E078E9B8A7FCF0BF6C291F167AAEF
                ): Account.NONEXISTENT,
                Address(
                    0x95E88628C53B5C0E40FF6DE65A3CF8CDC3B477F7
                ): Account.NONEXISTENT,
                Address(
                    0xA2C4270800A5DBEEA48464E5F2420EFB1747725A
                ): Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Mystique<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                Address(0x4AEB704BD2B54134F2581289A1FEEF2293A82722): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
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
                Address(
                    0x1F5D187BB3A48DBB2C011D0A6E731AC8131799AD
                ): Account.NONEXISTENT,
                Address(
                    0x8F6E6C741AC95C1A9109850EA1A3FFC722DC3BF8
                ): Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Mystique"],
            "result": {
                Address(0x992A5D57DE6EA3F41123F1C5122134AF42A5A9A2): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=1
                ),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [16, 17]},
            "network": [">=Mystique"],
            "result": {
                Address(
                    0x3399C78929EAB89C673A8986FF7CA9CCC49DB454
                ): Account.NONEXISTENT,
                Address(
                    0x74B39291DFC237C0D42FD15457754778F51C6DE8
                ): Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
            },
        },
        {
            "indexes": {"data": 18},
            "network": [">=Mystique"],
            "result": {
                sender: Account(nonce=2),
                Address(0xB3B5057F90960160E8AFB38B3927CE3CE7CEF083): Account(
                    storage={}, code=Bytes("00"), nonce=1
                ),
                Address(0xC492892E1B0C8836F0710F90BF904800DA4EDA8D): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=2
                ),
            },
        },
        {
            "indexes": {"data": [19, 20]},
            "network": [">=Mystique"],
            "result": {
                Address(
                    0x2CA788D22E21134AB1909266ED3B6C352E2A07CB
                ): Account.NONEXISTENT,
                Address(
                    0x398426E736801FE712DF1EF078A3B6CA3C6F063B
                ): Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
                Address(
                    0xB520686759CED3BC9D8898E02EE41623032FF47F
                ): Account.NONEXISTENT,
                Address(
                    0xF922B2F70110C83F8EC7DF512B41BAC5627E8E59
                ): Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 21},
            "network": [">=Mystique"],
            "result": {
                Address(0x0E28A457CE23A016AADFEBC169152BC2060E289B): Account(
                    storage={0: 1}, code=Bytes("00"), nonce=2
                ),
                Address(0x47D97457052A23BE8E201B703D3CB13C25F0F972): Account(
                    storage={}, code=Bytes("00"), nonce=1
                ),
                sender: Account(nonce=2),
            },
        },
        {
            "indexes": {"data": [22, 23]},
            "network": [">=Mystique"],
            "result": {
                Address(
                    0x2D556BDBCC37C7A021879A21ABE25D1850D4FD36
                ): Account.NONEXISTENT,
                sender: Account(balance=0, nonce=2),
                Address(
                    0xA99DA4EA490335C986D52B0CC9E3F78B286AC5FC
                ): Account.NONEXISTENT,
                Address(
                    0xB4AB8AB0D363765586925E35C715E342E4AE3C63
                ): Account.NONEXISTENT,
                Address(
                    0xDD2C53BFCAF5C1D698A2B21C0908F15F7FBFD635
                ): Account.NONEXISTENT,
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_1,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
