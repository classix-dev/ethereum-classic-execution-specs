"""
Test StoreClearsAndInternlCallStoreClearsOOG.

Ported from:
src/GeneralStateTestsFiller/stTransactionTest/StoreClearsAndInternlCallStoreClearsOOGFiller.json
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
        "src/GeneralStateTestsFiller/stTransactionTest/StoreClearsAndInternlCallStoreClearsOOGFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_store_clears_and_internl_call_store_clears_oog(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test StoreClearsAndInternlCallStoreClearsOOG."""
    contract_0 = Address(0x0000000000000000000000000000000000000000)
    contract_1 = Address(0xC94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "600060005560006001556000600255600060035560006004556000600555600060065560006007556000600855600060095500"  # noqa: E501
        ),
        storage={
            0: 0xC,
            1: 0xC,
            2: 0xC,
            3: 0xC,
            4: 0xC,
            5: 0xC,
            6: 0xC,
            7: 0xC,
            8: 0xC,
            9: 0xC,
        },
    )
    pre[sender] = Account(balance=0x1DCD6500)
    pre[contract_1] = Account(
        balance=0xA,
        code=Bytes(
            "6000600055600060015560006002556000600355600060006000600060016000614e20f100"  # noqa: E501
        ),
        storage={0: 0xC, 1: 0xC, 2: 0xC, 3: 0xC, 4: 0xC},
    )

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x30D40,
        value=0xA,
    )
    post = {
        contract_0: Account(
            storage={
                0: 0xC,
                1: 0xC,
                2: 0xC,
                3: 0xC,
                4: 0xC,
                5: 0xC,
                6: 0xC,
                7: 0xC,
                8: 0xC,
                9: 0xC,
            },
            balance=0,
        ),
        sender: Account(nonce=1),
        contract_1: Account(storage={4: 0xC}, balance=0x14),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
