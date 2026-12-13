"""
Test undefinedOpcodeFirstByte.

Ported from:
src/GeneralStateTestsFiller/stBadOpcode/undefinedOpcodeFirstByteFiller.yml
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
        "src/GeneralStateTestsFiller/stBadOpcode/undefinedOpcodeFirstByteFiller.yml"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Magneto")
@pytest.mark.valid_until("Mystique")
@pytest.mark.pre_alloc_mutable
def test_undefined_opcode_first_byte(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """Test undefinedOpcodeFirstByte."""
    contract_0 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA),
        difficulty=0x20000,
        gas_limit=0x5500000,
        number=1,
        timestamp=0x3E8,
    )

    pre[Address(0x0000000000000000000000000000000000000000)] = Account(
        code=Bytes("00")
    )
    pre[Address(0x0100000000000000000000000000000000000000)] = Account(
        code=Bytes("01")
    )
    pre[Address(0x0200000000000000000000000000000000000000)] = Account(
        code=Bytes("02")
    )
    pre[Address(0x0300000000000000000000000000000000000000)] = Account(
        code=Bytes("03")
    )
    pre[Address(0x0400000000000000000000000000000000000000)] = Account(
        code=Bytes("04")
    )
    pre[Address(0x0500000000000000000000000000000000000000)] = Account(
        code=Bytes("05")
    )
    pre[Address(0x0600000000000000000000000000000000000000)] = Account(
        code=Bytes("06")
    )
    pre[Address(0x0700000000000000000000000000000000000000)] = Account(
        code=Bytes("07")
    )
    pre[Address(0x0800000000000000000000000000000000000000)] = Account(
        code=Bytes("08")
    )
    pre[Address(0x0900000000000000000000000000000000000000)] = Account(
        code=Bytes("09")
    )
    pre[Address(0x0A00000000000000000000000000000000000000)] = Account(
        code=Bytes("0a")
    )
    pre[Address(0x0B00000000000000000000000000000000000000)] = Account(
        code=Bytes("0b")
    )
    pre[Address(0x0C00000000000000000000000000000000000000)] = Account(
        code=Bytes("0c")
    )
    pre[Address(0x0D00000000000000000000000000000000000000)] = Account(
        code=Bytes("0d")
    )
    pre[Address(0x0E00000000000000000000000000000000000000)] = Account(
        code=Bytes("0e")
    )
    pre[Address(0x0F00000000000000000000000000000000000000)] = Account(
        code=Bytes("0f")
    )
    pre[Address(0x1000000000000000000000000000000000000000)] = Account(
        code=Bytes("10")
    )
    pre[Address(0x1100000000000000000000000000000000000000)] = Account(
        code=Bytes("11")
    )
    pre[Address(0x1200000000000000000000000000000000000000)] = Account(
        code=Bytes("12")
    )
    pre[Address(0x1300000000000000000000000000000000000000)] = Account(
        code=Bytes("13")
    )
    pre[Address(0x1400000000000000000000000000000000000000)] = Account(
        code=Bytes("14")
    )
    pre[Address(0x1500000000000000000000000000000000000000)] = Account(
        code=Bytes("15")
    )
    pre[Address(0x1600000000000000000000000000000000000000)] = Account(
        code=Bytes("16")
    )
    pre[Address(0x1700000000000000000000000000000000000000)] = Account(
        code=Bytes("17")
    )
    pre[Address(0x1800000000000000000000000000000000000000)] = Account(
        code=Bytes("18")
    )
    pre[Address(0x1900000000000000000000000000000000000000)] = Account(
        code=Bytes("19")
    )
    pre[Address(0x1A00000000000000000000000000000000000000)] = Account(
        code=Bytes("1a")
    )
    pre[Address(0x1B00000000000000000000000000000000000000)] = Account(
        code=Bytes("1b")
    )
    pre[Address(0x1C00000000000000000000000000000000000000)] = Account(
        code=Bytes("1c")
    )
    pre[Address(0x1D00000000000000000000000000000000000000)] = Account(
        code=Bytes("1d")
    )
    pre[Address(0x1E00000000000000000000000000000000000000)] = Account(
        code=Bytes("1e")
    )
    pre[Address(0x1F00000000000000000000000000000000000000)] = Account(
        code=Bytes("1f")
    )
    pre[Address(0x2000000000000000000000000000000000000000)] = Account(
        code=Bytes("20")
    )
    pre[Address(0x2100000000000000000000000000000000000000)] = Account(
        code=Bytes("21")
    )
    pre[Address(0x2200000000000000000000000000000000000000)] = Account(
        code=Bytes("22")
    )
    pre[Address(0x2300000000000000000000000000000000000000)] = Account(
        code=Bytes("23")
    )
    pre[Address(0x2400000000000000000000000000000000000000)] = Account(
        code=Bytes("24")
    )
    pre[Address(0x2500000000000000000000000000000000000000)] = Account(
        code=Bytes("25")
    )
    pre[Address(0x2600000000000000000000000000000000000000)] = Account(
        code=Bytes("26")
    )
    pre[Address(0x2700000000000000000000000000000000000000)] = Account(
        code=Bytes("27")
    )
    pre[Address(0x2800000000000000000000000000000000000000)] = Account(
        code=Bytes("28")
    )
    pre[Address(0x2900000000000000000000000000000000000000)] = Account(
        code=Bytes("29")
    )
    pre[Address(0x2A00000000000000000000000000000000000000)] = Account(
        code=Bytes("2a")
    )
    pre[Address(0x2B00000000000000000000000000000000000000)] = Account(
        code=Bytes("2b")
    )
    pre[Address(0x2C00000000000000000000000000000000000000)] = Account(
        code=Bytes("2c")
    )
    pre[Address(0x2D00000000000000000000000000000000000000)] = Account(
        code=Bytes("2d")
    )
    pre[Address(0x2E00000000000000000000000000000000000000)] = Account(
        code=Bytes("2e")
    )
    pre[Address(0x2F00000000000000000000000000000000000000)] = Account(
        code=Bytes("2f")
    )
    pre[Address(0x3000000000000000000000000000000000000000)] = Account(
        code=Bytes("30")
    )
    pre[Address(0x3100000000000000000000000000000000000000)] = Account(
        code=Bytes("31")
    )
    pre[Address(0x3200000000000000000000000000000000000000)] = Account(
        code=Bytes("32")
    )
    pre[Address(0x3300000000000000000000000000000000000000)] = Account(
        code=Bytes("33")
    )
    pre[Address(0x3400000000000000000000000000000000000000)] = Account(
        code=Bytes("34")
    )
    pre[Address(0x3500000000000000000000000000000000000000)] = Account(
        code=Bytes("35")
    )
    pre[Address(0x3600000000000000000000000000000000000000)] = Account(
        code=Bytes("36")
    )
    pre[Address(0x3700000000000000000000000000000000000000)] = Account(
        code=Bytes("37")
    )
    pre[Address(0x3800000000000000000000000000000000000000)] = Account(
        code=Bytes("38")
    )
    pre[Address(0x3900000000000000000000000000000000000000)] = Account(
        code=Bytes("39")
    )
    pre[Address(0x3A00000000000000000000000000000000000000)] = Account(
        code=Bytes("3a")
    )
    pre[Address(0x3B00000000000000000000000000000000000000)] = Account(
        code=Bytes("3b")
    )
    pre[Address(0x3C00000000000000000000000000000000000000)] = Account(
        code=Bytes("3c")
    )
    pre[Address(0x3D00000000000000000000000000000000000000)] = Account(
        code=Bytes("3d")
    )
    pre[Address(0x3E00000000000000000000000000000000000000)] = Account(
        code=Bytes("3e")
    )
    pre[Address(0x3F00000000000000000000000000000000000000)] = Account(
        code=Bytes("3f")
    )
    pre[Address(0x4000000000000000000000000000000000000000)] = Account(
        code=Bytes("40")
    )
    pre[Address(0x4100000000000000000000000000000000000000)] = Account(
        code=Bytes("41")
    )
    pre[Address(0x4200000000000000000000000000000000000000)] = Account(
        code=Bytes("42")
    )
    pre[Address(0x4300000000000000000000000000000000000000)] = Account(
        code=Bytes("43")
    )
    pre[Address(0x4400000000000000000000000000000000000000)] = Account(
        code=Bytes("44")
    )
    pre[Address(0x4500000000000000000000000000000000000000)] = Account(
        code=Bytes("45")
    )
    pre[Address(0x4600000000000000000000000000000000000000)] = Account(
        code=Bytes("46")
    )
    pre[Address(0x4700000000000000000000000000000000000000)] = Account(
        code=Bytes("47")
    )
    pre[Address(0x4800000000000000000000000000000000000000)] = Account(
        code=Bytes("48")
    )
    pre[Address(0x4900000000000000000000000000000000000000)] = Account(
        code=Bytes("49")
    )
    pre[Address(0x4A00000000000000000000000000000000000000)] = Account(
        code=Bytes("4a")
    )
    pre[Address(0x4B00000000000000000000000000000000000000)] = Account(
        code=Bytes("4b")
    )
    pre[Address(0x4C00000000000000000000000000000000000000)] = Account(
        code=Bytes("4c")
    )
    pre[Address(0x4D00000000000000000000000000000000000000)] = Account(
        code=Bytes("4d")
    )
    pre[Address(0x4E00000000000000000000000000000000000000)] = Account(
        code=Bytes("4e")
    )
    pre[Address(0x4F00000000000000000000000000000000000000)] = Account(
        code=Bytes("4f")
    )
    pre[Address(0x5000000000000000000000000000000000000000)] = Account(
        code=Bytes("50")
    )
    pre[Address(0x5100000000000000000000000000000000000000)] = Account(
        code=Bytes("51")
    )
    pre[Address(0x5200000000000000000000000000000000000000)] = Account(
        code=Bytes("52")
    )
    pre[Address(0x5300000000000000000000000000000000000000)] = Account(
        code=Bytes("53")
    )
    pre[Address(0x5400000000000000000000000000000000000000)] = Account(
        code=Bytes("54")
    )
    pre[Address(0x5500000000000000000000000000000000000000)] = Account(
        code=Bytes("55")
    )
    pre[Address(0x5600000000000000000000000000000000000000)] = Account(
        code=Bytes("56")
    )
    pre[Address(0x5700000000000000000000000000000000000000)] = Account(
        code=Bytes("57")
    )
    pre[Address(0x5800000000000000000000000000000000000000)] = Account(
        code=Bytes("58")
    )
    pre[Address(0x5900000000000000000000000000000000000000)] = Account(
        code=Bytes("59")
    )
    pre[Address(0x5A00000000000000000000000000000000000000)] = Account(
        code=Bytes("5a")
    )
    pre[Address(0x5B00000000000000000000000000000000000000)] = Account(
        code=Bytes("5b")
    )
    pre[Address(0x5C00000000000000000000000000000000000000)] = Account(
        code=Bytes("5c")
    )
    pre[Address(0x5D00000000000000000000000000000000000000)] = Account(
        code=Bytes("5d")
    )
    pre[Address(0x5E00000000000000000000000000000000000000)] = Account(
        code=Bytes("5e")
    )
    pre[Address(0x5F00000000000000000000000000000000000000)] = Account(
        code=Bytes("5f")
    )
    pre[Address(0x6000000000000000000000000000000000000000)] = Account(
        code=Bytes("60")
    )
    pre[Address(0x6100000000000000000000000000000000000000)] = Account(
        code=Bytes("61")
    )
    pre[Address(0x6200000000000000000000000000000000000000)] = Account(
        code=Bytes("62")
    )
    pre[Address(0x6300000000000000000000000000000000000000)] = Account(
        code=Bytes("63")
    )
    pre[Address(0x6400000000000000000000000000000000000000)] = Account(
        code=Bytes("64")
    )
    pre[Address(0x6500000000000000000000000000000000000000)] = Account(
        code=Bytes("65")
    )
    pre[Address(0x6600000000000000000000000000000000000000)] = Account(
        code=Bytes("66")
    )
    pre[Address(0x6700000000000000000000000000000000000000)] = Account(
        code=Bytes("67")
    )
    pre[Address(0x6800000000000000000000000000000000000000)] = Account(
        code=Bytes("68")
    )
    pre[Address(0x6900000000000000000000000000000000000000)] = Account(
        code=Bytes("69")
    )
    pre[Address(0x6A00000000000000000000000000000000000000)] = Account(
        code=Bytes("6a")
    )
    pre[Address(0x6B00000000000000000000000000000000000000)] = Account(
        code=Bytes("6b")
    )
    pre[Address(0x6C00000000000000000000000000000000000000)] = Account(
        code=Bytes("6c")
    )
    pre[Address(0x6D00000000000000000000000000000000000000)] = Account(
        code=Bytes("6d")
    )
    pre[Address(0x6E00000000000000000000000000000000000000)] = Account(
        code=Bytes("6e")
    )
    pre[Address(0x6F00000000000000000000000000000000000000)] = Account(
        code=Bytes("6f")
    )
    pre[Address(0x7000000000000000000000000000000000000000)] = Account(
        code=Bytes("70")
    )
    pre[Address(0x7100000000000000000000000000000000000000)] = Account(
        code=Bytes("71")
    )
    pre[Address(0x7200000000000000000000000000000000000000)] = Account(
        code=Bytes("72")
    )
    pre[Address(0x7300000000000000000000000000000000000000)] = Account(
        code=Bytes("73")
    )
    pre[Address(0x7400000000000000000000000000000000000000)] = Account(
        code=Bytes("74")
    )
    pre[Address(0x7500000000000000000000000000000000000000)] = Account(
        code=Bytes("75")
    )
    pre[Address(0x7600000000000000000000000000000000000000)] = Account(
        code=Bytes("76")
    )
    pre[Address(0x7700000000000000000000000000000000000000)] = Account(
        code=Bytes("77")
    )
    pre[Address(0x7800000000000000000000000000000000000000)] = Account(
        code=Bytes("78")
    )
    pre[Address(0x7900000000000000000000000000000000000000)] = Account(
        code=Bytes("79")
    )
    pre[Address(0x7A00000000000000000000000000000000000000)] = Account(
        code=Bytes("7a")
    )
    pre[Address(0x7B00000000000000000000000000000000000000)] = Account(
        code=Bytes("7b")
    )
    pre[Address(0x7C00000000000000000000000000000000000000)] = Account(
        code=Bytes("7c")
    )
    pre[Address(0x7D00000000000000000000000000000000000000)] = Account(
        code=Bytes("7d")
    )
    pre[Address(0x7E00000000000000000000000000000000000000)] = Account(
        code=Bytes("7e")
    )
    pre[Address(0x7F00000000000000000000000000000000000000)] = Account(
        code=Bytes("7f")
    )
    pre[Address(0x8000000000000000000000000000000000000000)] = Account(
        code=Bytes("80")
    )
    pre[Address(0x8100000000000000000000000000000000000000)] = Account(
        code=Bytes("81")
    )
    pre[Address(0x8200000000000000000000000000000000000000)] = Account(
        code=Bytes("82")
    )
    pre[Address(0x8300000000000000000000000000000000000000)] = Account(
        code=Bytes("83")
    )
    pre[Address(0x8400000000000000000000000000000000000000)] = Account(
        code=Bytes("84")
    )
    pre[Address(0x8500000000000000000000000000000000000000)] = Account(
        code=Bytes("85")
    )
    pre[Address(0x8600000000000000000000000000000000000000)] = Account(
        code=Bytes("86")
    )
    pre[Address(0x8700000000000000000000000000000000000000)] = Account(
        code=Bytes("87")
    )
    pre[Address(0x8800000000000000000000000000000000000000)] = Account(
        code=Bytes("88")
    )
    pre[Address(0x8900000000000000000000000000000000000000)] = Account(
        code=Bytes("89")
    )
    pre[Address(0x8A00000000000000000000000000000000000000)] = Account(
        code=Bytes("8a")
    )
    pre[Address(0x8B00000000000000000000000000000000000000)] = Account(
        code=Bytes("8b")
    )
    pre[Address(0x8C00000000000000000000000000000000000000)] = Account(
        code=Bytes("8c")
    )
    pre[Address(0x8D00000000000000000000000000000000000000)] = Account(
        code=Bytes("8d")
    )
    pre[Address(0x8E00000000000000000000000000000000000000)] = Account(
        code=Bytes("8e")
    )
    pre[Address(0x8F00000000000000000000000000000000000000)] = Account(
        code=Bytes("8f")
    )
    pre[Address(0x9000000000000000000000000000000000000000)] = Account(
        code=Bytes("90")
    )
    pre[Address(0x9100000000000000000000000000000000000000)] = Account(
        code=Bytes("91")
    )
    pre[Address(0x9200000000000000000000000000000000000000)] = Account(
        code=Bytes("92")
    )
    pre[Address(0x9300000000000000000000000000000000000000)] = Account(
        code=Bytes("93")
    )
    pre[Address(0x9400000000000000000000000000000000000000)] = Account(
        code=Bytes("94")
    )
    pre[Address(0x9500000000000000000000000000000000000000)] = Account(
        code=Bytes("95")
    )
    pre[Address(0x9600000000000000000000000000000000000000)] = Account(
        code=Bytes("96")
    )
    pre[Address(0x9700000000000000000000000000000000000000)] = Account(
        code=Bytes("97")
    )
    pre[Address(0x9800000000000000000000000000000000000000)] = Account(
        code=Bytes("98")
    )
    pre[Address(0x9900000000000000000000000000000000000000)] = Account(
        code=Bytes("99")
    )
    pre[Address(0x9A00000000000000000000000000000000000000)] = Account(
        code=Bytes("9a")
    )
    pre[Address(0x9B00000000000000000000000000000000000000)] = Account(
        code=Bytes("9b")
    )
    pre[Address(0x9C00000000000000000000000000000000000000)] = Account(
        code=Bytes("9c")
    )
    pre[Address(0x9D00000000000000000000000000000000000000)] = Account(
        code=Bytes("9d")
    )
    pre[Address(0x9E00000000000000000000000000000000000000)] = Account(
        code=Bytes("9e")
    )
    pre[Address(0x9F00000000000000000000000000000000000000)] = Account(
        code=Bytes("9f")
    )
    pre[Address(0xA000000000000000000000000000000000000000)] = Account(
        code=Bytes("a0")
    )
    pre[Address(0xA100000000000000000000000000000000000000)] = Account(
        code=Bytes("a1")
    )
    pre[Address(0xA200000000000000000000000000000000000000)] = Account(
        code=Bytes("a2")
    )
    pre[Address(0xA300000000000000000000000000000000000000)] = Account(
        code=Bytes("a3")
    )
    pre[Address(0xA400000000000000000000000000000000000000)] = Account(
        code=Bytes("a4")
    )
    pre[Address(0xA500000000000000000000000000000000000000)] = Account(
        code=Bytes("a5")
    )
    pre[Address(0xA600000000000000000000000000000000000000)] = Account(
        code=Bytes("a6")
    )
    pre[Address(0xA700000000000000000000000000000000000000)] = Account(
        code=Bytes("a7")
    )
    pre[Address(0xA800000000000000000000000000000000000000)] = Account(
        code=Bytes("a8")
    )
    pre[Address(0xA900000000000000000000000000000000000000)] = Account(
        code=Bytes("a9")
    )
    pre[sender] = Account(balance=0x3B9ACA00)
    pre[Address(0xAA00000000000000000000000000000000000000)] = Account(
        code=Bytes("aa")
    )
    pre[Address(0xAB00000000000000000000000000000000000000)] = Account(
        code=Bytes("ab")
    )
    pre[Address(0xAC00000000000000000000000000000000000000)] = Account(
        code=Bytes("ac")
    )
    pre[Address(0xAD00000000000000000000000000000000000000)] = Account(
        code=Bytes("ad")
    )
    pre[Address(0xAE00000000000000000000000000000000000000)] = Account(
        code=Bytes("ae")
    )
    pre[Address(0xAF00000000000000000000000000000000000000)] = Account(
        code=Bytes("af")
    )
    pre[Address(0xB000000000000000000000000000000000000000)] = Account(
        code=Bytes("b0")
    )
    pre[Address(0xB100000000000000000000000000000000000000)] = Account(
        code=Bytes("b1")
    )
    pre[Address(0xB200000000000000000000000000000000000000)] = Account(
        code=Bytes("b2")
    )
    pre[Address(0xB300000000000000000000000000000000000000)] = Account(
        code=Bytes("b3")
    )
    pre[Address(0xB400000000000000000000000000000000000000)] = Account(
        code=Bytes("b4")
    )
    pre[Address(0xB500000000000000000000000000000000000000)] = Account(
        code=Bytes("b5")
    )
    pre[Address(0xB600000000000000000000000000000000000000)] = Account(
        code=Bytes("b6")
    )
    pre[Address(0xB700000000000000000000000000000000000000)] = Account(
        code=Bytes("b7")
    )
    pre[Address(0xB800000000000000000000000000000000000000)] = Account(
        code=Bytes("b8")
    )
    pre[Address(0xB900000000000000000000000000000000000000)] = Account(
        code=Bytes("b9")
    )
    pre[contract_0] = Account(
        code=Bytes(
            "60005b6101008110156033578060981b6000600060006000600085612710f115602757600182555b505b6001810190506002565b50600161010055"  # noqa: E501
        ),
    )
    pre[Address(0xBA00000000000000000000000000000000000000)] = Account(
        code=Bytes("ba")
    )
    pre[Address(0xBB00000000000000000000000000000000000000)] = Account(
        code=Bytes("bb")
    )
    pre[Address(0xBC00000000000000000000000000000000000000)] = Account(
        code=Bytes("bc")
    )
    pre[Address(0xBD00000000000000000000000000000000000000)] = Account(
        code=Bytes("bd")
    )
    pre[Address(0xBE00000000000000000000000000000000000000)] = Account(
        code=Bytes("be")
    )
    pre[Address(0xBF00000000000000000000000000000000000000)] = Account(
        code=Bytes("bf")
    )
    pre[Address(0xC000000000000000000000000000000000000000)] = Account(
        code=Bytes("c0")
    )
    pre[Address(0xC100000000000000000000000000000000000000)] = Account(
        code=Bytes("c1")
    )
    pre[Address(0xC200000000000000000000000000000000000000)] = Account(
        code=Bytes("c2")
    )
    pre[Address(0xC300000000000000000000000000000000000000)] = Account(
        code=Bytes("c3")
    )
    pre[Address(0xC400000000000000000000000000000000000000)] = Account(
        code=Bytes("c4")
    )
    pre[Address(0xC500000000000000000000000000000000000000)] = Account(
        code=Bytes("c5")
    )
    pre[Address(0xC600000000000000000000000000000000000000)] = Account(
        code=Bytes("c6")
    )
    pre[Address(0xC700000000000000000000000000000000000000)] = Account(
        code=Bytes("c7")
    )
    pre[Address(0xC800000000000000000000000000000000000000)] = Account(
        code=Bytes("c8")
    )
    pre[Address(0xC900000000000000000000000000000000000000)] = Account(
        code=Bytes("c9")
    )
    pre[Address(0xCA00000000000000000000000000000000000000)] = Account(
        code=Bytes("ca")
    )
    pre[Address(0xCB00000000000000000000000000000000000000)] = Account(
        code=Bytes("cb")
    )
    pre[Address(0xCC00000000000000000000000000000000000000)] = Account(
        code=Bytes("cc")
    )
    pre[Address(0xCD00000000000000000000000000000000000000)] = Account(
        code=Bytes("cd")
    )
    pre[Address(0xCE00000000000000000000000000000000000000)] = Account(
        code=Bytes("ce")
    )
    pre[Address(0xCF00000000000000000000000000000000000000)] = Account(
        code=Bytes("cf")
    )
    pre[Address(0xD000000000000000000000000000000000000000)] = Account(
        code=Bytes("d0")
    )
    pre[Address(0xD100000000000000000000000000000000000000)] = Account(
        code=Bytes("d1")
    )
    pre[Address(0xD200000000000000000000000000000000000000)] = Account(
        code=Bytes("d2")
    )
    pre[Address(0xD300000000000000000000000000000000000000)] = Account(
        code=Bytes("d3")
    )
    pre[Address(0xD400000000000000000000000000000000000000)] = Account(
        code=Bytes("d4")
    )
    pre[Address(0xD500000000000000000000000000000000000000)] = Account(
        code=Bytes("d5")
    )
    pre[Address(0xD600000000000000000000000000000000000000)] = Account(
        code=Bytes("d6")
    )
    pre[Address(0xD700000000000000000000000000000000000000)] = Account(
        code=Bytes("d7")
    )
    pre[Address(0xD800000000000000000000000000000000000000)] = Account(
        code=Bytes("d8")
    )
    pre[Address(0xD900000000000000000000000000000000000000)] = Account(
        code=Bytes("d9")
    )
    pre[Address(0xDA00000000000000000000000000000000000000)] = Account(
        code=Bytes("da")
    )
    pre[Address(0xDB00000000000000000000000000000000000000)] = Account(
        code=Bytes("db")
    )
    pre[Address(0xDC00000000000000000000000000000000000000)] = Account(
        code=Bytes("dc")
    )
    pre[Address(0xDD00000000000000000000000000000000000000)] = Account(
        code=Bytes("dd")
    )
    pre[Address(0xDE00000000000000000000000000000000000000)] = Account(
        code=Bytes("de")
    )
    pre[Address(0xDF00000000000000000000000000000000000000)] = Account(
        code=Bytes("df")
    )
    pre[Address(0xE000000000000000000000000000000000000000)] = Account(
        code=Bytes("e0")
    )
    pre[Address(0xE100000000000000000000000000000000000000)] = Account(
        code=Bytes("e1")
    )
    pre[Address(0xE200000000000000000000000000000000000000)] = Account(
        code=Bytes("e2")
    )
    pre[Address(0xE300000000000000000000000000000000000000)] = Account(
        code=Bytes("e3")
    )
    pre[Address(0xE400000000000000000000000000000000000000)] = Account(
        code=Bytes("e4")
    )
    pre[Address(0xE500000000000000000000000000000000000000)] = Account(
        code=Bytes("e5")
    )
    pre[Address(0xE600000000000000000000000000000000000000)] = Account(
        code=Bytes("e6")
    )
    pre[Address(0xE700000000000000000000000000000000000000)] = Account(
        code=Bytes("e7")
    )
    pre[Address(0xE800000000000000000000000000000000000000)] = Account(
        code=Bytes("e8")
    )
    pre[Address(0xE900000000000000000000000000000000000000)] = Account(
        code=Bytes("e9")
    )
    pre[Address(0xEA00000000000000000000000000000000000000)] = Account(
        code=Bytes("ea")
    )
    pre[Address(0xEB00000000000000000000000000000000000000)] = Account(
        code=Bytes("eb")
    )
    pre[Address(0xEC00000000000000000000000000000000000000)] = Account(
        code=Bytes("ec")
    )
    pre[Address(0xED00000000000000000000000000000000000000)] = Account(
        code=Bytes("ed")
    )
    pre[Address(0xEE00000000000000000000000000000000000000)] = Account(
        code=Bytes("ee")
    )
    pre[Address(0xEF00000000000000000000000000000000000000)] = Account(
        code=Bytes("ef")
    )
    pre[Address(0xF000000000000000000000000000000000000000)] = Account(
        code=Bytes("f0")
    )
    pre[Address(0xF100000000000000000000000000000000000000)] = Account(
        code=Bytes("f1")
    )
    pre[Address(0xF200000000000000000000000000000000000000)] = Account(
        code=Bytes("f2")
    )
    pre[Address(0xF300000000000000000000000000000000000000)] = Account(
        code=Bytes("f3")
    )
    pre[Address(0xF400000000000000000000000000000000000000)] = Account(
        code=Bytes("f4")
    )
    pre[Address(0xF500000000000000000000000000000000000000)] = Account(
        code=Bytes("f5")
    )
    pre[Address(0xF600000000000000000000000000000000000000)] = Account(
        code=Bytes("f6")
    )
    pre[Address(0xF700000000000000000000000000000000000000)] = Account(
        code=Bytes("f7")
    )
    pre[Address(0xF800000000000000000000000000000000000000)] = Account(
        code=Bytes("f8")
    )
    pre[Address(0xF900000000000000000000000000000000000000)] = Account(
        code=Bytes("f9")
    )
    pre[Address(0xFA00000000000000000000000000000000000000)] = Account(
        code=Bytes("fa")
    )
    pre[Address(0xFB00000000000000000000000000000000000000)] = Account(
        code=Bytes("fb")
    )
    pre[Address(0xFC00000000000000000000000000000000000000)] = Account(
        code=Bytes("fc")
    )
    pre[Address(0xFD00000000000000000000000000000000000000)] = Account(
        code=Bytes("fd")
    )
    pre[Address(0xFE00000000000000000000000000000000000000)] = Account(
        code=Bytes("fe")
    )
    pre[Address(0xFF00000000000000000000000000000000000000)] = Account(
        code=Bytes("ff")
    )

    expect_entries_: list[dict] = [
        {
            "indexes": {},
            "network": [">=Magneto<Mystique"],
            "result": {
                sender: Account(nonce=1),
                contract_0: Account(
                    storage={
                        0: 1,
                        0x30: 1,
                        0x32: 1,
                        0x33: 1,
                        0x34: 1,
                        0x36: 1,
                        0x38: 1,
                        0x3A: 1,
                        0x3D: 1,
                        0x41: 1,
                        0x42: 1,
                        0x43: 1,
                        0x44: 1,
                        0x45: 1,
                        0x46: 1,
                        0x47: 1,
                        0x58: 1,
                        0x59: 1,
                        0x5A: 1,
                        0x5B: 1,
                        0x60: 1,
                        0x61: 1,
                        0x62: 1,
                        0x63: 1,
                        0x64: 1,
                        0x65: 1,
                        0x66: 1,
                        0x67: 1,
                        0x68: 1,
                        0x69: 1,
                        0x6A: 1,
                        0x6B: 1,
                        0x6C: 1,
                        0x6D: 1,
                        0x6E: 1,
                        0x6F: 1,
                        0x70: 1,
                        0x71: 1,
                        0x72: 1,
                        0x73: 1,
                        0x74: 1,
                        0x75: 1,
                        0x76: 1,
                        0x77: 1,
                        0x78: 1,
                        0x79: 1,
                        0x7A: 1,
                        0x7B: 1,
                        0x7C: 1,
                        0x7D: 1,
                        0x7E: 1,
                        0x7F: 1,
                        0x100: 1,
                    }
                ),
            },
        },
        {
            "indexes": {},
            "network": [">=Mystique<Spiral"],
            "result": {
                sender: Account(nonce=1),
                contract_0: Account(
                    storage={
                        0: 1,
                        0x30: 1,
                        0x32: 1,
                        0x33: 1,
                        0x34: 1,
                        0x36: 1,
                        0x38: 1,
                        0x3A: 1,
                        0x3D: 1,
                        0x41: 1,
                        0x42: 1,
                        0x43: 1,
                        0x44: 1,
                        0x45: 1,
                        0x46: 1,
                        0x47: 1,
                        0x48: 0,
                        0x58: 1,
                        0x59: 1,
                        0x5A: 1,
                        0x5B: 1,
                        0x60: 1,
                        0x61: 1,
                        0x62: 1,
                        0x63: 1,
                        0x64: 1,
                        0x65: 1,
                        0x66: 1,
                        0x67: 1,
                        0x68: 1,
                        0x69: 1,
                        0x6A: 1,
                        0x6B: 1,
                        0x6C: 1,
                        0x6D: 1,
                        0x6E: 1,
                        0x6F: 1,
                        0x70: 1,
                        0x71: 1,
                        0x72: 1,
                        0x73: 1,
                        0x74: 1,
                        0x75: 1,
                        0x76: 1,
                        0x77: 1,
                        0x78: 1,
                        0x79: 1,
                        0x7A: 1,
                        0x7B: 1,
                        0x7C: 1,
                        0x7D: 1,
                        0x7E: 1,
                        0x7F: 1,
                        0x100: 1,
                    }
                ),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        gas_limit=0x42C1D80,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
