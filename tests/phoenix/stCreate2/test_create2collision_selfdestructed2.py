"""
Test create2collisionSelfdestructed2.

Ported from:
src/GeneralStateTestsFiller/stCreate2/create2collisionSelfdestructed2Filler.json
"""  # noqa: E501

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
        "src/GeneralStateTestsFiller/stCreate2/create2collisionSelfdestructed2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_create2collision_selfdestructed2(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test create2collisionSelfdestructed2."""
    contract_0 = Address(0x0000000000000000000000000000000000000010)
    contract_1 = Address(0xCFF64F4C5DF8F436C4F2C1AF4B2E3F9E3004C779)
    contract_2 = Address(0xFCE41D047B4A1D4450382DCC29EC7E5FEDC5F9A3)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(balance=1, nonce=1, code=Bytes("6010ff"))
    pre[contract_2] = Account(balance=1, code=Bytes("6010ff00"))

    tx_data = [
        Bytes(
            "6000600060006000600073fce41d047b4a1d4450382dcc29ec7e5fedc5f9a361c350f1506b620102036000526003601df36000526000600c60146000f500"  # noqa: E501
        ),
        Bytes(
            "6000600060006000600073cff64f4c5df8f436c4f2c1af4b2e3f9e3004c77961c350f1506b626010ff6000526003601df36000526000600c60146000f500"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                sender: Account(nonce=1),
                contract_2: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                sender: Account(nonce=1),
                contract_1: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
