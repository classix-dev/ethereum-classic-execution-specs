"""
Test Create1000Byzantium.

Ported from:
src/GeneralStateTestsFiller/stQuadraticComplexityTest/Create1000ByzantiumFiller.json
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
        "src/GeneralStateTestsFiller/stQuadraticComplexityTest/Create1000ByzantiumFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
@pytest.mark.parametrize("g", range(2), ids="g{}".format)
def test_create1000_byzantium(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, g: int
) -> None:
    """Test Create1000Byzantium."""
    contract_0 = Address(0x010D8B0816E30FF51BA07678C64B272CDEDDB807)
    contract_1 = Address(0xBBBF5374FCE5EDBC8E2A8697C15331677E6EBF0B)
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
    pre[contract_1] = Account(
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
            },
        },
        {
            "indexes": {"gas": 1},
            "network": [">=Phoenix<Spiral"],
            "result": {
                contract_0: Account(storage={}, code=b"", balance=1, nonce=1),
                Address(0x014830FE159F418212E5C39B4B2E2DDC7B295395): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x0198014BAB0C420093975C147DE1D795B02A6667): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x01A763E7767B586A82D994DFB37611DB8CCD1911): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x01E329FD650BC9F99B371AA50CD4743FF25E47DD): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x04CD429F6C5242CC74BFE335B56B68B512BF6426): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x0D42D597A7098B78040361CD713BD95EE5BB84C5): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x199F034ABB3009F0AB4C98BC5B1953F5E2CF00DB): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x2390B52E7C23284E27956AAFC67FE7B79EBCD30A): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x3267DAD9B9E4A733E7A84E967C98C98F5F448A06): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x4121EE49B4E406AC1E1949B79E1359F8DCEC6983): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x56CFAFA62000E9B801B4119A01DD711180FA9E3A): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x6CA9A51627995A321981F06E6110BDE0A4C759D8): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x76333AEE952287D0C76CBD4CF6CFD25766D08A35): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x89ED59CA181BA3ED5704C8DC9E349B2EE2BB1FD2): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0x97DD832EB719F5B15FAE5065C29CDAFEC99D1C41): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xAA6ABEAC0BF58CE8EF3F0D9ED85391463CA15DE9): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xBBBCF533BFCF4F82D07D07FEDEA2641EFDD8D4BA): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                contract_1: Account(
                    storage={
                        0: 0x7981FA24B134DEB51D71D250D7B0D9E33C8C5457,
                        1: 0x3E8,
                    },
                    balance=0xFFFFFFFFFFC21,
                    nonce=0x3E8,
                ),
                Address(0xCCC8AAC532FC1658A59EE8F21ECF5561F805C00F): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xDDE85D05080E22C8C0C2348DA0CFCBF78E678C17): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xECCC01B1257F072A2D2EEE0AABF60B20C2B478E1): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xF54DC1C13B33A9D30F5D5BCBCF473318D47E0FF2): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
                Address(0xFFF043ABCBF2B0972C1DCA19B2BA3CD682F10E90): Account(
                    storage={}, code=b"", balance=1, nonce=1
                ),
            },
        },
    ]
    try:
        post, error = resolve_expect_post(expect_entries_, 0, g, 0, fork)
    except ValueError:
        pytest.skip("No expectation for this fork and these indexes.")

    tx = Transaction(
        sender=sender,
        to=contract_1,
        gas_price=0xA,
        gas_limit=tx_gas[g],
        value=0xA,
        error=error,
    )

    state_test(env=env, pre=pre, post=post, tx=tx)
