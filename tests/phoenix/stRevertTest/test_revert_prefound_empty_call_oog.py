"""
Test RevertPrefoundEmptyCallOOG.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertPrefoundEmptyCallOOGFiller.json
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
    [
        "src/GeneralStateTestsFiller/stRevertTest/RevertPrefoundEmptyCallOOGFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_revert_prefound_empty_call_oog(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test RevertPrefoundEmptyCallOOG."""
    contract_0 = Address(0x7DB299E0885C85039F56FA504A13DD8CE8A56AA7)
    contract_1 = Address(0xA000000000000000000000000000000000000000)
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

    pre[contract_0] = EmptyAccount()
    pre[contract_1] = Account(
        balance=1,
        code=Bytes(
            "60206000602060006000737db299e0885c85039f56fa504a13dd8ce8a56aa761c350f1600055600c600155600c60025500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xE8D4A51000)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0xF618,
    )
    post = {
        contract_0: Account(storage={}, code=b"", balance=0, nonce=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
