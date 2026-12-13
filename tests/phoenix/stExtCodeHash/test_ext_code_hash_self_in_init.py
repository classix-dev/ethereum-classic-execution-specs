"""
EXTCODEHASH/EXTCODESIZE of the account currently being created.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSelfInInitFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSelfInInitFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_self_in_init(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """EXTCODEHASH/EXTCODESIZE of the account currently being created."""
    contract_0 = Address(0xDEADBEEF00000000000000000000000000000000)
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

    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6010601080601360003960006000f5500000fe303f600055303b60015560006000f300"  # noqa: E501
        ),
        storage={0: 0xDEADBEEF},
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        Address(0x8D540E2AAF9828712749AFEDF7C53ED034A6FD0E): Account(
            storage={
                0: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                1: 0,  # noqa: E501
            },
            balance=0,
        ),
        contract_0: Account(
            storage={0: 0xDEADBEEF}, balance=0xDE0B6B3A7640001
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
