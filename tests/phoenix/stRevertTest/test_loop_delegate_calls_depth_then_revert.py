"""
Test LoopDelegateCallsDepthThenRevert.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/LoopDelegateCallsDepthThenRevertFiller.json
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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stRevertTest/LoopDelegateCallsDepthThenRevertFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_loop_delegate_calls_depth_then_revert(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test LoopDelegateCallsDepthThenRevert."""
    contract_0 = Address(0xA000000000000000000000000000000000000000)
    contract_1 = Address(0xB000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes(
            "600160005401600055600060006000600073b0000000000000000000000000000000000000005af400"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xE8D4A51000)
    pre[contract_1] = Account(
        code=Bytes(
            "600160005401600055600060006000600073a0000000000000000000000000000000000000005af400"  # noqa: E501
        ),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x10C}),
                contract_1: Account(storage={}),
            },
        },
        {
            "indexes": {},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x182}),
                contract_1: Account(storage={}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x989680,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
