"""
Test codeCopyZero.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/codeCopyZeroFiller.yml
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

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    ["src/GeneralStateTestsFiller/stExtCodeHash/codeCopyZeroFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_code_copy_zero(state_test: StateTestFiller, pre: Alloc) -> None:
    """Test codeCopyZero."""
    contract_0 = Address(0xA000000000000000000000000000000000000000)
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
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "60206000600073a2220000000000000000000000000000000000003c60005160105573a2220000000000000000000000000000000000003b60115573a2220000000000000000000000000000000000003f6012556000600060006000600073a22200000000000000000000000000000000000061c350f260135560206000600073a2000000000000000000000000000000000000003c60005160205573a2000000000000000000000000000000000000003b60215573a2000000000000000000000000000000000000003f6022556000600060006000600073a20000000000000000000000000000000000000061c350f260235560206000600073a3000000000000000000000000000000000000003c60005160305573a3000000000000000000000000000000000000003b60315573a3000000000000000000000000000000000000003f6032556000600060006000600073a30000000000000000000000000000000000000061c350f26033556020600060006000600073a10000000000000000000000000000000000000062086470f15060005160405500"  # noqa: E501
        ),
    )
    pre[Address(0xA100000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "6000603980601a60003960006000f560005260206000f30000fe60206000600039600051605055303b605155303f605255600060006000600060003061c350f23b605355602060006000303c60005160545500"  # noqa: E501
        ),
    )
    pre[Address(0xA200000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000
    )
    pre[Address(0xA300000000000000000000000000000000000000)] = EmptyAccount()
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x155CC0,
        value=1,
    )
    post = {
        Address(0x64BC50092FD622C9CC47D658B99C1AF75AAA3D68): Account(
            storage={
                0x50: 0x60206000600039600051605055303B605155303F605255600060006000600060,  # noqa: E501
                0x51: 0,  # noqa: E501
                0x52: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                0x53: 0,  # noqa: E501
                0x54: 0,  # noqa: E501
            },
        ),
        contract_0: Account(
            storage={
                0x13: 1,  # noqa: E501
                0x22: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                0x23: 1,  # noqa: E501
                0x33: 1,  # noqa: E501
                0x40: 0x64BC50092FD622C9CC47D658B99C1AF75AAA3D68,  # noqa: E501
            },
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
