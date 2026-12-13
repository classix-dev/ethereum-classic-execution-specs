"""
Test touchAndGo.

Ported from:
src/GeneralStateTestsFiller/stCallCodes/touchAndGoFiller.yml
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
    ["src/GeneralStateTestsFiller/stCallCodes/touchAndGoFiller.yml"]
)
@pytest.mark.valid_from("Atlantis")
@pytest.mark.state_test_only
@pytest.mark.pre_alloc_mutable
def test_touch_and_go(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test touchAndGo."""
    contract_0 = Address(0x00000000000000000000000000000000000E4971)
    contract_1 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=sender,
        difficulty=1,
        gas_limit=0xF4240,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = EmptyAccount()
    pre[contract_1] = Account(
        code=Bytes("60006000600060006000620e49716000f150")
    )
    pre[sender] = Account(balance=0x5AF3107A4000)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0x64,
        gas_limit=0x15F90,
    )
    post = {
        contract_0: Account.NONEXISTENT,
        contract_1: Account(balance=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
