"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/eip2929-ffFiller.yml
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
        "src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/eip2929-ffFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Thanos")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(9), ids="d{}".format)
def test_eip2929_minus_ff(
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

    pre[Address(0x000000000000000000000000000000000000CA11)] = Account(
        balance=0xDE0B6B3A7640000, code=Bytes("61de57ff00")
    )
    pre[Address(0x000000000000000000000000000000000000DE57)] = Account(
        code=Bytes("00")
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_0] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "60ff6101005260ff6101205261ca113150603160043514610021576000610026565b61de57315b50603b6004351461003857600061003d565b61de573b5b50603c600435146100505760005061005b565b60016000600061de573c5b603f6004351461006c576000610071565b61de573f5b5060f160043514610083576000610096565b6000600060006000600061de5762010000f15b5060f2600435146100a85760006100bb565b6000600060006000600061de5762010000f25b5060f4600435146100cd5760006100de565b600060006000600061de5762010000f45b5060fa600435146100f0576000610101565b600060006000600061de5762010000fa5b505a610100526000600060006000600061ca116301000000f1505a610120526008610120516101005103036000555a6101005261de5731505a6101205260086101205161010051030360015500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000031"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003b"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003c"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000003f"  # noqa: E501
        ),
        Bytes(
            "693c613900000000000000000000000000000000000000000000000000000000000000f1"  # noqa: E501
        ),
        Bytes(
            "693c613900000000000000000000000000000000000000000000000000000000000000f2"  # noqa: E501
        ),
        Bytes(
            "693c613900000000000000000000000000000000000000000000000000000000000000f4"  # noqa: E501
        ),
        Bytes(
            "693c613900000000000000000000000000000000000000000000000000000000000000fa"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x1E2E, 1: 0x69}),
            },
        },
        {
            "indexes": {"data": [1, 2, 3, 4, 5, 6, 7, 8]},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x1406, 1: 0x69}),
            },
        },
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage={0: 0x165E, 1: 0x2C1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
