"""
Test failed_tx_xcf416c53.

Ported from:
src/GeneralStateTestsFiller/stSpecialTest/failed_tx_xcf416c53Filler.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stSpecialTest/failed_tx_xcf416c53Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_failed_tx_xcf416c53(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test failed_tx_xcf416c53."""
    contract_0 = Address(0x0000000000000000000000000000000000000003)
    contract_1 = Address(0x0E879AE28CDDDEB31A405A9DB354505A5560B0BD)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x68795C4AA09D6F4ED3E5DEDDF8C2AD3049A601DA),
        difficulty=0x20000,
        gas_limit=0xBEBC200,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = EmptyAccount()
    pre[contract_1] = Account(
        code=Bytes(
            "7c0100000000000000000000000000000000000000000000000000000000600035046397dd3054811415610065576004356040526024356060526040516060515b808212156100625760006000600060006000866000f150600182019150610040565b50505b50"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto", ">=Magneto"],
            "result": {
                contract_0: Account.NONEXISTENT,
                sender: Account(nonce=2),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        nonce=1,
        gas_price=0xA,
        data=Bytes(
            "97dd3054000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000002bc"  # noqa: E501
        ),
        gas_limit=0xF8B7E0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
