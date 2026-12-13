"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stEIP2930/coinbaseT01Filler.yml
"""

import pytest
from execution_testing import (
    EOA,
    AccessList,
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
    ["src/GeneralStateTestsFiller/stEIP2930/coinbaseT01Filler.yml"]
)
@pytest.mark.valid_from("Magneto")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(3), ids="d{}".format)
def test_coinbase_t01(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    coinbase = Address(0x000000000000000000000000000000000000BA5E)
    contract_0 = Address(0x000000000000000000000000000000000000C0DE)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0xFF112233445566,
        number=1,
        timestamp=0x3E8,
    )

    pre[coinbase] = Account(nonce=1)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        nonce=1,
        code=Bytes(
            "5a6000526000600060006000620f424061ba5e5af1505a60205260216020516000510303600055"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
    ]
    tx_access_lists: list[list[AccessList] | None] = [
        None,
        [AccessList(address=coinbase, storage_keys=[])],
        [
            AccessList(
                address=Address(0x000000000000000000000000000000000000BA5A),
                storage_keys=[],
            )
        ],
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 1},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x1A90}),
            },
        },
        {
            "indexes": {"data": [0, 2]},
            "network": [">=Magneto<Spiral"],
            "result": {
                contract_0: Account(storage={0: 0x2454}),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        access_list=tx_access_lists[d],
        gas_price=0x3E8,
        data=tx_data[d],
        gas_limit=0x2625A00,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
