"""
Ori Pomerantz qbzzt1@gmail.com.

Ported from:
src/GeneralStateTestsFiller/stPreCompiledContracts/blake2BFiller.yml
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
    ["src/GeneralStateTestsFiller/stPreCompiledContracts/blake2BFiller.yml"]
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(26), ids="d{}".format)
def test_blake2_b(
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
        gas_limit=0xFF112233445566,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_0] = Account(
        code=Bytes(
            "60043560243560d5826000811461005d5760018114610066576002811461010957600381146101a8576004811461024557600581146102e1576006811461037e576007811461041b57600881146104b85760098114610558576105f1565b600091506105f1565b60d491507d0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f3a6000527ff54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e13196020527fcde05b616263000000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527c030000000000000000000000000000000100000000000000000000000060c0526105f1565b60d691507b0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d6000527f5f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e6020527f1319cde05b61626300000000000000000000000000000000000000000000000060405260006060526000608052600060a0527a03000000000000000000000000000000010000000000000000000060c0526105f1565b7c0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000002000000000000000000000060c0526105f1565b7b48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000001000000000000000000000060c0526105f1565b7c0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000001000000000000000000000060c0526105f1565b7c0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000000000000000000000000000060c0526105f1565b7c0148c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000001000000000000000000000060c0526105f1565b7fffffffff48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000001000000000000000000000060c0526105f1565b7c0c48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162636465000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0500000000000000000000000000000001000000000000000000000060c0525b50600f8311156106be577b48c9bdf267e6096a3ba7ca8485ae67bb2bf894fe72f36e3cf1361d5f6000527f3af54fa5d182e6ad7f520e511f6c3e2b8c68059b6bbd41fbabd9831f79217e136020527f19cde05b6162630000000000000000000000000000000000000000000000000060405260006060526000608052600060a0527b0300000000000000000000000000000001000000000000000000000060c05263ff000000831660181c60005362ff0000831660101c60015361ff00831660081c60025360ff83166003535b60008211156106e7575b60008211156106e6578160600182604401536001820391505b6106c8565b5b6040610200826000600060095af180600055610200516001556102205160025550505050"  # noqa: E501
        ),
    )

    tx_data = [
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000009"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000020"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000040"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000080"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000100"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000200"  # noqa: E501
        ),
        Bytes(
            "693c61390000000000000000000000000000000000000000000000000000000000000400"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000400000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000800000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000001000000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000004000000000000000000000000000000000000000000000000000000000000000010"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000078"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000000078"  # noqa: E501
        ),
        Bytes(
            "1a8451e600000000000000000000000000000000000000000000000000000000000000400000000000000000000000000000000000000000000000000000000000000078"  # noqa: E501
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 1, 2, 3]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 0, 1: 0, 2: 0}),
            },
        },
        {
            "indexes": {"data": 4},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x8C9BCF367E6096A3BA7CA8485AE67BB2BF894FE72F36E3CF1361D5F3AF54FA5,  # noqa: E501
                        2: 0xD282E6AD7F520E511F6C3E2B8C68059B9442BE0454267CE079217E1319CDE05B,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 5},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xBA80A53F981C4D0D6A2797B69F12F6E94C212F14685AC4B74B12BB6FDBFFA2D1,  # noqa: E501
                        2: 0x7D87C5392AAB792DC252D5DE4533CC9518D38AA8DBF1925AB92386EDD4009923,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 6},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x75AB69D3190A562C51AEF8D88F1C2775876944407270C42C9844252C26D28752,  # noqa: E501
                        2: 0x98743E7F6D5EA2F2D3E8D226039CD31B4E426AC4F2D3D666A610C2116FDE4735,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 7},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xB63A380CB2897D521994A85234EE2C181B5F844D2C624C002677E9703449D2FB,  # noqa: E501
                        2: 0xA551B3A8333BCDF5F2F7E08993D53923DE3D64FCC68C034E717B9293FED7A421,  # noqa: E501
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
                        0: 1,  # noqa: E501
                        1: 0xF3E89A60EC4B0B1854744984E421D22B82F181BD4601FB9B1726B2662DA61C29,  # noqa: E501
                        2: 0xDFF09E75814ACB2639FD79E56616E55FC135F8476F0302B3DC8D44E082EB83A8,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 9},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xA8EF8236E5F48A74AF375DF15681D128457891C1CC4706F30747B2D40300B2F4,  # noqa: E501
                        2: 0x9D19F80FBD0945FD87736E1FC1FF10A80FD85A7AA5125154F3AAA3789DDFF673,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 10},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xBC5E888ED71B546DA7B1506179BDD6C184A6410C40DE33F9C330207417797889,  # noqa: E501
                        2: 0x5DBE74144468AEFE5C2AFCE693C62DBCA99E5E076DD467FE90A41278B16D691E,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 11},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x74097AE7B16FFD18C742AEE5C55DC89D54B6F1A8A19E6139CCFB38AFBA56B6B0,  # noqa: E501
                        2: 0x2CC35C441C19C21194FEFB6841E72202F7C9D05EB9C3CFD8F94C67AA77D473C1,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 12},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xD82C6A670DC90AF9D7F77644EACBEDDFED91B760C65C927871784ABCEAAB3F81,  # noqa: E501
                        2: 0x3759733A1736254FB1CFC515DBFEE467930955AF56E27EE435F836FC3E65969F,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 13},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x5D6FF04D5EBAEE5687D634613AB21E9A7D36F782033C74F91D562669AAF9D592,  # noqa: E501
                        2: 0xC86346CB2DF390243A952834306B389E656876A67934E2C023BCE4918A016D4E,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 14},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xA2C1EB780A6E1249156FE0751E5D4687EA9357B0651C78DF660AB004CB477363,  # noqa: E501
                        2: 0x6298BBBC683E4A0261574B6D857A6A99E06B2EEA50B16F86343D2625FF222B98,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 15},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x689419D2BF32B5A9901A2C733B9946727026A60D8773117EABB35F04A52CDCF1,  # noqa: E501
                        2: 0xB8FB4473454CF03D46C36A10B3F784AAE4DC80A24424960E66A8AD5A8C2BFB30,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 16},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x68790CA7594DD6FC28F0A86B7DDCE0A225A8EA8FC2637F910EB71F6E54D9F8FA,  # noqa: E501
                        2: 0x3E6302691015F11B15B755076D316823E6CE2EE4DD4AEF60EFC9189F6BD21BFD,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 17},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xCF087B9B6AE026D358A13C577A04A4AF4E65293BE70B7CB2A7E00BD1317440AF,  # noqa: E501
                        2: 0x94B896BCA7C282001AEB86CC307973096917897EADC97ED8EEFB0D2B3C309A8B,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 18},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xAFD469613835AD3C75A54CD3087160EB308F5D6CD2151F1490F51B182DC5D130,  # noqa: E501
                        2: 0x16428BF21E474E2921023BBEEC971429210A51F0B63741583B0153FE8F6C27B6,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 19},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x94E963DCAA85D33DAD6C0043B6700F5E227A2D8BED804BD16970E64FA6F1E163,  # noqa: E501
                        2: 0x7399239BCDDF968612C8C9BA953D9B173575C31EF269C3A8721CB9BF1C02012,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 20},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x7476F1F8E159B30B156B0E9FFFBAEE5BADBB45ABB488EA9CFA04F60D3A096408,  # noqa: E501
                        2: 0x7535A649E438BA993F03CFC0D8D8676A792030A996B6A6FDE5C29108B6BFB871,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 21},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xA65AADBF393AAD57C4B06D6471134C5C01002C23DFE8290E115E024E05BC1BF1,  # noqa: E501
                        2: 0x84D1651DE54A83902ED582CB8F2BA381C69687CCEAECEA0CD8FE5529F86686E,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 22},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0xBC112BE5618B20D24BE64C9E1C6EFD63FEA38CC79D53692FAD6568B16E953EB6,  # noqa: E501
                        2: 0x128C1EC8FFAF9A2D69E3CB043D6E11E1C7AFD48573311052B6E7EC0960371186,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 23},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x7DF6F69476A03AE29E944814846460B058D1762FFFE77F938EA723D1033DE0D5,  # noqa: E501
                        2: 0xBB1F8234BD73AFAF955622FA2CDDE95594577A8D53191908EB69B316A53C985B,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 24},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x38DFB111DB6C59C39C9BEA26C8C872620D89DEC22FD7DA93C47D0708A3973F52,  # noqa: E501
                        2: 0x2858FD9C60FAE53F366D7E2820040A8662B336DE6D859764F20747ACBB8999FE,  # noqa: E501
                    },
                ),
            },
        },
        {
            "indexes": {"data": 25},
            "network": [">=Magneto"],
            "result": {
                contract_0: Account(
                    storage={
                        0: 1,  # noqa: E501
                        1: 0x59C7C9896CDC9FDA0A77BD41ADBA14BDD6CB47CBBD7C338482F5382D7BE16AC4,  # noqa: E501
                        2: 0x4A2DDFE6833BF9A15737DD66469D2D0495D39A9CB3C8ED93152684D92A74F8BC,  # noqa: E501
                    },
                ),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_0,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0xF000000000,
        value=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
