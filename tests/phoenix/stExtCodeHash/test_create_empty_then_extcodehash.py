"""
Https://github.com/ethereum/tests/issues/652.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/createEmptyThenExtcodehashFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/createEmptyThenExtcodehashFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_create_empty_then_extcodehash(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Https://github.com/ethereum/tests/issues/652."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xB00000000,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "6000600980605660003960006000f5600055730826562ac9373818f7a055166f7b0cc87485f05d3f600155600980605f60003960006000f0600255737c5a2c91b22d7a9226523d4ba717db6afb741ebd3f60035500fe621122336000550000621122336000550000"  # noqa: E501
        ),
        storage={0: 1, 1: 1, 2: 1, 3: 1},
    )
    pre[sender] = Account(balance=0x6400000000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x493E0,
    )
    post = {
        Address(0x0826562AC9373818F7A055166F7B0CC87485F05D): Account(
            code=b"", nonce=1
        ),
        contract_0: Account(
            storage={
                0: 0x826562AC9373818F7A055166F7B0CC87485F05D,  # noqa: E501
                1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                2: 0x7C5A2C91B22D7A9226523D4BA717DB6AFB741EBD,  # noqa: E501
                3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
            },
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
