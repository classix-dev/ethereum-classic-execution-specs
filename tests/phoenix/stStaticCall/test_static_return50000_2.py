"""
Test static_Return50000_2.

Ported from:
src/GeneralStateTestsFiller/stStaticCall/static_Return50000_2Filler.json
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
    [
        "src/GeneralStateTestsFiller/stStaticCall/static_Return50000_2Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_static_return50000_2(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test static_Return50000_2."""
    contract_0 = Address(0x10BF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x551D8D0,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xFFFFFFFFFFFFF,
        code=Bytes(
            "6000600060006000600073bbbf5374fce5edbc8e2a8697c15331677e6ebf0b5af1600055600160015500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[Address(0xAAAF5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        balance=0xFFFFFFFFFFFFF, code=Bytes("61c34f356000526001600051f300")
    )
    pre[contract_1] = Account(
        balance=0xFFFFFFFFFFFFF,
        code=Bytes(
            "5b61c3506080511015603d576000600061c350600073aaaf5374fce5edbc8e2a8697c15331677e6ebf0b61061cfa6000556001608051016080526000565b60805160015500"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x5429690,
        value=0xA,
    )
    post = {
        contract_0: Account(storage={0: 1, 1: 1}, nonce=0),
        contract_1: Account(
            storage={0: 1, 1: 0xC350}, balance=0xFFFFFFFFFFFFF, nonce=0
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
