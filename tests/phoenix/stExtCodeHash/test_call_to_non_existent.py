"""
Https://github.com/ethereum/tests/issues/652.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/callToNonExistentFiller.json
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
    ["src/GeneralStateTestsFiller/stExtCodeHash/callToNonExistentFiller.json"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
def test_call_to_non_existent(
    state_test: StateTestFiller, pre: Alloc, d: int
) -> None:
    """Https://github.com/ethereum/tests/issues/652."""
    contract_0 = Address(0x1000000000000000000000000000000000000000)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0xB2D05E00,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(
        code=Bytes("604060006040600060006000355af200"), storage={1: 0x1122}
    )
    pre[Address(0x1000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "6000600060006000600073dead0000000000000000000000000000000000016161a8f160005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x2000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "6000600060006000600073dead0000000000000000000000000000000000016161a8f260005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x3000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "600060006000600073dead0000000000000000000000000000000000016161a8f460005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[Address(0x4000000000000000000000000000000000000001)] = Account(
        code=Bytes(
            "600060006000600073dead0000000000000000000000000000000000016161a8fa60005573dead0000000000000000000000000000000000013f60015500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000003000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000004000000000000000000000000000000000000001"
        ),
    ]

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x186A0,
        value=1,
    )
    post = {
        contract_0: Account(storage={0: 1, 1: 0}, balance=1),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
