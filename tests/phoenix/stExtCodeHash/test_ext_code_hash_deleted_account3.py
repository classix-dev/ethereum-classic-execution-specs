"""
Test extCodeHashDeletedAccount3.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount3Filler.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDeletedAccount3Filler.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_deleted_account3(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test extCodeHashDeletedAccount3."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    contract_1 = Address(0xBBBBBBBB00000000000000000000000000000000)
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
            "6000603d80604060003960006000f56000526000516000556020600060006000600073bbbbbbbb00000000000000000000000000000000620249f0f1500000fe73cccccccc000000000000000000000000000000003b6000526000516000602073cccccccc000000000000000000000000000000003c6000516020f300"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73554e36262c0e0ab156397c32444e4a018fe93b183f60015573554e36262c0e0ab156397c32444e4a018fe93b183b6002556002546000600073554e36262c0e0ab156397c32444e4a018fe93b183c6000516003556020600060006000600073554e36262c0e0ab156397c32444e4a018fe93b18620249f0f15073554e36262c0e0ab156397c32444e4a018fe93b183f60045573554e36262c0e0ab156397c32444e4a018fe93b183b6005556005546000602073554e36262c0e0ab156397c32444e4a018fe93b183c60205160065500"  # noqa: E501
        ),
    )
    pre[Address(0xCCCCCCCC00000000000000000000000000000000)] = Account(
        code=Bytes("73bbbbbbbb00000000000000000000000000000000ff00")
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
            storage={0: 0x554E36262C0E0AB156397C32444E4A018FE93B18},
            balance=0xDE0B6B3A7640001,
        ),
        Address(
            0x95AB1C33798981918DA6D27056F70376674878D2
        ): Account.NONEXISTENT,
        contract_1: Account(
            storage={
                1: 0xBC0E1B58B60BFFD44555BF2C703DA0FC6E1E3971797E9C5554512D69F45E7A52,  # noqa: E501
                2: 0x17,  # noqa: E501
                3: 0x73BBBBBBBB00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
                4: 0xBC0E1B58B60BFFD44555BF2C703DA0FC6E1E3971797E9C5554512D69F45E7A52,  # noqa: E501
                5: 0x17,  # noqa: E501
                6: 0x73BBBBBBBB00000000000000000000000000000000FF00000000000000000000,  # noqa: E501
            },
            balance=0xDE0B6B3A7640000,
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
