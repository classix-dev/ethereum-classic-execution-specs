"""
Transactions of Wasp: types 0, 1, 2 and 4 (ECIP-1132). Blob transactions
(EIP-4844, type 3) are not adopted, nor the gas limit cap of EIP-7825 or
the calldata floor of EIP-7623.

The fee market and set code transactions are tested in `test_fee_market.py`
and `test_activation.py`, and in the EELS suites of EIP-1559 and EIP-7702.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    AuthorizationTuple,
    Block,
    BlockchainTestFiller,
    Bytes,
    Hash,
    Header,
    Op,
    Transaction,
    TransactionException,
)


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
def test_blob_transaction_invalid(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """A block with a type 3 transaction is invalid."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        ty=3,
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=1,
        max_fee_per_blob_gas=1,
        blob_versioned_hashes=[Hash(b"\x01" + b"\x00" * 31)],
        error=TransactionException.TYPE_3_TX_PRE_FORK,
    )
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[tx],
                exception=TransactionException.TYPE_3_TX_PRE_FORK,
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.valid_from("Wasp")
def test_gas_limit_above_eip7825_cap(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A transaction with a gas limit of 2**24 + 1, above the cap of EIP-7825,
    is valid in a block with room for it, and uses only what it needs.
    """
    sender = pre.fund_eoa(amount=10**18)
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=sender, to=recipient, value=1, gas_limit=2**24 + 1, gas_price=1
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], header_verify=Header(gas_used=21_000))],
        post={
            sender: Account(nonce=1, balance=10**18 - 1 - 21_000),
            recipient: Account(balance=1),
        },
    )


CALLDATA = Bytes(b"\xff" * 100)
"""Calldata of 100 nonzero bytes."""

CALLDATA_GAS = 21_000 + 16 * 100
"""
The gas used by a transfer with `CALLDATA` to an account without code,
22,600. The calldata floor of EIP-7623 would be 21,000 + 10 * 4 * 100 =
25,000.
"""


@pytest.mark.valid_from("Wasp")
def test_no_calldata_floor(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A transfer with 100 nonzero bytes of calldata and a gas limit of
    22,600, its cost under EIP-2028, is valid and uses 22,600 gas. Under
    EIP-7623 its gas limit would be below the calldata floor, 25,000.
    """
    sender = pre.fund_eoa(amount=10**18)
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=sender,
        to=recipient,
        value=1,
        data=CALLDATA,
        gas_limit=CALLDATA_GAS,
        gas_price=1,
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], header_verify=Header(gas_used=CALLDATA_GAS))],
        post={
            sender: Account(nonce=1, balance=10**18 - 1 - CALLDATA_GAS),
            recipient: Account(balance=1),
        },
    )


LONG_CALLDATA = Bytes(b"\xff" * 1_200)
"""Calldata of 1,200 nonzero bytes."""

CALLDATA_FLOOR = 21_000 + 10 * 4 * 1_200
"""The calldata floor of EIP-7623 for `LONG_CALLDATA`, 69,000."""

CLEAR_REFUND = 4_800
"""The refund for clearing a storage slot (EIP-3529)."""


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty", [pytest.param(2, id="fee_market"), pytest.param(4, id="set_code")]
)
def test_no_calldata_floor_after_refund(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int
) -> None:
    """
    A fee market or set code transaction with 1,200 nonzero bytes of
    calldata, to a contract that clears a storage slot, uses its gas under
    EIP-2028 less the refund of EIP-3529: 40,406 gas, or 65,406 with an
    authorization of an account that does not exist. Under EIP-7623 it
    would use the calldata floor, 69,000, which the refund cannot cut, and
    the sender would pay for it.
    """
    sender = pre.fund_eoa(amount=10**18)
    coinbase = pre.fund_eoa(amount=0)
    contract = pre.deploy_contract(Op.SSTORE(0, 0) + Op.STOP, storage={0: 1})
    gas = 21_000 + 16 * 1_200 + 3 + 3 + 2_100 + 2_900
    post: dict = {contract: Account(storage={0: 0})}
    authorizations = None
    if ty == 4:
        authority = pre.fund_eoa(amount=0)
        target = pre.deploy_contract(Op.STOP)
        authorizations = [
            AuthorizationTuple(address=target, nonce=0, signer=authority)
        ]
        post[authority] = Account(
            nonce=1, code=Bytes(b"\xef\x01\x00" + bytes(target))
        )
        gas += 25_000
    used = gas - CLEAR_REFUND
    assert used < CALLDATA_FLOOR
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=contract,
        data=LONG_CALLDATA,
        gas_limit=80_000,
        authorization_list=authorizations,
        max_fee_per_gas=1,
        max_priority_fee_per_gas=1,
    )
    post |= {
        sender: Account(nonce=1, balance=10**18 - used),
        coinbase: Account(balance=5 * 10**18 + used),
    }
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                fee_recipient=coinbase,
                txs=[tx],
                header_verify=Header(gas_used=used),
            )
        ],
        post=post,
    )
