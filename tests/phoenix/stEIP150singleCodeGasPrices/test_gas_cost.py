"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/gasCostFiller.yml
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
    Storage,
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
        "src/GeneralStateTestsFiller/stEIP150singleCodeGasPrices/gasCostFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.valid_until("Thanos")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(110), ids="d{}".format)
def test_gas_cost(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Ori Pomerantz qbzzt1@gmail.com."""
    contract_0 = Address(0x095E7BAEA6A6C7C4C2DFEB977EFAC326AF552D87)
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
        balance=0xBA1A9CE0BA1A9CE,
        code=Bytes(
            "60f860020a600035046102005261ffff60e860020a6000350416610340526011610260525b61026051156076576001610260510361026052606161022051610100600001015360da600161022051610100600001010153607a60026102205161010060000101015360036102205101610220526024565b6102005161022051610100600001015360006001610220516101006000010101536002610220510161022052601b806100fb6000396102405260026101000260006000f0610280525a61030052600060006000600060006102805162010000f1505a610320526103405161031161032051610300510303036000556103405160015500fe61010061010060000161010060000139610100610100600001f300"  # noqa: E501
        ),
        storage={0: 0x60A7},
    )
    pre[sender] = Account(balance=0xBA1A9CE0BA1A9CE)

    tx_data = [
        Bytes("000000"),
        Bytes("010003"),
        Bytes("020005"),
        Bytes("030003"),
        Bytes("040005"),
        Bytes("050005"),
        Bytes("060005"),
        Bytes("070005"),
        Bytes("080008"),
        Bytes("090008"),
        Bytes("0b0005"),
        Bytes("100003"),
        Bytes("110003"),
        Bytes("120003"),
        Bytes("130003"),
        Bytes("140003"),
        Bytes("150003"),
        Bytes("160003"),
        Bytes("170003"),
        Bytes("180003"),
        Bytes("190003"),
        Bytes("1a0003"),
        Bytes("300002"),
        Bytes("3102bc"),
        Bytes("320002"),
        Bytes("330002"),
        Bytes("340002"),
        Bytes("350003"),
        Bytes("360002"),
        Bytes("380002"),
        Bytes("3a0002"),
        Bytes("3b02bc"),
        Bytes("400014"),
        Bytes("410002"),
        Bytes("420002"),
        Bytes("430002"),
        Bytes("440002"),
        Bytes("450002"),
        Bytes("500002"),
        Bytes("540320"),
        Bytes("554e20"),
        Bytes("580002"),
        Bytes("590002"),
        Bytes("5a0002"),
        Bytes("5b0001"),
        Bytes("ff1388"),
        Bytes("600003"),
        Bytes("610003"),
        Bytes("620003"),
        Bytes("630003"),
        Bytes("640003"),
        Bytes("650003"),
        Bytes("660003"),
        Bytes("670003"),
        Bytes("680003"),
        Bytes("690003"),
        Bytes("6a0003"),
        Bytes("6b0003"),
        Bytes("6c0003"),
        Bytes("6d0003"),
        Bytes("6e0003"),
        Bytes("6f0003"),
        Bytes("700003"),
        Bytes("710003"),
        Bytes("720003"),
        Bytes("730003"),
        Bytes("740003"),
        Bytes("750003"),
        Bytes("760003"),
        Bytes("770003"),
        Bytes("780003"),
        Bytes("790003"),
        Bytes("7a0003"),
        Bytes("7b0003"),
        Bytes("7c0003"),
        Bytes("7d0003"),
        Bytes("7e0003"),
        Bytes("7f0003"),
        Bytes("800003"),
        Bytes("810003"),
        Bytes("820003"),
        Bytes("830003"),
        Bytes("840003"),
        Bytes("850003"),
        Bytes("860003"),
        Bytes("870003"),
        Bytes("880003"),
        Bytes("890003"),
        Bytes("8a0003"),
        Bytes("8b0003"),
        Bytes("8c0003"),
        Bytes("8d0003"),
        Bytes("8e0003"),
        Bytes("8f0003"),
        Bytes("900003"),
        Bytes("910003"),
        Bytes("920003"),
        Bytes("930003"),
        Bytes("940003"),
        Bytes("950003"),
        Bytes("960003"),
        Bytes("970003"),
        Bytes("980003"),
        Bytes("990003"),
        Bytes("9a0003"),
        Bytes("9b0003"),
        Bytes("9c0003"),
        Bytes("9d0003"),
        Bytes("9e0003"),
        Bytes("9f0003"),
    ]
    storage_0 = Storage.model_validate({0: 0})
    storage_0.set_expect_any(1)
    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Phoenix<Magneto"],
            "result": {
                contract_0: Account(storage=storage_0),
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
