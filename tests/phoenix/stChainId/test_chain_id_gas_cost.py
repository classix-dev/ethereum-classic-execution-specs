"""
Test chainIdGasCost.

Ported from:
src/GeneralStateTestsFiller/stChainId/chainIdGasCostFiller.json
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
    ["src/GeneralStateTestsFiller/stChainId/chainIdGasCostFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_chain_id_gas_cost(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test chainIdGasCost."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x2540BE400,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(code=Bytes("5a465a905090036002900360015500"))
    pre[sender] = Account(balance=0x3635C9ADC5DEA00000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x5F5E100,
    )
    post = {
        contract_0: Account(storage={1: 2}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
