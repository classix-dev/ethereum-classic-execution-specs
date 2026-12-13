"""
Puts the given data into the ECPAIRING precompile.

Ported from:
src/GeneralStateTestsFiller/stZeroKnowledge/ecpairing_three_point_match_1Filler.json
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

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stZeroKnowledge/ecpairing_three_point_match_1Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(4), ids="g{}".format)
def test_ecpairing_three_point_match_1(
    state_test: StateTestFiller, pre: Alloc, g: int
) -> None:
    """Puts the given data into the ECPAIRING precompile."""
    contract_0 = Address(0x0000000000000000000000000000000000000001)
    contract_1 = Address(0x0000000000000000000000000000000000000002)
    contract_2 = Address(0x0000000000000000000000000000000000000003)
    contract_3 = Address(0x0000000000000000000000000000000000000004)
    contract_4 = Address(0x0000000000000000000000000000000000000005)
    contract_5 = Address(0x0000000000000000000000000000000000000006)
    contract_6 = Address(0x0000000000000000000000000000000000000007)
    contract_7 = Address(0x0000000000000000000000000000000000000008)
    contract_8 = Address(0x10A1C1CB95C92EC31D3F22C66EEF1D9F3F258C6B)
    contract_9 = Address(0x13CBB8D99C6C4E0F2728C7D72606E78A29C4E224)
    contract_10 = Address(0x24143873E0E0815FDCBCFFDBE09C979CBF9AD013)
    coinbase = Address(0x3535353535353535353535353535353535353535)
    contract_11 = Address(0x598443F1880EF585B21F1D7585BD0577402861E5)
    contract_12 = Address(0x77DB2BEBBA79DB42A978F896968F4AFCE746EA1F)
    contract_13 = Address(0x7D577A597B2742B498CB5CF0C26CDCD726D39E6E)
    contract_14 = Address(0x90F0B1EBBBA1C1936AFF7AAF20A7878FF9E04B6C)
    contract_15 = Address(0xC305C901078781C232A2A521C2AF7980F8385EE9)
    contract_16 = Address(0xDCECEAF3FC5C0A63D195D69B1A90011B7B19650D)
    contract_17 = Address(0xE0FC04FA2D34A66B779FD5CEE748268032A146C0)
    sender = EOA(
        key=0x044852B2A670ADE5407E78FB2863C51DE9FCB96542A07186FE3AEDA6BB8A116D
    )
    code_0 = Bytes(
        "600035601c52740100000000000000000000000000000000000000006020526fffffffffffffffffffffffffffffffff6040527fffffffffffffffffffffffffffffffff000000000000000000000000000000016060527402540be3fffffffffffffffffffffffffdabf41c006080527ffffffffffffffffffffffffdabf41c00000000000000000000000002540be40060a0526330c8d1da600051141561012c576107806004356004013511151558576004356004013560200160043560040161014037602061092061014051610160600060086305f5e0fff11558576020610900526109006040806109608284600060046018f150505061096080516020820120905060005561096060206020820352604081510160206001820306601f820103905060208203f350005b"  # noqa: E501
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0x5F5E100,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = Account(balance=1)
    pre[contract_1] = Account(balance=1)
    pre[contract_2] = Account(balance=1)
    pre[contract_3] = Account(balance=1)
    pre[contract_4] = Account(balance=1)
    pre[contract_5] = Account(balance=1)
    pre[contract_6] = Account(balance=1)
    pre[contract_7] = Account(balance=1)
    pre[contract_8] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_9] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_10] = Account(balance=0xDE0B6B3A7640000)
    pre[coinbase] = Account(balance=0x42F15B)
    pre[contract_11] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_12] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_13] = Account(balance=0xDE0B6B3A7640000)
    pre[sender] = Account(balance=0xDE0B6B3A7210EA5, nonce=0x12)
    pre[contract_14] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_15] = Account(
        nonce=1,
        code=code_0,
        storage={
            0: 0xB10E2D527612073B26EECDFD717E6A320CF44B4AFAC2B0732D9FCBE2B7FA0CF6,  # noqa: E501
        },
    )
    pre[contract_16] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_17] = Account(balance=0xDE0B6B3A7640000)

    tx_gas = [0x653A8, 0x15F90, 0x1ADB0, 0x30D40]

    tx = Transaction(
        sender=sender,
        to=contract_15,
        nonce=0x12,
        gas_price=0xA,
        data=Bytes(
            "30c8d1da00000000000000000000000000000000000000000000000000000000000000200000000000000000000000000000000000000000000000000000000000000240105456a333e6d636854f987ea7bb713dfd0ae8371a72aea313ae0c32c0bf10160cf031d41b41557f3e7e3ba0c51bebe5da8e6ecd855ec50fc87efcdeac168bcc0476be093a6d2b4bbf907172049874af11e1b6267606e00804d3ff0037ec57fd3010c68cb50161b7d1d96bb71edfec9880171954e56871abf3d93cc94d745fa114c059d74e5b6c4ec14ae5864ebe23a71781d86c29fb8fb6cce94f70d3de7a2101b33461f39d9e887dbb100f170a2345dde3c07e256d1dfa2b657ba5cd030427000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000021a2c3013d2ea92e13c800cde68ef56a294b883f6ac35d25f587c09b1b3c635f7290158a80cd3d66530f74dc94c94adb88f5cdb481acca997b6e60071f08a115f2f997f3dbd66a7afe07fe7862ce239edba9e05c5afff7f8a1259c9733b2dfbb929d1691530ca701b4a106054688728c9972c8512e9789e9567aae23e302ccd75000000000000000000000000000000000000000000000000000000000000000100000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"  # noqa: E501
        ),
        gas_limit=tx_gas[g],
    )
    post = {
        contract_0: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_1: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_2: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_3: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_4: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_5: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_6: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_7: Account(storage={}, code=b"", balance=1, nonce=0),
        contract_8: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_9: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_10: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        coinbase: Account(storage={}, code=b"", nonce=0),
        contract_11: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_12: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_13: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        sender: Account(storage={}, code=b"", nonce=0x13),
        contract_14: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_15: Account(
            storage={
                0: 0xB10E2D527612073B26EECDFD717E6A320CF44B4AFAC2B0732D9FCBE2B7FA0CF6,  # noqa: E501
            },
            code=code_0,
            balance=0,
            nonce=1,
        ),
        contract_16: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
        contract_17: Account(
            storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
        ),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
