"""
Test Call50000_ecrec.

Ported from:
src/GeneralStateTestsFiller/stQuadraticComplexityTest/Call50000_ecrecFiller.json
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

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stQuadraticComplexityTest/Call50000_ecrecFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_call50000_ecrec(
    state_test: StateTestFiller, pre: Alloc, g: int
) -> None:
    """Test Call50000_ecrec."""
    contract_0 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )
    code_0 = Bytes(
        "5b61c3506080511015602c576000600061c3506000600160016101f4f16000556001608051016080526000565b60805160015500"  # noqa: E501
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0xB2D05E00,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[contract_0] = Account(
        balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF, code=code_0
    )

    tx_gas = [0x249F0, 0xEE6B280]

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=tx_gas[g],
        value=0xA,
    )
    post = {
        sender: Account(storage={}, code=b"", nonce=1),
        contract_0: Account(storage={}, code=code_0, nonce=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
