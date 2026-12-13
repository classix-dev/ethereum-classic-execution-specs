"""
Test randomStatetest646.

Ported from:
src/GeneralStateTestsFiller/stRandom2/randomStatetest646Filler.json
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
    ["src/GeneralStateTestsFiller/stRandom2/randomStatetest646Filler.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Mystique")
@pytest.mark.pre_alloc_mutable
def test_random_statetest646(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test randomStatetest646."""
    contract_0 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xD94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x42FE8C95373EA1,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0x54465EF1C769628B)
    pre[contract_0] = Account(balance=0x33888D4CE6B934, nonce=7)
    pre[contract_1] = Account(
        balance=0xD61773F0C27B842F,
        nonce=0x1C,
        code=Bytes(
            "64ba8b878e0154689b908f27acb42e5269603972609834bf9a7e578e45609242172907dd75a92555656c5aa6e9248162013ffa6203864863446d325df0336d2c38cfa2f1cdf8cb623c0591987419"  # noqa: E501
        ),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Spiral"],
            "result": {
                sender: Account(storage={}, code=b"", nonce=1),
                Address(0xB1C0D37237A1F6BD6202AED4B5A7290DFCDA6591): Account(
                    storage={}, code=b"", nonce=1
                ),
                contract_0: Account(storage={}, code=b"", nonce=7),
                contract_1: Account(
                    storage={0x609834BF9A7E578E45609242172907DD75A925: 0x39},
                    nonce=0x1D,
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        data=Bytes(
            "785196fdcb5d7e54c4b381e68c7eaeae2735e5537830130057f554672e70a6b867385ea2714ea3185b854bf0b4f9617fb47e6afe9ed4ed68f94b50776420fa24010960ce6b65e2a1ebdce518181d6c69a678989d767fc3d28b6c524f52a87d05519cb32e38fbdc5f801f756922b90c0e2e5bc848bb9c6a5d08ee65470af4fbbeacf87a65c90dc57babd8cdc9819f898551925828bfd360e8a1f1616619d171c23004b0045424cc962e09d8a65d9fd94af9863d61eba97d76dc150e19d991ff1b5fd340dd4fd7e522a659ddf69bcbc729599667aa30536cd85576cc3477495dae10c85b56"  # noqa: E501
        ),
        gas_limit=0x584D31,
        value=0x5684B90A,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
