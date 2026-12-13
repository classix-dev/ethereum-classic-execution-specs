"""
EXTCODEHASH/EXTCODESIZE with address from a dynamic argument.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDynamicArgumentFiller.json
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
        "src/GeneralStateTestsFiller/stExtCodeHash/extCodeHashDynamicArgumentFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(5), ids="d{}".format)
def test_ext_code_hash_dynamic_argument(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """EXTCODEHASH/EXTCODESIZE with address from a dynamic argument."""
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

    pre[Address(0x0000000000000000000000000000000000000002)] = Account(
        balance=0xA
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_0] = Account(
        balance=0xDE0B6B3A7640000,
        code=Bytes("6000353f6000556000353b60015500"),
        storage={0: 0xDEADBEEF},
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000001)] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("1234")
    )
    pre[Address(0xDEADBEEF00000000000000000000000000000002)] = Account(
        balance=0xDE0B6B3A7640000
    )

    tx_data = [
        Bytes(
            "0000000000000000000000000000000000000000000000000000000000000001"
        ),
        Bytes(
            "0000000000000000000000000000000000000000000000000000000000000002"
        ),
        Bytes(
            "000000000000000000000000deadbeef00000000000000000000000000000001"
        ),
        Bytes(
            "000000000000000000000000deadbeef00000000000000000000000000000002"
        ),
        Bytes(
            "000000000000000000000000deadbeef00000000000000000000000000000005"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={0: 0, 1: 0}, balance=0xDE0B6B3A7640001
                ),
            },
        },
        {
            "indexes": {"data": 1, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        1: 0,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640001,
                ),
            },
        },
        {
            "indexes": {"data": 2, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0x56570DE287D73CD1CB6092BB8FDEE6173974955FDEF345AE579EE9F475EA7432,  # noqa: E501
                        1: 2,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640001,
                ),
            },
        },
        {
            "indexes": {"data": 3, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        1: 0,  # noqa: E501
                    },
                    balance=0xDE0B6B3A7640001,
                ),
            },
        },
        {
            "indexes": {"data": 4, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={0: 0, 1: 0}, balance=0xDE0B6B3A7640001
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x61A80,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
