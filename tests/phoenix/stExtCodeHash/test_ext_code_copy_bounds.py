"""
EXTCODECOPY edge case https://github.com/ethereum/tests/issues/438.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeCopyBoundsFiller.yml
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
    ["src/GeneralStateTestsFiller/stExtCodeHash/extCodeCopyBoundsFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_copy_bounds(state_test: StateTestFiller, pre: Alloc) -> None:
    """EXTCODECOPY edge case https://github.com/ethereum/tests/issues/438."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "61138874010000000000000000000000000000000000000000600173e713449c212d891357cc2966816b1d528cfb59e03c600051600055602051600155600c74010000000000000000000000000000000000000000600173e713449c212d891357cc2966816b1d528cfb59e03c600051600255602051600355600c6005600173e713449c212d891357cc2966816b1d528cfb59e03c60005160045560205160055500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[Address(0xE713449C212D891357CC2966816B1D528CFB59E0)] = Account(
        code=Bytes("600c606355600b606355600a60635500")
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
                4: 0x600B606355600A606355000000000000000000000000000000000000000000,  # noqa: E501
            },
            balance=0xDE0B6B3A7640001,
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
