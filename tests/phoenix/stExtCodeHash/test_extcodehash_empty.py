"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stExtCodeHash/extcodehashEmptyFiller.yml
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
    ["src/GeneralStateTestsFiller/stExtCodeHash/extcodehashEmptyFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(10), ids="d{}".format)
def test_extcodehash_empty(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x0000000000000000000000000000000000C0EA7E)
    contract_1 = Address(0x000000000000000000000000000000000C0EA7E2)
    contract_2 = Address(0xCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC)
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

    pre[Address(0x0000000000000000000000000000000000000100)] = EmptyAccount()
    pre[Address(0x0000000000000000000000000000000000000101)] = Account(
        balance=1
    )
    pre[Address(0x0000000000000000000000000000000000000102)] = Account(nonce=1)
    pre[Address(0x0000000000000000000000000000000000000103)] = Account(
        storage={0: 0x1000000, 0xFFFFFFF: 0xFFFFFFFF}
    )
    pre[Address(0x0000000000000000000000000000000000000104)] = Account(
        code=Bytes("00")
    )
    pre[Address(0x0000000000000000000000000000000000001101)] = Account(
        balance=0x100000000000000
    )
    pre[Address(0x0000000000000000000000000000000000001102)] = Account(
        nonce=0xE8D4A51000
    )
    pre[Address(0x000000000000000000000000000000000000DEAD)] = Account(
        balance=0x64, code=Bytes("6160a7ff")
    )
    pre[contract_0] = Account(
        balance=0x64,
        code=Bytes(
            "6006806021610100396020526020516101006000f06040526040513f60005500fe60006000f300"  # noqa: E501
        ),
    )
    pre[contract_1] = Account(
        balance=0x64,
        code=Bytes(
            "600680602a610100396020526160a76020516101006000f56040526040513f60005560405160015500fe60006000f300"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)
    pre[contract_2] = Account(
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "61200060043511600f576000601f565b600060006000600060006004355af15b506004353b6000556004353f600155600054600060006004353c60005160025561200060043510604f576000605f565b600060006000600060016004355af15b506004353f6003555a6020526004353f505a6040526013604051602051030360045500"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000103"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000101"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000001101"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000102"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000001102"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000104"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000000dead"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000c0ea7e"  # noqa: E501
        ),
        Bytes(
            "693c6139000000000000000000000000000000000000000000000000000000000c0ea7e2"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 1]},
            "network": [">=Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0,  # noqa: E501
                        1: 0,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        4: 0x64,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [0, 1]},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0,  # noqa: E501
                        1: 0,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        4: 0x2BC,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [2, 3, 4, 5]},
            "network": [">=Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0,  # noqa: E501
                        1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        4: 0x64,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": [2, 3, 4, 5]},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 0,  # noqa: E501
                        1: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        4: 0x2BC,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xBC36789E7A1E281436464229828F817D6612F7B477D66591FF96A9E064BCC98A,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xBC36789E7A1E281436464229828F817D6612F7B477D66591FF96A9E064BCC98A,  # noqa: E501
                        4: 0x64,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xBC36789E7A1E281436464229828F817D6612F7B477D66591FF96A9E064BCC98A,  # noqa: E501
                        2: 0,  # noqa: E501
                        3: 0xBC36789E7A1E281436464229828F817D6612F7B477D66591FF96A9E064BCC98A,  # noqa: E501
                        4: 0x2BC,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 4,  # noqa: E501
                        1: 0x2951F94CC6DB6E9B3DE9E43CCBD2C84491C46FC3BE255C6634299F82B37BAAF8,  # noqa: E501
                        2: 0x6160A7FF00000000000000000000000000000000000000000000000000000000,  # noqa: E501
                        3: 0x2951F94CC6DB6E9B3DE9E43CCBD2C84491C46FC3BE255C6634299F82B37BAAF8,  # noqa: E501
                        4: 0x64,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_2: Account(
                    storage={
                        0: 4,  # noqa: E501
                        1: 0x2951F94CC6DB6E9B3DE9E43CCBD2C84491C46FC3BE255C6634299F82B37BAAF8,  # noqa: E501
                        2: 0x6160A7FF00000000000000000000000000000000000000000000000000000000,  # noqa: E501
                        3: 0x2951F94CC6DB6E9B3DE9E43CCBD2C84491C46FC3BE255C6634299F82B37BAAF8,  # noqa: E501
                        4: 0x2BC,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 8},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(
                    storage={
                        0: 0xC5D2460186F7233C927E7DB2DCC703C0E500B653CA82273B7BFAD8045D85A470,  # noqa: E501
                        1: 0xB41B458CEA588432CEF2494454A360143004984C,  # noqa: E501
                    },
                ),
                Address(0xB41B458CEA588432CEF2494454A360143004984C): Account(
                    nonce=1
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_2,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x4C4B400,
        value=1,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
