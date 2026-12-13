"""
Test StaticcallForPrecompilesIssue683.

Ported from:
src/GeneralStateTestsFiller/stStaticFlagEnabled/StaticcallForPrecompilesIssue683Filler.yml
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
        "src/GeneralStateTestsFiller/stStaticFlagEnabled/StaticcallForPrecompilesIssue683Filler.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_staticcall_for_precompiles_issue683(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test StaticcallForPrecompilesIssue683."""
    contract_0 = Address(0xA000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xCAFE000000000000000000000000000000000001),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0x3E8,
        code=Bytes(
            "600080541515601d576001815580818283305afa15601b578081fd5b005b80818283600160025af15050"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0xF4240,
        value=0x64,
    )
    post = {
        contract_0: Account(storage={0: 1}, balance=0x44C),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
