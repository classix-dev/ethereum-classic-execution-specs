"""
The fee market of Wasp: EIP-1559 with the base fee pinned at 0
(ECIP-1131).

Every block has a base fee of 0, whatever its parent used, and a block with
another base fee, or without the field, is invalid. Nothing is burned:
fee market (type 2) and set code (type 4) transactions pay their priority
fee per gas, up to their fee cap, and legacy and access list transactions
their gas price, all to the coinbase.

The tests start Wasp at the genesis block, whose base fee is 0. The test
cases of ECIP-1131 that a docstring names are those of its "Test Cases"
section.
"""

from typing import Dict

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    AuthorizationTuple,
    Block,
    BlockchainTestFiller,
    BlockException,
    Bytes,
    Environment,
    Header,
    Op,
    Transaction,
    TransactionException,
)

BLOCK_REWARD = 5 * 10**18
"""The block reward of the first era of ECIP-1017."""

GAS_LIMIT = 8_000_000
"""The gas limit of the parent block of the test cases of ECIP-1131."""

GWEI = 10**9

TRANSFER_GAS = 21_000
"""Gas used by a value transfer to an account without code."""

SET_CODE_GAS = TRANSFER_GAS + 25_000
"""
Gas used by a set code transaction to an account without code, with one
authorization of an account that does not exist (EIP-7702), so without a
refund.
"""


def gas_burner(pre: Alloc) -> Address:
    """Deploy a contract that uses all the gas it is given."""
    return pre.deploy_contract(Op.INVALID)


def parent_block(pre: Alloc, gas_used: int) -> Block:
    """
    Return the block 1 of a test, which uses `gas_used` gas, all of it in
    one transaction that runs out of gas.
    """
    if gas_used == 0:
        return Block(header_verify=Header(base_fee_per_gas=0))
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=gas_burner(pre),
        gas_limit=gas_used,
        gas_price=0,
    )
    return Block(
        txs=[tx],
        header_verify=Header(gas_used=gas_used, base_fee_per_gas=0),
    )


def delegation(address: Address) -> Bytes:
    """Return the delegation designator of EIP-7702 for `address`."""
    return Bytes(b"\xef\x01\x00" + bytes(address))


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "parent_gas_used",
    [
        pytest.param(0, id="empty_parent"),
        pytest.param(6_000_000, id="ecip1131_case2_parent_above_half"),
        pytest.param(GAS_LIMIT, id="ecip1131_case3_full_parent"),
    ],
)
def test_base_fee_after_parent(
    blockchain_test: BlockchainTestFiller, pre: Alloc, parent_gas_used: int
) -> None:
    """
    ECIP-1131 test cases 2 and 3: after a parent with a base fee of 0 and a
    gas limit of 8,000,000 that used 6,000,000 gas, all of it, or none, the
    base fee is 0. A client that floors the base fee at 0 and keeps the
    elasticity multiplier of 2 of EIP-1559 computes 1 wei after 6,000,000.
    """
    blockchain_test(
        genesis_environment=Environment(gas_limit=GAS_LIMIT),
        pre=pre,
        blocks=[
            parent_block(pre, parent_gas_used),
            Block(header_verify=Header(base_fee_per_gas=0)),
        ],
        post={},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "parent_gas_used,header,exception",
    [
        pytest.param(
            0,
            Header(base_fee_per_gas=1),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_1",
        ),
        pytest.param(
            0,
            Header(base_fee_per_gas=7),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_7",
        ),
        pytest.param(
            6_000_000,
            Header(base_fee_per_gas=1),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_1_after_parent_above_half",
        ),
        pytest.param(
            0,
            Header(base_fee_per_gas=Header.REMOVE_FIELD),
            BlockException.INCORRECT_BLOCK_FORMAT,
            id="no_base_fee",
        ),
    ],
)
def test_wrong_base_fee(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    parent_gas_used: int,
    header: Header,
    exception: BlockException,
) -> None:
    """
    ECIP-1131 test case 4: a block whose base fee is not 0, or that has no
    base fee, is invalid. Its parent has a base fee of 0 and used no gas,
    or 6,000,000 of its 8,000,000 gas, after which a client that floors the
    base fee at 0 computes 1 wei.
    """
    blockchain_test(
        genesis_environment=Environment(gas_limit=GAS_LIMIT),
        pre=pre,
        blocks=[
            parent_block(pre, parent_gas_used),
            Block(rlp_modifier=header, exception=exception),
        ],
        post={},
    )


def set_code_authorization(pre: Alloc) -> tuple[Address, AuthorizationTuple]:
    """
    Return an account that does not exist and its authorization to
    delegate to a contract that stops.
    """
    authority = pre.fund_eoa(amount=0)
    contract = pre.deploy_contract(Op.STOP)
    return authority, AuthorizationTuple(
        address=contract, nonce=0, signer=authority
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty,fees,paid",
    [
        pytest.param(0, {"gas_price": 0}, 0, id="legacy_free"),
        pytest.param(0, {"gas_price": 5}, 5, id="legacy"),
        pytest.param(
            0, {"gas_price": GWEI}, GWEI, id="ecip1131_case7_legacy_1_gwei"
        ),
        pytest.param(1, {"gas_price": 5}, 5, id="access_list"),
        pytest.param(
            2,
            {"max_fee_per_gas": 0, "max_priority_fee_per_gas": 0},
            0,
            id="fee_market_free",
        ),
        pytest.param(
            2,
            {"max_fee_per_gas": 10, "max_priority_fee_per_gas": 3},
            3,
            id="fee_market",
        ),
        pytest.param(
            2,
            {
                "max_fee_per_gas": 10 * GWEI,
                "max_priority_fee_per_gas": 2 * GWEI,
            },
            2 * GWEI,
            id="ecip1131_case6_fee_market_10_and_2_gwei",
        ),
        pytest.param(
            2,
            {"max_fee_per_gas": 2, "max_priority_fee_per_gas": 2},
            2,
            id="fee_market_tip_is_fee_cap",
        ),
        pytest.param(
            4,
            {"max_fee_per_gas": 0, "max_priority_fee_per_gas": 0},
            0,
            id="set_code_free",
        ),
        pytest.param(
            4,
            {"max_fee_per_gas": 10, "max_priority_fee_per_gas": 3},
            3,
            id="set_code",
        ),
        pytest.param(
            4,
            {
                "max_fee_per_gas": 10 * GWEI,
                "max_priority_fee_per_gas": 2 * GWEI,
            },
            2 * GWEI,
            id="set_code_10_and_2_gwei",
        ),
        pytest.param(
            4,
            {"max_fee_per_gas": 2, "max_priority_fee_per_gas": 2},
            2,
            id="set_code_tip_is_fee_cap",
        ),
    ],
)
def test_fees_go_to_coinbase(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    fees: Dict[str, int],
    paid: int,
) -> None:
    """
    ECIP-1131 test cases 6 and 7, and the same for EIP-7702: with a base
    fee of 0 nothing is burned. A fee market or set code transaction pays
    its priority fee per gas, here at most its fee cap, and a legacy or
    access list transaction its gas price, and the coinbase receives that
    price times the gas used, with the block reward. A price of 0 is valid.
    """
    coinbase = pre.fund_eoa(amount=0)
    sender = pre.fund_eoa(amount=10**18)
    recipient = pre.fund_eoa(amount=0)
    post: Dict[Address, Account | None] = {}
    authorizations = None
    gas = TRANSFER_GAS
    if ty == 4:
        authority, authorization = set_code_authorization(pre)
        authorizations = [authorization]
        gas = SET_CODE_GAS
        post[authority] = Account(
            nonce=1, balance=0, code=delegation(authorization.address)
        )
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=recipient,
        value=1,
        gas_limit=gas,
        authorization_list=authorizations,
        **fees,
    )
    post |= {
        sender: Account(nonce=1, balance=10**18 - 1 - gas * paid),
        recipient: Account(balance=1),
        coinbase: Account(balance=BLOCK_REWARD + gas * paid),
    }
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                fee_recipient=coinbase,
                txs=[tx],
                header_verify=Header(gas_used=gas, base_fee_per_gas=0),
            )
        ],
        post=post,
    )


@pytest.mark.valid_from("Wasp")
def test_only_senders_and_coinbase_change(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    ECIP-1131 test case 8, with a set code transaction: in a block with
    legacy, access list, fee market and set code transactions that move no
    value, the senders pay their fees, the coinbase receives them with the
    block reward, and no other account changes but the authority of the set
    code transaction, which gets its delegation: the recipients keep their
    balance and nothing is credited anywhere else. The post-state of the
    fixture lists every account.
    """
    coinbase = pre.fund_eoa(amount=0)
    recipient = pre.fund_eoa(amount=1)
    authority, authorization = set_code_authorization(pre)
    fees = [
        (0, {"gas_price": 7}, 7),
        (1, {"gas_price": 5}, 5),
        (2, {"max_fee_per_gas": 10, "max_priority_fee_per_gas": 3}, 3),
        (4, {"max_fee_per_gas": 10, "max_priority_fee_per_gas": 2}, 2),
    ]
    txs = []
    post: Dict[Address, Account | None] = {
        recipient: Account(balance=1),
        authority: Account(
            nonce=1, balance=0, code=delegation(authorization.address)
        ),
    }
    paid_total = 0
    for ty, fee, paid in fees:
        sender = pre.fund_eoa(amount=10**18)
        gas = SET_CODE_GAS if ty == 4 else TRANSFER_GAS
        txs.append(
            Transaction(
                ty=ty,
                sender=sender,
                to=recipient,
                value=0,
                gas_limit=gas,
                authorization_list=[authorization] if ty == 4 else None,
                **fee,
            )
        )
        post[sender] = Account(nonce=1, balance=10**18 - gas * paid)
        paid_total += gas * paid
    post[coinbase] = Account(balance=BLOCK_REWARD + paid_total)
    blockchain_test(
        pre=pre,
        blocks=[Block(fee_recipient=coinbase, txs=txs)],
        post=post,
    )


ALL_TYPES = [
    pytest.param(0, id="legacy"),
    pytest.param(1, id="access_list"),
    pytest.param(2, id="fee_market"),
    pytest.param(4, id="set_code"),
]

FEE_TYPES = [pytest.param(2, id="fee_market"), pytest.param(4, id="set_code")]


def fees_of(ty: int, max_fee: int, priority_fee: int) -> Dict[str, int]:
    """
    Return the fee fields of a transaction of type `ty`: the fee cap and
    the priority fee per gas, or a gas price of `priority_fee`.
    """
    if ty in (0, 1):
        return {"gas_price": priority_fee}
    return {
        "max_fee_per_gas": max_fee,
        "max_priority_fee_per_gas": priority_fee,
    }


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("ty", ALL_TYPES)
def test_fee_of_gas_used_only(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int
) -> None:
    """
    A transaction pays its price for the gas it uses, not for its gas
    limit: a transfer with a gas limit of 100,000 that uses 21,000 gas, or
    46,000 with an authorization, pays 3 per unit of gas used, and the
    coinbase receives the same.
    """
    coinbase = pre.fund_eoa(amount=0)
    sender = pre.fund_eoa(amount=10**18)
    recipient = pre.fund_eoa(amount=0)
    post: Dict[Address, Account | None] = {}
    authorizations = None
    gas = TRANSFER_GAS
    if ty == 4:
        authority, authorization = set_code_authorization(pre)
        authorizations = [authorization]
        gas = SET_CODE_GAS
        post[authority] = Account(
            nonce=1, balance=0, code=delegation(authorization.address)
        )
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=recipient,
        value=1,
        gas_limit=100_000,
        authorization_list=authorizations,
        **fees_of(ty, 10, 3),
    )
    post |= {
        sender: Account(nonce=1, balance=10**18 - 1 - gas * 3),
        recipient: Account(balance=1),
        coinbase: Account(balance=BLOCK_REWARD + gas * 3),
    }
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                fee_recipient=coinbase,
                txs=[tx],
                header_verify=Header(gas_used=gas, base_fee_per_gas=0),
            )
        ],
        post=post,
    )


CLEAR_GAS = 21_000 + 3 + 3 + 2_100 + 2_900
"""
The gas of a call to a contract that clears a storage slot set to 1
(`PUSH1 0, PUSH1 0, SSTORE, STOP`), before the refund: the transaction,
two pushes, and a cold SSTORE that resets a slot (EIP-2929), 26,006.
"""

CLEAR_REFUND = 4_800
"""The refund for clearing a storage slot (EIP-3529)."""

EXISTING_AUTHORITY_REFUND = 25_000 - 12_500
"""
The refund for an authorization of an account that exists (EIP-7702): the
cost of an empty account less the base cost of an authorization.
"""


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty,refund",
    [
        pytest.param(0, "storage", id="legacy_storage_clear"),
        pytest.param(2, "storage", id="fee_market_storage_clear"),
        pytest.param(4, "storage", id="set_code_storage_clear"),
        pytest.param(4, "authority", id="set_code_existing_authority"),
    ],
)
def test_fee_after_refund(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int, refund: str
) -> None:
    """
    A transaction pays its price for the gas it uses after its refund,
    and the coinbase receives the same: the refund for clearing a storage
    slot (EIP-3529), 4,800, or that for an authorization of an account that
    exists (EIP-7702), 12,500, capped at a fifth of the gas used.
    """
    coinbase = pre.fund_eoa(amount=0)
    sender = pre.fund_eoa(amount=10**18)
    post: Dict[Address, Account | None] = {}
    authorizations = None
    if refund == "storage":
        to = pre.deploy_contract(Op.SSTORE(0, 0) + Op.STOP, storage={0: 1})
        post[to] = Account(storage={0: 0})
        gas = CLEAR_GAS
        refunded = CLEAR_REFUND
    else:
        to = pre.fund_eoa(amount=0)
        gas = SET_CODE_GAS
        refunded = EXISTING_AUTHORITY_REFUND
    if ty == 4:
        if refund == "storage":
            authority, authorization = set_code_authorization(pre)
            post[authority] = Account(
                nonce=1, code=delegation(authorization.address)
            )
            gas += SET_CODE_GAS - TRANSFER_GAS
        else:
            contract = pre.deploy_contract(Op.STOP)
            authority = pre.fund_eoa(amount=1)
            authorization = AuthorizationTuple(
                address=contract, nonce=0, signer=authority
            )
            post[authority] = Account(
                nonce=1, balance=1, code=delegation(contract)
            )
        authorizations = [authorization]
    used = gas - min(refunded, gas // 5)
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=to,
        value=0,
        gas_limit=100_000,
        authorization_list=authorizations,
        **fees_of(ty, 10, 3),
    )
    post |= {
        sender: Account(nonce=1, balance=10**18 - used * 3),
        coinbase: Account(balance=BLOCK_REWARD + used * 3),
    }
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                fee_recipient=coinbase,
                txs=[tx],
                header_verify=Header(gas_used=used, base_fee_per_gas=0),
            )
        ],
        post=post,
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("ty", ALL_TYPES)
def test_sender_is_coinbase(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int
) -> None:
    """
    A transaction whose sender is the coinbase of its block pays its fee to
    itself: with nothing burned, the sender ends with its balance less the
    value it sends, plus the block reward.
    """
    sender = pre.fund_eoa(amount=10**18)
    recipient = pre.fund_eoa(amount=0)
    post: Dict[Address, Account | None] = {}
    authorizations = None
    if ty == 4:
        authority, authorization = set_code_authorization(pre)
        authorizations = [authorization]
        post[authority] = Account(
            nonce=1, balance=0, code=delegation(authorization.address)
        )
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=recipient,
        value=1,
        gas_limit=100_000,
        authorization_list=authorizations,
        **fees_of(ty, 10, 3),
    )
    post |= {
        sender: Account(nonce=1, balance=10**18 - 1 + BLOCK_REWARD),
        recipient: Account(balance=1),
    }
    blockchain_test(
        pre=pre,
        blocks=[Block(fee_recipient=sender, txs=[tx])],
        post=post,
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("ty", FEE_TYPES)
@pytest.mark.parametrize(
    "max_fee,priority_fee",
    [
        pytest.param(0, 0, id="free"),
        pytest.param(10, 0, id="no_priority_fee"),
        pytest.param(10, 3, id="priority_fee_below_fee_cap"),
        pytest.param(10, 10, id="priority_fee_is_fee_cap"),
    ],
)
def test_gas_price_instruction(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    max_fee: int,
    priority_fee: int,
) -> None:
    """
    `GASPRICE` (0x3A) returns the price a fee market or set code
    transaction pays per unit of gas: with a base fee of 0, its priority
    fee per gas, also when that is 0 or below its fee cap. The contract
    stores the result plus 1.
    """
    contract = pre.deploy_contract(
        Op.SSTORE(0, Op.ADD(Op.GASPRICE, 1)) + Op.STOP
    )
    authorizations = [set_code_authorization(pre)[1]] if ty == 4 else None
    tx = Transaction(
        ty=ty,
        sender=pre.fund_eoa(),
        to=contract,
        gas_limit=100_000,
        authorization_list=authorizations,
        max_fee_per_gas=max_fee,
        max_priority_fee_per_gas=priority_fee,
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={contract: Account(storage={0: priority_fee + 1})},
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("ty", FEE_TYPES)
@pytest.mark.parametrize("priority_fee", [0, 3])
def test_balance_of_origin_during_execution(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    priority_fee: int,
) -> None:
    """
    During the execution of a fee market or set code transaction with a fee
    cap of 10, the sender has paid the value and its priority fee per gas,
    0 or 3, times its gas limit, not its fee cap times its gas limit. The
    contract stores `BALANCE(ORIGIN)`.
    """
    balance = 10**18
    gas_limit = 100_000
    contract = pre.deploy_contract(
        Op.SSTORE(0, Op.BALANCE(Op.ORIGIN)) + Op.STOP
    )
    authorizations = [set_code_authorization(pre)[1]] if ty == 4 else None
    tx = Transaction(
        ty=ty,
        sender=pre.fund_eoa(amount=balance),
        to=contract,
        value=1,
        gas_limit=gas_limit,
        authorization_list=authorizations,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=priority_fee,
    )
    expected = balance - 1 - gas_limit * priority_fee
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={contract: Account(balance=1, storage={0: expected})},
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("ty", FEE_TYPES)
@pytest.mark.parametrize(
    "shortfall",
    [
        pytest.param(0, id="enough"),
        pytest.param(1, id="one_wei_short", marks=pytest.mark.exception_test),
    ],
)
def test_upfront_balance_without_priority_fee(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    shortfall: int,
) -> None:
    """
    A fee market or set code transaction with a fee cap of 10 and no
    priority fee pays nothing for its gas, but its sender must still hold
    its fee cap times its gas limit plus its value (EIP-1559). With exactly
    that it is valid and keeps all but the value; with 1 wei less it is
    invalid.
    """
    gas = SET_CODE_GAS if ty == 4 else TRANSFER_GAS
    balance = gas * 10 + 1 - shortfall
    sender = pre.fund_eoa(amount=balance)
    recipient = pre.fund_eoa(amount=0)
    error = (
        TransactionException.INSUFFICIENT_ACCOUNT_FUNDS if shortfall else None
    )
    authorizations = [set_code_authorization(pre)[1]] if ty == 4 else None
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=recipient,
        value=1,
        gas_limit=gas,
        authorization_list=authorizations,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=0,
        error=error,
    )
    if shortfall:
        post: Dict[Address, Account | None] = {
            sender: Account(nonce=0, balance=balance),
            recipient: Account.NONEXISTENT,
        }
    else:
        post = {
            sender: Account(nonce=1, balance=balance - 1),
            recipient: Account(balance=1),
        }
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], exception=error)],
        post=post,
    )


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty,self_sponsored",
    [
        pytest.param(2, False, id="fee_market"),
        pytest.param(4, False, id="set_code"),
        pytest.param(4, True, id="set_code_self_sponsored"),
    ],
)
def test_free_transaction_from_nonexistent_sender(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    self_sponsored: bool,
) -> None:
    """
    A fee market or set code transaction with a fee cap of 0 and no value,
    from a sender that does not exist, is valid: with a base fee of 0 it
    pays nothing, and the sender is created with its nonce incremented. A
    self-sponsored set code transaction also delegates the sender, whose
    nonce is then 2.
    """
    sender = pre.fund_eoa(amount=0)
    contract = pre.deploy_contract(Op.SSTORE(0, 1) + Op.STOP)
    post: Dict[Address, Account | None] = {
        contract: Account(storage={0: 1}),
        sender: Account(nonce=1, balance=0),
    }
    authorizations = None
    if ty == 4 and self_sponsored:
        target = pre.deploy_contract(Op.STOP)
        authorizations = [
            AuthorizationTuple(address=target, nonce=1, signer=sender)
        ]
        post[sender] = Account(nonce=2, balance=0, code=delegation(target))
    elif ty == 4:
        authority, authorization = set_code_authorization(pre)
        authorizations = [authorization]
        post[authority] = Account(
            nonce=1, balance=0, code=delegation(authorization.address)
        )
    tx = Transaction(
        ty=ty,
        sender=sender,
        to=contract,
        value=0,
        gas_limit=100_000,
        authorization_list=authorizations,
        max_fee_per_gas=0,
        max_priority_fee_per_gas=0,
    )
    blockchain_test(pre=pre, blocks=[Block(txs=[tx])], post=post)


def fee_transaction(
    pre: Alloc, ty: int, error: TransactionException | list, **fees: int
) -> Transaction:
    """
    Return a transfer of type 2 or 4 from a funded sender, with the fees
    `fees` and the expected error `error`.
    """
    authorizations = [set_code_authorization(pre)[1]] if ty == 4 else None
    return Transaction(
        ty=ty,
        sender=pre.fund_eoa(),
        to=pre.fund_eoa(amount=0),
        value=1,
        gas_limit=SET_CODE_GAS if ty == 4 else TRANSFER_GAS,
        authorization_list=authorizations,
        error=error,
        **fees,
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty", [pytest.param(2, id="fee_market"), pytest.param(4, id="set_code")]
)
def test_priority_fee_above_fee_cap(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int
) -> None:
    """
    ECIP-1131 test case 9, and the same for EIP-7702: a transaction whose
    priority fee per gas is above its fee cap is invalid, also with a base
    fee of 0.
    """
    error = TransactionException.PRIORITY_GREATER_THAN_MAX_FEE_PER_GAS
    tx = fee_transaction(
        pre, ty, error, max_fee_per_gas=10, max_priority_fee_per_gas=11
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], exception=error)],
        post={tx.to: Account.NONEXISTENT},
    )


ABOVE_256_BITS = 2**256
"""The smallest fee that does not fit in 256 bits."""


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty", [pytest.param(2, id="fee_market"), pytest.param(4, id="set_code")]
)
@pytest.mark.parametrize(
    "max_fee,max_priority_fee,error",
    [
        pytest.param(
            ABOVE_256_BITS,
            1,
            [
                TransactionException.GASPRICE_OVERFLOW,
                TransactionException.INSUFFICIENT_ACCOUNT_FUNDS,
            ],
            id="fee_cap_above_256_bits",
        ),
        pytest.param(
            10,
            ABOVE_256_BITS,
            [
                TransactionException.PRIORITY_OVERFLOW,
                TransactionException.PRIORITY_GREATER_THAN_MAX_FEE_PER_GAS,
            ],
            id="priority_fee_above_256_bits",
        ),
        pytest.param(
            ABOVE_256_BITS,
            ABOVE_256_BITS,
            [
                TransactionException.GASPRICE_OVERFLOW,
                TransactionException.PRIORITY_OVERFLOW,
                TransactionException.INSUFFICIENT_ACCOUNT_FUNDS,
            ],
            id="both_above_256_bits",
        ),
    ],
)
def test_fee_above_256_bits(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    max_fee: int,
    max_priority_fee: int,
    error: list[TransactionException],
) -> None:
    """
    A transaction whose fee cap or priority fee per gas does not fit in 256
    bits is invalid (EIP-1559), and so is its block. The specification
    decodes the fees as integers of any size, and rejects such a
    transaction because its sender cannot pay its fee cap times its gas
    limit, or because its priority fee is above its fee cap.
    """
    tx = fee_transaction(
        pre,
        ty,
        error,
        max_fee_per_gas=max_fee,
        max_priority_fee_per_gas=max_priority_fee,
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], exception=error)],
        post={tx.to: Account.NONEXISTENT},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "ty", [pytest.param(2, id="fee_market"), pytest.param(4, id="set_code")]
)
def test_fee_cap_times_gas_above_256_bits(
    blockchain_test: BlockchainTestFiller, pre: Alloc, ty: int
) -> None:
    """
    A transaction whose fee cap and gas limit each fit in 256 bits, but
    whose product does not, is invalid: its sender cannot pay it.
    """
    gas = SET_CODE_GAS if ty == 4 else TRANSFER_GAS
    error = [
        TransactionException.GASLIMIT_PRICE_PRODUCT_OVERFLOW,
        TransactionException.INSUFFICIENT_ACCOUNT_FUNDS,
    ]
    tx = fee_transaction(
        pre,
        ty,
        error,
        max_fee_per_gas=ABOVE_256_BITS // gas + 1,
        max_priority_fee_per_gas=1,
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx], exception=error)],
        post={tx.to: Account.NONEXISTENT},
    )
