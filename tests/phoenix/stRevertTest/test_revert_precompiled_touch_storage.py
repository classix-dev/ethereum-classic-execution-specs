"""
Test RevertPrecompiledTouch_storage.

Ported from:
src/GeneralStateTestsFiller/stRevertTest/RevertPrecompiledTouch_storageFiller.json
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
        "src/GeneralStateTestsFiller/stRevertTest/RevertPrecompiledTouch_storageFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("d", range(4), ids="d{}".format)
def test_revert_precompiled_touch_storage(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, d: int
) -> None:
    """Test RevertPrecompiledTouch_storage."""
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

    pre[contract_0] = Account(storage={0: 1})
    pre[contract_1] = Account(storage={0: 1})
    pre[contract_2] = Account(storage={0: 1})
    pre[contract_3] = Account(storage={0: 1})
    pre[contract_4] = Account(storage={0: 1})
    pre[contract_5] = Account(storage={0: 1})
    pre[contract_6] = Account(storage={0: 1})
    pre[contract_7] = Account(storage={0: 1})
    pre[Address(0x1000000000000000000000000000000000000000)] = Account(
        code=Bytes(
            "60006000600060006000600161c350f15060006000600060006000600261c350f15060006000600060006000600361c350f15060006000600060006000600461c350f15060006000600060006000600561c350f15060006000600060006000600661c350f15060006000600060006000600761c350f15060006000600060006000600861c350f1505a6001555a6002555a60035500"  # noqa: E501
        ),
    )
    pre[Address(0x2000000000000000000000000000000000000000)] = Account(
        code=Bytes(
            "6000600060006000600161c350f4506000600060006000600261c350f4506000600060006000600361c350f4506000600060006000600461c350f4506000600060006000600561c350f4506000600060006000600661c350f4506000600060006000600761c350f4506000600060006000600861c350f4505a6001555a6002555a60035500"  # noqa: E501
        ),
    )
    pre[Address(0x3000000000000000000000000000000000000000)] = Account(
        code=Bytes(
            "60006000600060006000600161c350f25060006000600060006000600261c350f25060006000600060006000600361c350f25060006000600060006000600461c350f25060006000600060006000600561c350f25060006000600060006000600661c350f25060006000600060006000600761c350f25060006000600060006000600861c350f2505a6001555a6002555a60035500"  # noqa: E501
        ),
    )
    pre[Address(0x4000000000000000000000000000000000000000)] = Account(
        code=Bytes(
            "6000600060006000600161c350fa506000600060006000600261c350fa506000600060006000600361c350fa506000600060006000600461c350fa506000600060006000600561c350fa506000600060006000600661c350fa506000600060006000600761c350fa506000600060006000600861c350fa505a6001555a6002555a60035500"  # noqa: E501
        ),
    )
    pre[sender] = Account(balance=0xDE0B6B3A7640000, nonce=1)
    pre[contract_8] = Account(code=Bytes("600060006000600060006000355af200"))

    tx_data = [
        Bytes(
            "0000000000000000000000001000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000002000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000003000000000000000000000000000000000000000"
        ),
        Bytes(
            "0000000000000000000000004000000000000000000000000000000000000000"
        ),
    ]
    expect_entries_: list[dict] = [
        {
            "indexes": {"data": [0, 3]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1}),
                contract_1: Account(storage={0: 1}),
                contract_2: Account.NONEXISTENT,
                contract_3: Account(storage={0: 1}),
                contract_4: Account(storage={0: 1}),
                contract_5: Account(storage={0: 1}),
                contract_6: Account(storage={0: 1}),
                contract_7: Account(storage={0: 1}),
            },
        },
        {
            "indexes": {"data": [1, 2]},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account(storage={0: 1}),
                contract_1: Account(storage={0: 1}),
                contract_2: Account(storage={0: 1}),
                contract_3: Account(storage={0: 1}),
                contract_4: Account(storage={0: 1}),
                contract_5: Account(storage={0: 1}),
                contract_6: Account(storage={0: 1}),
                contract_7: Account(storage={0: 1}),
            },
        },
    ]
    post, error = resolve_expect_post(expect_entries_, d, 0, 0, fork)

    tx = Transaction(
        sender=sender,
        to=contract_8,
        nonce=1,
        gas_price=0xA,
        data=tx_data[d],
        gas_limit=0x186A0,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
