"""
Test randomStatetest423.

Ported from:
src/GeneralStateTestsFiller/stRandom2/randomStatetest423Filler.json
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

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stRandom2/randomStatetest423Filler.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_random_statetest423(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test randomStatetest423."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    coinbase = Address(0x945304EB96065B2A98B57A48A06AE28D285A71B5)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0x7FFFFFFFFFFFFFFF,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "407f000000000000000000000000000000000000000000000000000000000000c3507f00000000000000000000000100000000000000000000000000000000000000007fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f000000000000000000000000000000000000000000000000000000000000c350057ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffe7f000000000000000000000000000000000000000000000000000000000000000085f98f3c3c9d0345f2155a9a7d0b131555"  # noqa: E501
        ),
    )
    pre[coinbase] = Account(
        balance=0x2E, code=Bytes("6000355415600957005b60203560003555")
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=Bytes(
            "407f000000000000000000000000000000000000000000000000000000000000c3507f00000000000000000000000100000000000000000000000000000000000000007fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f000000000000000000000000000000000000000000000000000000000000c350057ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffe7f000000000000000000000000000000000000000000000000000000000000000085f98f3c3c9d0345f2155a9a7d0b1315"  # noqa: E501
        ),
        gas_limit=0x6E4EC4A9,
        value=0x75133DB,
    )
    post = {
        contract_0: Account(storage={}, nonce=0),
        coinbase: Account(storage={}, nonce=0),
        sender: Account(storage={}, code=b"", nonce=1),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
