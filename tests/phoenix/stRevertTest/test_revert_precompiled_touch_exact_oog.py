"""
Test RevertPrecompiledTouchExactOOG.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertPrecompiledTouchExactOOGFiller.json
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

from tests.atlantis.empty_account import EmptyAccount
from tests.ported_static.post_state_resolution import (
    resolve_expect_post,
)

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stRevertTest/RevertPrecompiledTouchExactOOGFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(32), ids="d{}".format)
@pytest.mark.parametrize("g", range(3), ids="g{}".format)
def test_revert_precompiled_touch_exact_oog(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int, g: int
) -> None:
    """Test RevertPrecompiledTouchExactOOG."""
    contract_0 = Address(0x0000000000000000000000000000000000000001)
    contract_1 = Address(0x0000000000000000000000000000000000000002)
    contract_2 = Address(0x0000000000000000000000000000000000000003)
    contract_3 = Address(0x0000000000000000000000000000000000000004)
    contract_4 = Address(0x0000000000000000000000000000000000000005)
    contract_5 = Address(0x0000000000000000000000000000000000000006)
    contract_6 = Address(0x0000000000000000000000000000000000000007)
    contract_7 = Address(0x0000000000000000000000000000000000000008)
    contract_8 = Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0x68795C4AA09D6F4ED3E5DEDDF8C2AD3049A601DA),
        difficulty=0x20000,
        gas_limit=0x3D37EF,
        number=1,
        timestamp=0x3E8,
    )

    pre[contract_0] = EmptyAccount()
    pre[contract_1] = EmptyAccount()
    pre[contract_2] = EmptyAccount()
    pre[contract_3] = EmptyAccount()
    pre[contract_4] = EmptyAccount()
    pre[contract_5] = EmptyAccount()
    pre[contract_6] = EmptyAccount()
    pre[contract_7] = EmptyAccount()
    pre[Address(0x1000000000000000000000000000000000000000)] = Account(
        code=Bytes("60006000600060006000365af100")
    )
    pre[Address(0x2000000000000000000000000000000000000000)] = Account(
        code=Bytes("6000600060006000365af400")
    )
    pre[Address(0x3000000000000000000000000000000000000000)] = Account(
        code=Bytes("60006000600060006000365af200")
    )
    pre[Address(0x4000000000000000000000000000000000000000)] = Account(
        code=Bytes("6000600060006000365afa00")
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)
    pre[contract_8] = Account(code=Bytes("60006000602035600060006000355af200"))

    tx_data = [
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000008"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000020000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000008"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000030000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000008"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000002"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000003"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000004"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000005"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000006"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000007"  # noqa: E501
        ),
        Bytes(
            "00000000000000000000000040000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000008"  # noqa: E501
        ),
    ]
    tx_gas = [0x57E4, 0x1D4C0, 0x10D88]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 8, 16, 24], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [1, 9, 17, 25], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [2, 10, 18, 26], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [3, 11, 19, 27], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [4, 12, 20, 28], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [5, 13, 21, 29], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [6, 14, 22, 30], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [7, 15, 23, 31], "gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [8, 16], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [0, 24], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [9, 17], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [1, 25], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_1: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [10, 18], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [2, 26], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_2: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [11, 19], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [3, 27], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_3: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [12, 20], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [4, 28], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_4: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [13, 21], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [5, 29], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_5: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [14, 22], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [6, 30], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_6: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"data": [15, 23], "gas": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [7, 31], "gas": 2},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account(nonce=0),
            },
        },
        {
            "indexes": {"data": [7, 31], "gas": 1},
            "network": [">=Phoenix"],
            "result": {
                contract_7: Account.NONEXISTENT,
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, g, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_8,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=tx_gas[g],
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
