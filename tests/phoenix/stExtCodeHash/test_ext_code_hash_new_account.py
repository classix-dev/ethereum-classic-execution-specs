"""
EXTCODEHASH/EXTCODESIZE of an account created in same transaction.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashNewAccountFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashNewAccountFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_new_account(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """EXTCODEHASH/EXTCODESIZE of an account created in same transaction."""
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
            "6010600c80602360003960006000f56000526000513f6000556000513b6001550000fe61123460005260206000f300"  # noqa: E501
        ),
    )

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x61A80,
        value=1,
    )
    post = {
        Address(0x75E23F851CE92EE62896C1FB1127D4BE2C53F59D): Account(
            storage={},
            code=Bytes(
                "0000000000000000000000000000000000000000000000000000000000001234"
            ),
            nonce=1,
        ),
        contract_0: Account(
            storage={
                0: 0xE321D900F3FD366734E2D071E30949DED20C27FD638F1A059390091C643B62C5,  # noqa: E501
                1: 0x20,  # noqa: E501
            },
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
