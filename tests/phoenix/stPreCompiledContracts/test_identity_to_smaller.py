"""
Test identity_to_smaller.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts/identity_to_smallerFiller.json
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
        "src/GeneralStateTestsFiller/stPreCompiledContracts/identity_to_smallerFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_identity_to_smaller(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test identity_to_smaller."""
    contract_0 = Address(0xC305C901078781C232A2A521C2AF7980F8385EE9)
    sender = EOA(
        key=0x044852B2A670ADE5407E78FB2863C51DE9FCB96542A07186FE3AEDA6BB8A116D
    )

    env = Environment(
        fee_recipient=Address(0x3535353535353535353535353535353535353535),
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A761FE12, nonce=1)
    pre[contract_0] = Account(
        nonce=0x21,
        code=Bytes(
            "7f112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00600052601060106020600060006004620186a0f1503d60005500"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        gas_price=0xA,
        gas_limit=0x30D40,
    )
    post = {
        contract_0: Account(storage={0: 0x20}, balance=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
