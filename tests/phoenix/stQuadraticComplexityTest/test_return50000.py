"""
Test Return50000.

Ported from:
src/GeneralStateTestsFiller/stQuadraticComplexityTest/Return50000Filler.json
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
        "src/GeneralStateTestsFiller/stQuadraticComplexityTest/Return50000Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_return50000(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Test Return50000."""
    contract_0 = Address(0xAAAF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )
    code_0 = Bytes(
        "5b61c3506080511015603f576000600061c3506000600073aaaf5374fce5edbc8e2a8697c15331677e6ebf0b61061cf16000556001608051016080526000565b60805160015500"  # noqa: E501
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x20E02D040,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[contract_0] = Account(
        balance=0xFFFFFFFFFFFFF, code=Bytes("600161c34f35f300")
    )
    pre[contract_1] = Account(balance=0xFFFFFFFFFFFFF, code=code_0)

    tx_gas = [0x249F0, 0xEE6B280]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix"],
            "result": {
                sender: Account(storage={}, code=b"", nonce=1),
                contract_0: Account(
                    storage={}, code=Bytes("600161c34f35f300"), nonce=0
                ),
                contract_1: Account(storage={0: 1, 1: 0xC350}, nonce=0),
            },
        },
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                sender: Account(storage={}, code=b"", nonce=1),
                contract_0: Account(
                    storage={}, code=Bytes("600161c34f35f300"), nonce=0
                ),
                contract_1: Account(storage={}, code=code_0, nonce=0),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=tx_gas[g],
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
