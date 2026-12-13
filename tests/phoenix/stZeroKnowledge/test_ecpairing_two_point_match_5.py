"""
Puts the given data into the ECPAIRING precompile.

Ported from:
src/GeneralStateTestsFiller/stZeroKnowledge/ecpairing_two_point_match_5Filler.json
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
from execution_testing.forks import Fork

from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stZeroKnowledge/ecpairing_two_point_match_5Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(4), ids="g{}".format)
def test_ecpairing_two_point_match_5(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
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
    pre[coinbase] = Account(balance=0x3E633A)
    pre[contract_11] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_12] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_13] = Account(balance=0xDE0B6B3A7640000)
    pre[sender] = Account(balance=0xDE0B6B3A7259CC6, nonce=0x11)
    pre[contract_14] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_15] = Account(
        nonce=1,
        code=code_0,
        storage={
            0: 0x290DECD9548B62A8D60345A988386FC84BA6BC95484008F6362F93160EF3E563,  # noqa: E501
        },
    )
    pre[contract_16] = Account(balance=0xDE0B6B3A7640000)
    pre[contract_17] = Account(balance=0xDE0B6B3A7640000)

    tx_gas = [0x4E7A8, 0x15F90, 0x1ADB0, 0x222E0]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": 0, "gas": 0, "value": 0},
            "network": [">=Phoenix"],
            "result": {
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
                sender: Account(storage={}, code=b"", nonce=0x12),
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
            },
        },
        {
            "indexes": {"data": 0, "gas": [1, 2, 3], "value": 0},
            "network": [">=Phoenix"],
            "result": {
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
                sender: Account(storage={}, code=b"", nonce=0x12),
                contract_14: Account(
                    storage={}, code=b"", balance=0xDE0B6B3A7640000, nonce=0
                ),
                contract_15: Account(
                    storage={
                        0: 0x290DECD9548B62A8D60345A988386FC84BA6BC95484008F6362F93160EF3E563,  # noqa: E501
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
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_15,
        nonce=0x11,
        gas_price=0xA,
        data=Bytes(
            "30c8d1da0000000000000000000000000000000000000000000000000000000000000020000000000000000000000000000000000000000000000000000000000000018000000000000000000000000000000000000000000000000000000000000000010000000000000000000000000000000000000000000000000000000000000002000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000198e9393920d483a7260bfb731fb5d25f1aa493335a9e71297e485b7aef312c21800deef121f1e76426a00665e5c4479674322d4f75edadd46debd5cd992f6ed090689d0585ff075ec9e99ad690c3395bc4b313370b38ef355acdadcd122975b12c85ea5db8c6deb4aab71808dcb408fe3d1e7690c43d37b4ce6cc0166fa7daa"  # noqa: E501
        ),
        gas_limit=tx_gas[g],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
