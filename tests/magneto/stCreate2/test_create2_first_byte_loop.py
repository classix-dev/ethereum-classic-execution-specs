"""
Test CREATE2_FirstByte_loop.

Ported from:
src/GeneralStateTestsFiller/stCreate2/CREATE2_FirstByte_loopFiller.yml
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
    ["src/GeneralStateTestsFiller/stCreate2/CREATE2_FirstByte_loopFiller.yml"]
)
@pytest.mark.valid_from("Magneto")
@pytest.mark.pre_alloc_mutable
def test_create2_first_byte_loop(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test CREATE2_FirstByte_loop."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5500000,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0x3B9ACA00)
    pre[contract_0] = Account(
        code=Bytes(
            "7f600060005360016000f30000000000000000000000000000000000000000000060005260005b610100811015605157806001536000600a60006000f51515604657600181555b5b6001810190506026565b50600161010055"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x42C1D80,
    )
    post = {
        Address(0x205B487B17915053055FDC3974C81B03E6D4ACDB): Account(
            code=Bytes("ff"), nonce=1
        ),
        Address(0x6778C377C68B0930EDDF71EEBF31023ED756E40C): Account(
            code=Bytes("fe"), nonce=1
        ),
        Address(0x7243C189900BDDBC8E39C9115F7030DBC86A2B15): Account(
            code=Bytes("00"), nonce=1
        ),
        Address(0x884F09DEC8B15B4988A71F0290F6C921BE908026): Account(
            code=Bytes("01"), nonce=1
        ),
        sender: Account(nonce=1),
        contract_0: Account(storage={0x100: 1}, nonce=0x100),
        Address(0xE893E8A20A685F12ABDE1714EB00B59859D8BDEF): Account(
            code=Bytes("ef"), nonce=1
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
