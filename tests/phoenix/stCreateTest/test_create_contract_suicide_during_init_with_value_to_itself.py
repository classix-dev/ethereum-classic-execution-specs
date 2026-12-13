"""
Test CREATE_ContractSuicideDuringInit_WithValueToItself.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/CREATE_ContractSuicideDuringInit_WithValueToItselfFiller.json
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
        "src/GeneralStateTestsFiller/stCreateTest/CREATE_ContractSuicideDuringInit_WithValueToItselfFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_create_contract_suicide_during_init_with_value_to_itself(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test CREATE_ContractSuicideDuringInit_WithValueToItself."""
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
    contract_0 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0x5AF3107A4000)
    pre[contract_0] = Account(code=Bytes("600c60015500"))

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=Bytes(
            "6000600060006000600073c94f5374fce5edbc8e2a8697c15331677e6ebf0b61ea60f1506d64600c6000556000526005601bf360005230ff00"  # noqa: E501
        ),
        gas_limit=0x249F0,
        value=0xA,
    )
    post = {
        Address(
            0x1A3E089E89A1D995552B4005C40CD5C8832B929B
        ): Account.NONEXISTENT,
        Address(
            0x6295EE1B4F6DD65047762F924ECD367C17EABF8F
        ): Account.NONEXISTENT,
        contract_0: Account(storage={1: 0xC}, balance=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
