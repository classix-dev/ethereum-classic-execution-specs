"""
Test SuicideToNotExistingContract.

Ported from:
src/GeneralStateTestsFiller/stEIP150Specific/SuicideToNotExistingContractFiller.json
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
        "src/GeneralStateTestsFiller/stEIP150Specific/SuicideToNotExistingContractFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_suicide_to_not_existing_contract(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test SuicideToNotExistingContract."""
    contract_0 = Address(0x1000000000000000000000000000000000000116)
    contract_1 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes("732000000000000000000000000000000000000115ff00")
    )
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_1] = Account(
        code=Bytes(
            "5a6000526000600060006000600073100000000000000000000000000000000000011661ea60f1505a6000510360015500"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x927C0,
    )
    post = {
        contract_0: Account.NONEXISTENT,
        contract_1: Account(storage={1: 0x1669}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
