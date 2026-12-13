"""
Test vitalikTransactionTest.

Ported from:
src/GeneralStateTestsFiller/stEIP158Specific/vitalikTransactionTestFiller.json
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

from tests.atlantis.empty_account import EmptyAccount

REFERENCE_SPEC_GIT_PATH = "N/A"
REFERENCE_SPEC_VERSION = "N/A"


@pytest.mark.ported_from(
    [
        "src/GeneralStateTestsFiller/stEIP158Specific/vitalikTransactionTestFiller.json"
    ]  # noqa: E501
)
@pytest.mark.valid_from("Phoenix")
@pytest.mark.pre_alloc_mutable
def test_vitalik_transaction_test(
    state_test: StateTestFiller, pre: Alloc
) -> None:
    """Test vitalikTransactionTest."""
    coinbase = Address(0x2ADC25665018AA1FE0E6BC666DAC8FC2697FF9BA)
    contract_0 = Address(0xEE098E6C2A43D9E2C04F08F0C3A87B0BA59079D4)
    sender = EOA(
        key=0xC85EF7D79691FE79573B1A7064C19C1A9819EBDBD1FAAAB1A8EC92344438AAF4
    )

    env = Environment(
        fee_recipient=coinbase,
        difficulty=0x20000,
        gas_limit=0x989680,
        number=1,
        timestamp=0x3E8,
    )

    pre[coinbase] = Account(nonce=1)
    pre[sender] = Account(balance=0xFFFFFFFFFFFFFFFFFFFF, nonce=0x14F)
    pre[contract_0] = EmptyAccount()

    tx = Transaction(
        sender=sender,
        to=None,
        nonce=0x14F,
        gas_price=0xA,
        data=Bytes(
            "6000607f5359610043806100135939610056566c010000000000000000000000007fee098e6c2a43d9e2c04f08f0c3a87b0ba59079d4d53532071d6cd0cb86facd5605ff6100008061003f60003961003f565b6000f35b816000f0905050596100718061006c59396100dd5661005f8061000e60003961006d566000603f5359610043806100135939610056566c010000000000000000000000007fee098e6c2a43d9e2c04f08f0c3a87b0ba59079d4d53532071d6cd0cb86facd5605ff6100008061003f60003961003f565b6000f35b816000f0905050fe5b6000f35b816000f0905060405260006000600060006000604051620249f0f15061000080610108600039610108565b6000f3"  # noqa: E501
        ),
        gas_limit=0x1FFFFF,
    )
    post = {
        Address(0x1BC78AE0E5EC5CB439F1D5355D6F90D38343E109): Account(
            storage={}, code=b"", nonce=3
        ),
        coinbase: Account(storage={}, code=b"", nonce=1),
        Address(0x51F9D7F98E997BDD6BEBDE4C2DD27BE8C99303AA): Account(
            storage={},
            code=Bytes(
                "6000603f5359610043806100135939610056566c010000000000000000000000007fee098e6c2a43d9e2c04f08f0c3a87b0ba59079d4d53532071d6cd0cb86facd5605ff6100008061003f60003961003f565b6000f35b816000f0905050fe"
            ),
            balance=0,
            nonce=1,
        ),
        sender: Account(storage={}, code=b"", nonce=0x150),
        contract_0: Account(storage={}, code=b"", balance=0, nonce=0),
    }

    state_test(env=env, pre=pre, post=post, tx=tx)
