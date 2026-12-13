"""
Test static_Call50000_ecrec.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_Call50000_ecrecFiller.json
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
        "src/GeneralStateTestsFiller/stStaticCall/static_Call50000_ecrecFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_static_call50000_ecrec(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test static_Call50000_ecrec."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    contract_1 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x5A995C0,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes("6000600060006000346000355af1600055600160015500")
    )
    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[contract_1] = Account(
        balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF,
        code=Bytes(
            "5b61c3506080511015602a576000600061c350600060016101f4fa6000556001608051016080526000565b60805160015500"  # noqa: E501
        ),
    )
    pre[Address(0xCCCF5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF,
        code=Bytes(
            "5b61c3506080511015602a576000600061c350600060016101f4fa6000526001608051016080526000565b60805160205200"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "000000000000000000000000bbbf5374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
        Bytes(
            "000000000000000000000000cccf5374fce5edbc8e2a8697c15331677e6ebf0b"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 1}),
                sender: Account(storage={}, nonce=1),
                contract_1: Account(storage={}, nonce=0),
            },
        },
        {
            "indexes": {"data": 0},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1}),
                sender: Account(storage={}, nonce=1),
                contract_1: Account(storage={1: 0xC350}, nonce=0),
            },
        },
        {
            "indexes": {"data": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1, 1: 1}),
                sender: Account(storage={}, code=b"", nonce=1),
                contract_1: Account(storage={}, nonce=0),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x5A1F4A0,
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
