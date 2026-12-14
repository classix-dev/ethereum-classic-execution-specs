"""
Test create2collisionSelfdestructed.

Ported from:
src/GeneralStateTestsFiller/stCreate2/create2collisionSelfdestructedFiller.json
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
        "src/GeneralStateTestsFiller/stCreate2/create2collisionSelfdestructedFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
def test_create2collision_selfdestructed(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test create2collisionSelfdestructed."""
    contract_0 = Address(0x0000000000000000000000000000000000000010)
    contract_1 = Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F)
    contract_2 = Address(0xAF3ECBA2FE09A4F6C19F16A9D119E44E08C2DA01)
    contract_3 = Address(0xE2B35478FDD26477CC576DD906E6277761246A3C)
    contract_4 = Address(0xEC2C6832D00680ECE8FF9254F81FDAB0A5A2AC50)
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
    pre[contract_2] = Account(balance=1, code=Bytes("6010ff00"))
    pre[contract_3] = Account(balance=1, code=Bytes("6010ff00"))
    pre[contract_4] = Account(balance=1, code=Bytes("6010ff00"))

    tx_data = [
        Bytes(
            "6000600060006000600073e2b35478fdd26477cc576dd906e6277761246a3c61c350f1506000600060006000f500"  # noqa: E501
        ),
        Bytes(
            "6000600060006000600073af3ecba2fe09a4f6c19f16a9d119e44e08c2da0161c350f15064600160015560005260006005601b6000f500"  # noqa: E501
        ),
        Bytes(
            "6000600060006000600073ec2c6832d00680ece8ff9254f81fdab0a5a2ac5061c350f1506d6460016001556000526005601bf36000526000600e60126000f500"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(storage={0: 0}, balance=1, nonce=2),
                sender: Account(nonce=1),
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(storage={0: 0}, balance=1, nonce=2),
                sender: Account(nonce=1),
                contract_2: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": 2},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account(balance=1),
                contract_1: Account(storage={0: 0}, balance=1, nonce=2),
                sender: Account(nonce=1),
                contract_4: Account.NONEXISTENT,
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
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
