"""
Test CALLCODEEcrecoverV_prefixedf0.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEEcrecoverV_prefixedf0Filler.json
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
        "src/GeneralStateTestsFiller/stPreCompiledContracts2/CALLCODEEcrecoverV_prefixedf0Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(2), ids="d{}".format)
def test_callcode_ecrecover_v_prefixedf0(
    state_test: StateTestFiller, pre: Alloc, d: int
) -> None:
    """Test CALLCODEEcrecoverV_prefixedf0."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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
        balance=0x1312D00,
        code=Bytes(
            "7f18c547e4f7b0f325ad1e56f57e26c745b09a3e503d86e00e5255ff7f715d3d1c6000526000356020527f73b1693892219d736caba55bdb67216e485557ea6b6af75f37096c9aa6a5a75f6040527feeb940b1d03b21e36b0e47e79769f095fe2ab855bd91e3a38756b7d75a9c4549606052602060806080600060006001620493e0f260025560a060020a60805106600055600054321460015500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_data = [
        Bytes(
            "000000000000000000000000000000000000000000000000000000000000f01c"
        ),
        Bytes(
            "00000000000000000000000000000000f000000000000000000000000000001c"
        ),
    ]

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x37BA90,
        value=0x186A0,
    )
    post = {
        contract_0: Account(storage={0: 0, 1: 0, 2: 1}),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
