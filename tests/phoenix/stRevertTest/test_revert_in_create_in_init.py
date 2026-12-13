"""
Test RevertInCreateInInit.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertInCreateInInitFiller.json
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
        "src/GeneralStateTestsFiller/stRevertTest/RevertInCreateInInitFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_revert_in_create_in_init(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test RevertInCreateInInit."""
    contract_0 = Address(0x6295EE1B4F6DD65047762F924ECD367C17EABF8F)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xA00000000,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(storage={0: 1})
    pre[sender] = Account(balance=0x6400000000)

    tx = Transaction(
        sender=sender,
        to=None,
        gas_price=0xA,
        data=Bytes(
            "3050600d80602460003960006000f0503d6000556020600060003e6000516001550000fe6211223360005260206000fd00"  # noqa: E501
        ),
        gas_limit=0x9FD800001,
    )
    post = {
        contract_0: Account(storage={0: 0x20, 1: 0x112233}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
