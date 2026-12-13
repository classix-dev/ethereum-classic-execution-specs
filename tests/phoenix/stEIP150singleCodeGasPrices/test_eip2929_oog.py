"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/eip2929OOGFiller.yml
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
        "src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/eip2929OOGFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Thanos")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(10), ids="d{}".format)
def test_eip2929_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[Address(0x0000000000000000000000000000000000001031)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("61acc73100")
    )
    pre[Address(0x000000000000000000000000000000000000103B)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("6110313b00")
    )
    pre[Address(0x000000000000000000000000000000000000103C)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("6020600060006110313c00"),
    )
    pre[Address(0x000000000000000000000000000000000000103F)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("6110313f00")
    )
    pre[Address(0x0000000000000000000000000000000000001054)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("60005400")
    )
    pre[Address(0x0000000000000000000000000000000000001055)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("6160a760005500")
    )
    pre[Address(0x00000000000000000000000000000000000010F1)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("6000600060006000600061acc76106a5f100"),
    )
    pre[Address(0x00000000000000000000000000000000000010F2)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("6000600060006000600061acc76106a5f200"),
    )
    pre[Address(0x00000000000000000000000000000000000010F4)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("600060006000600061acc76106a5f400"),
    )
    pre[Address(0x00000000000000000000000000000000000010FA)] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("600060006000600061acc76106a5fa00"),
    )
    pre[Address(0x000000000000000000000000000000000000ACC7)] = Account(
        balance=0xBA1A9CE0BA1A9CE, nonce=1, code=Bytes("60006000f300")
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE, nonce=1)
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        nonce=1,
        code=Bytes("60006000600060006000600435602435f160005500"),
        storage={0: 0x60A7},
    )

    tx_data = [
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000105400000000000000000000000000000000000000000000000000000000000007d0"  # noqa: E501
        ),
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000105500000000000000000000000000000000000000000000000000000000000055f0"  # noqa: E501
        ),
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000103100000000000000000000000000000000000000000000000000000000000007d0"  # noqa: E501
        ),
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000103b00000000000000000000000000000000000000000000000000000000000009c4"  # noqa: E501
        ),
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000103c00000000000000000000000000000000000000000000000000000000000009c4"  # noqa: E501
        ),
        Bytes(
            "1a8451e6000000000000000000000000000000000000000000000000000000000000103f00000000000000000000000000000000000000000000000000000000000009c4"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000010f100000000000000000000000000000000000000000000000000000000000006d6"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000010f200000000000000000000000000000000000000000000000000000000000006d6"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000010f400000000000000000000000000000000000000000000000000000000000006d6"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000010fa00000000000000000000000000000000000000000000000000000000000006d6"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0}),
            },
        },
        {
            "indexes": {"data": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
