"""
Test CREATE_FirstByte_loop.

Ported from:
src/GeneralStateTestsFiller/stCreateTest/CREATE_FirstByte_loopFiller.yml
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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stCreateTest/CREATE_FirstByte_loopFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Magneto")
@pytest.mark.pre_alloc_mutable
def test_create_first_byte_loop(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test CREATE_FirstByte_loop."""
    contract_0 = Address(0x30C7CC0D18123B445C2636FF9069EF28C0DC32B5)
    contract_1 = Address(0x710FB0947706D217C7E803F594AB62B321A01DD5)
    contract_2 = Address(0xB1AF9B5D3B3B500CAA66933D49EC6D097383B14A)
    contract_3 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_4 = Address(0xCA72DC06E1307B81956F583E0B084729C75C6B82)
    contract_5 = Address(0xF1ECF98489FA9ED60A664FC4998DB699CFA39D40)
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
    pre[contract_3] = Account(
        code=Bytes(
            "7f600060005360016000f30000000000000000000000000000000000000000000060005260005b610100811015604f5780600153600a60006000f01515604457600181555b5b6001810190506026565b50600161010055"  # noqa: E501
        ),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Magneto<Mystique"],
            "result": {
                contract_0: Account(code=Bytes("01"), nonce=1),
                contract_1: Account(code=Bytes("ff"), nonce=1),
                sender: Account(nonce=1),
                contract_2: Account(code=Bytes("fe"), nonce=1),
                contract_3: Account(storage={0x100: 1}, nonce=0x100),
                contract_4: Account(code=Bytes("ef"), nonce=1),
                contract_5: Account(code=Bytes("00"), nonce=1),
            },
        },
        {
            "indexes": {},
            "network": [">=Mystique"],
            "result": {
                contract_0: Account(code=Bytes("01"), nonce=1),
                contract_1: Account(code=Bytes("ff"), nonce=1),
                sender: Account(nonce=1),
                contract_2: Account(code=Bytes("fe"), nonce=1),
                contract_3: Account(storage={0xEF: 1, 0x100: 1}, nonce=0x100),
                contract_4: Account.NONEXISTENT,
                contract_5: Account(code=Bytes("00"), nonce=1),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_3,
        gas_price=0xA,
        gas_limit=0x42C1D80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
