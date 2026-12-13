"""
Test ExtCodeCopyTests.

Ported from:
src/GeneralStateTestsFiller/stCodeCopyTest/ExtCodeCopyTestsFiller.json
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

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stCodeCopyTest/ExtCodeCopyTestsFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_copy_tests(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test ExtCodeCopyTests."""
    contract_0 = Address(0xAAAF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_1 = Address(0xCCCF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_2 = Address(0xDDDF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x7FFFFFFFFFFFFFFF,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[contract_0] = Account(
        balance=0x1B58,
        code=Bytes(
            "6002600a600173bbbf5374fce5edbc8e2a8697c15331677e6ebf0b3c6000516002556002600a600173cccf5374fce5edbc8e2a8697c15331677e6ebf0b3c6000516003556002600a600173dddf5374fce5edbc8e2a8697c15331677e6ebf0b3c6000516004556002600a600173eeef5374fce5edbc8e2a8697c15331677e6ebf0b3c60005160055560c8600a600173eeef5374fce5edbc8e2a8697c15331677e6ebf0b3c60005160065500"  # noqa: E501
        ),
    )
    pre[contract_1] = EmptyAccount()
    pre[contract_2] = Account(nonce=1)
    pre[Address(0xEEEF5374FCE5EDBC8E2A8697C15331677E6EBF0B)] = Account(
        nonce=1,
        code=Bytes(
            "1122334455667788991011121314151617181920212223242526272829303132"
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
    )
    post = {
        contract_0: Account(
            storage={
                2: 0,  # noqa: E501
                3: 0,  # noqa: E501
                4: 0,  # noqa: E501
                5: 0x11120000000000000000000000000000000000000000000000000000000000,  # noqa: E501
                6: 0x11121314151617181920212223242526272829303132000000000000000000,  # noqa: E501
            },
        ),
        Address(
            0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B
        ): Account.NONEXISTENT,
        contract_1: Account(balance=0),
        contract_2: Account(nonce=1),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
