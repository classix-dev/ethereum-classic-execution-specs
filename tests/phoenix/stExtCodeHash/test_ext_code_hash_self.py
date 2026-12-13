"""
EXTCODEHASH/EXTCODESIZE of the currently executing account.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSelfFiller.json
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
    ["src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSelfFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_self(state_test: StateTestFiller, pre: Alloc) -> None:
    """EXTCODEHASH/EXTCODESIZE of the currently executing account."""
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
            "73deadbeef000000000000000000000000000000003f60005573deadbeef000000000000000000000000000000003b60015500"  # noqa: E501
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
        contract_0: Account(
            storage={
                0: 0x8807D680DB87F5E22D9914D421554EF0F43EC8F589FFF85A094C52A35525D2BF,  # noqa: E501
                1: 0x33,  # noqa: E501
            },
            balance=0xDE0B6B3A7640001,
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
