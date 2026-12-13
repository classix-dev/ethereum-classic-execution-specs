"""
Test CreateCollisionToEmpty.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/CreateCollisionToEmptyFiller.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stCreateTest/CreateCollisionToEmptyFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
@pytest.mark.parametrize("v", range(2), ids="v{}".format)
def test_create_collision_to_empty(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int, v: int
) -> None:
    """Test CreateCollisionToEmpty."""
    contract_0 = Address(0x0BF4C804E0579073BAF54EC4EC37CD04F3455C65)
    contract_1 = Address(0x1000000000000000000000000000000000000000)
    contract_2 = Address(0x13136008B64FF592819B2FA6D43F2835C452020E)
    contract_3 = Address(0x1A00000000000000000000000000000000000000)
    contract_4 = Address(0x2000000000000000000000000000000000000000)
    contract_5 = Address(0x3000000000000000000000000000000000000000)
    contract_6 = Address(0x4B86C4ED99B87F0F396BC0C76885453C343916ED)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )
    code_0 = Bytes("6460016001556000526005601b6000f060015500")

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(nonce=2)
    pre[contract_1] = Account(code=code_0)
    pre[contract_2] = EmptyAccount()
    pre[contract_3] = Account(
        code=Bytes("6000600060006000600060003562013880f100")
    )
    pre[contract_4] = Account(code=code_0)
    pre[contract_5] = Account(code=code_0)
    pre[contract_6] = Account(code=Bytes("1122334455"))
    pre[sender] = Account(balance=0xE8D4A51000)

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000003000000000000000000000000000000000000000"
        ),
    ]
    tx_gas = [0x927C0, 0xD2F0]
    tx_value = [0, 1]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(storage={}, nonce=0),
                contract_2: Account(storage={}, code=b"", nonce=0),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 0, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(
                    storage={1: 0x13136008B64FF592819B2FA6D43F2835C452020E},
                    nonce=1,
                ),
                contract_2: Account(storage={1: 1}, code=b"", nonce=1),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": [1, 2], "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}, code=b"", nonce=2),
                contract_4: Account(storage={1: 0}, nonce=0),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={}, code=b"", nonce=2),
                contract_4: Account(storage={1: 0}, nonce=0),
                sender: Account(nonce=1),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(storage={1: 0}, nonce=0),
                contract_6: Account(
                    storage={}, code=Bytes("1122334455"), nonce=0
                ),
                sender: Account(nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, g, v, fork)

    tx = Transaction(
        sender=sender,
        to=contract_3,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        value=tx_value[v],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
