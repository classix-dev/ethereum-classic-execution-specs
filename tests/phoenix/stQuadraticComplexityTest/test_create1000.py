"""
Test Create1000.

Ported from:
src/GeneralStateTestsFiller/stQuadraticComplexityTest/Create1000Filler.json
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
        "src/GeneralStateTestsFiller/stQuadraticComplexityTest/Create1000Filler.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_create1000(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Test Create1000."""
    contract_0 = Address(0x010D8B0816E30FF51BA07678C64B272CDEDDB807)
    contract_1 = Address(0x014830FE159F418212E5C39B4B2E2DDC7B295395)
    contract_2 = Address(0x0C6A8F1BF692CB9E4F9D9C5A2785D58EDFD42457)
    contract_3 = Address(0x198D23BEDD1A9FDBD4ADB5760930F6877F5D142F)
    contract_4 = Address(0x266C09580D28C1C576E5C6B9ADC926BE1FECFFB1)
    contract_5 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
    contract_6 = Address(0xE5DC2E5B40069A91F688E56EA8D12149C5480B42)
    contract_7 = Address(0xFDBD2625737DF76E194C99994BE160C5F8248DAD)
    contract_8 = Address(0xFFF043ABCBF2B0972C1DCA19B2BA3CD682F10E90)
    sender = EOA(
        key=0x45A915E4D060149EB4365960E6A7A45F334393093061116B197E3240065FF2D8
    )

    env = Environment(
        fee_recipient=Address(0xB94F5374FCE5EDBC8E2A8697C15331677E6EBF0B),
        difficulty=0x20000,
        gas_limit=0x200999600,
        number=1,
        timestamp=0x3E8,
    )

    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF)
    pre[contract_5] = Account(
        balance=0xFFFFFFFFFFFFF,
        code=Bytes(
            "5b6103e8608051101560235761c35060006001f06000556001608051016080526000565b60805160015500"  # noqa: E501
        ),
    )

    tx_gas = [0x249F0, 0xEE6B280]
    expect_entries_: list[dict] = [
        {
            "indexes": {"gas": 0},
            "network": [">=Phoenix"],
            "result": {
                contract_0: Account.NONEXISTENT,
                contract_1: Account.NONEXISTENT,
                contract_2: Account.NONEXISTENT,
                contract_3: Account.NONEXISTENT,
                contract_4: Account.NONEXISTENT,
                contract_5: Account(storage={0: 0, 1: 0}, nonce=0),
                contract_6: Account.NONEXISTENT,
                contract_7: Account.NONEXISTENT,
                contract_8: Account.NONEXISTENT,
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix<Spiral"],
            "result": {
                contract_0: Account(storage={}, code=b"", balance=1, nonce=1),
                contract_1: Account(storage={}, code=b"", balance=1, nonce=1),
                Address(0x0443D33CBEFCFB9DEDD1885B4C58B06CB1BB0C09): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                contract_2: Account(storage={}, code=b"", balance=1, nonce=1),
                contract_3: Account(storage={}, code=b"", balance=1, nonce=1),
                contract_4: Account(storage={}, code=b"", balance=1, nonce=1),
                Address(0x38382E1EC7BF834F328FEB3170293B1AE558AED0): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x49198360B42D89332F8CC121182E071493045C40): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x69EADA7F1D77FF9BF9C789D44990F9141E39D71F): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x901CC1C13F30EB2FC6DE17BA1867DCC8C1561D46): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                contract_5: Account(
                    storage={
                        0: 0x7981FA24B134DEB51D71D250D7B0D9E33C8C5457,
                        1: 0x3E8,
                    },
                    balance=0xFFFFFFFFFFC21,
                    nonce=0x3E8,
                ),
                Address(0xCB78DE6453FE67AC38868AC60825F0288E509167): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xDE8AE395BAFE56C8968A2CEC0567EC2562598189): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                contract_6: Account(storage={}, code=b"", balance=1, nonce=1),
                contract_7: Account(storage={}, code=b"", balance=1, nonce=1),
                contract_8: Account(storage={}, code=b"", balance=1, nonce=1),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_5,
        gas_price=0xA,
        gas_limit=tx_gas[g],
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
