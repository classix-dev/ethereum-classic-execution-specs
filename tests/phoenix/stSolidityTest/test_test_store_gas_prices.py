"""
Test TestStoreGasPrices.

Ported from:
src/GeneralStateTestsFiller/stSolidityTest/TestStoreGasPricesFiller.json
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
        "src/GeneralStateTestsFiller/stSolidityTest/TestStoreGasPricesFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_test_store_gas_prices(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test TestStoreGasPrices."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x7FFFFFFFFFFFFFFF,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        balance=0x186A0,
        code=Bytes(
            "7c01000000000000000000000000000000000000000000000000000000006000350463c04062268114602d57005b6033603d565b8060005260206000f35b600060005a600160205590505a81036000555a600260205590505a81036001555a600260205590505a81036002555a65168aa8d53fe660205590505a81036003555a600260205590505a81036004555a600060205590505a81036005555a5060019291505056"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0x746A528800)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x4E2D,
                        1: 0x32D,
                        2: 0x32D,
                        3: 0x32D,
                        4: 0x32D,
                        5: 0x32D,
                    }
                ),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x5661,
                        1: 0x71,
                        2: 0x71,
                        3: 0x71,
                        4: 0x71,
                        5: 0x71,
                    }
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=Bytes("c0406226"),
        gas_limit=0x2160EC0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
