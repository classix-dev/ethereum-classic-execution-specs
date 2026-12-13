"""
EXTCODEHASH of an account during a DELEGATECALL.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDELEGATECALLFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDELEGATECALLFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_delegatecall(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """EXTCODEHASH of an account during a DELEGATECALL."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "602060006000600073deadbeef00000000000000000000000000000000620249f0f4506020600060003e600051600055602060006000600073aeadbeef00000000000000000000000000000000620249f0f4506020600060003e60005160015500"  # noqa: E501
        ),
        storage={0: 0xDEADBEEF},
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[Address(0xAEADBEEF00000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73deadbeef000000000000000000000000000000013b60005260206000f300"
        ),
        storage={0: 0xDEADBEEF},
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73deadbeef000000000000000000000000000000013f60005260206000f300"
        ),
        storage={0: 0xDEADBEEF},
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000001)] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("1234")
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        contract_0: Account(
            storage={
                0: 0x56570DE287D73CD1CB6092BB8FDEE6173974955FDEF345AE579EE9F475EA7432,  # noqa: E501
                1: 2,  # noqa: E501
            },
            balance=0xDE0B6B3A7640001,
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
