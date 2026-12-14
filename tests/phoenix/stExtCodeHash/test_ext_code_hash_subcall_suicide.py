"""
Test extCodeHashSubcallSuicide.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSubcallSuicideFiller.yml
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashSubcallSuicideFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Spiral")
@pytest.mark.pre_alloc_mutable
def test_ext_code_hash_subcall_suicide(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test extCodeHashSubcallSuicide."""
    contract_0 = Address(0xA000000000000000000000000000000000000000)
    contract_1 = Address(0xB000000000000000000000000000000000000000)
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
            "6020600060006000600073c00000000000000000000000000000000000000062055730f200"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_1] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes(
            "73a0000000000000000000000000000000000000003f60015573a0000000000000000000000000000000000000003b60025560206000600073a0000000000000000000000000000000000000003c6000516003556020600060006000600073a00000000000000000000000000000000000000062055730f15073a0000000000000000000000000000000000000003f60045573a0000000000000000000000000000000000000003b60055560206000600073a0000000000000000000000000000000000000003c6000516006556020600060006000600073a00000000000000000000000000000000000000062055730f160075500"  # noqa: E501
        ),
    )
    pre[Address(0xC000000000000000000000000000000000000000)] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("73a94f5374fce5edbc8e2a8697c15331677e6ebf0bff00"),
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Wasp"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account(
                    storage={
                        1: 0x367D3C0E810BBDEBC72C25E80DCB9A337C7C87E3A36E6FAE87D1D51B3C745D24,  # noqa: E501
                        2: 0x25,  # noqa: E501
                        3: 0x6020600060006000600073C00000000000000000000000000000000000000062,  # noqa: E501
                        4: 0x367D3C0E810BBDEBC72C25E80DCB9A337C7C87E3A36E6FAE87D1D51B3C745D24,  # noqa: E501
                        5: 0x25,  # noqa: E501
                        6: 0x6020600060006000600073C00000000000000000000000000000000000000062,  # noqa: E501
                        7: 1,  # noqa: E501
                    },
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=0x7A120,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
