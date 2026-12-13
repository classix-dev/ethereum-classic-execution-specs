"""
Callcode inside create/create2 contract init to existing contract.

Ported from:
src/GeneralStateTestsFiller/stCallCodes/callcodeInInitcodeToExistingContractWithValueTransferFiller.json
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
        "src/GeneralStateTestsFiller/stCallCodes/callcodeInInitcodeToExistingContractWithValueTransferFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_callcode_in_initcode_to_existing_contract_with_value_transfer(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Callcode inside create/create2 contract init to existing contract."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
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
        balance=0x2710,
        code=Bytes(
            "7f6040600060406000600573945304eb96065b2a98b57a48a06ae28d285a71b5626000527f0186a0f260005500000000000000000000000000000000000000000000000000602052604060006005f000"  # noqa: E501
        ),
    )
    pre[Address(0x945304EB96065B2A98B57A48A06AE28D285A71B5)] = Account(
        code=Bytes("600160025500")
    )
    pre[sender] = Account(balance=0x2386F26FC10000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x6E9D9,
    )
    post = {
        Address(0x13136008B64FF592819B2FA6D43F2835C452020E): Account(
            storage={0: 1, 2: 1}, balance=5
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
