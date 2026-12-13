"""
Test evmBytecode.

Ported from:
src/GeneralStateTestsFiller/stBugs/evmBytecodeFiller.json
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
    ["src/GeneralStateTestsFiller/stBugs/evmBytecodeFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_evm_bytecode(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test evmBytecode."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x1000000000000000000000000000000000000000),
        difficulty=0x20000,
        gas_limit=0x54A60A4202E088,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0x38BEEC8FEECA2598)
    pre[contract_0] = Account(
        nonce=0x3F, code=Bytes("67ffffffffffffffff600160006000fb")
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x1D4C0,
    )
    post = {
        sender: Account(nonce=1),
        contract_0: Account(storage={1: 0}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
