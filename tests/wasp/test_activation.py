"""
Activation of Wasp at a block number.

The transitions of the test framework activate Wasp at block 5, after
Spiral. The parent of the activation block has no base fee, and the
activation block has the base fee of every block of Wasp, 0. The test
framework gives an activation block a base fee of 7 unless the test sets
it, so the tests set it.

The test cases of ECIP-1131 that a docstring names are those of its "Test
Cases" section.
"""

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
    Hash,
    Header,
    Op,
    Transaction,
    TransactionException,
)

ACTIVATION_BLOCK = 5

GAS_LIMIT = 8_000_000
"""The gas limit of the parent of the activation block, from ECIP-1131."""


def blocks_to_activation(*activation: Block) -> list[Block]:
    """
    Return empty blocks before the activation block, followed by
    `activation`.
    """
    return [Block() for _ in range(ACTIVATION_BLOCK - 1)] + list(activation)


def blocks_before_activation(last: Block) -> list[Block]:
    """
    Return empty blocks up to the block before the activation block, which
    is `last`.
    """
    return [Block() for _ in range(ACTIVATION_BLOCK - 2)] + [last]


def delegation(address: Address) -> Bytes:
    """Return the delegation designator of EIP-7702 for `address`."""
    return Bytes(b"\xef\x01\x00" + bytes(address))


@pytest.mark.valid_at_transition_to("Wasp")
def test_base_fee_is_zero_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    ECIP-1131 test case 1: the activation block, whose parent has no base
    fee, has a base fee of 0, and so has the next block. A fee market
    transaction (EIP-1559, type 2) is valid in both.
    """
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)

    def transfer() -> Transaction:
        return Transaction(
            ty=2,
            sender=sender,
            to=recipient,
            value=1,
            max_fee_per_gas=10,
            max_priority_fee_per_gas=1,
        )

    blocks = blocks_to_activation(
        Block(
            base_fee_per_gas=0,
            txs=[transfer()],
            header_verify=Header(base_fee_per_gas=0),
        ),
        Block(txs=[transfer()], header_verify=Header(base_fee_per_gas=0)),
    )
    blockchain_test(
        pre=pre, blocks=blocks, post={recipient: Account(balance=2)}
    )


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("Wasp")
@pytest.mark.parametrize(
    "ty,error",
    [
        pytest.param(
            2, TransactionException.TYPE_2_TX_PRE_FORK, id="fee_market"
        ),
        pytest.param(
            4, TransactionException.TYPE_4_TX_PRE_FORK, id="set_code"
        ),
    ],
)
def test_transaction_before_activation(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    ty: int,
    error: TransactionException,
) -> None:
    """
    ECIP-1131 test case 10, and the same for EIP-7702: a type 2 or type 4
    transaction in the block before the activation block is invalid.
    """
    recipient = pre.fund_eoa(amount=0)
    authorizations = (
        [
            AuthorizationTuple(
                address=pre.deploy_contract(Op.STOP),
                nonce=0,
                signer=pre.fund_eoa(amount=0),
            )
        ]
        if ty == 4
        else None
    )
    tx = Transaction(
        ty=ty,
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=1,
        authorization_list=authorizations,
        error=error,
    )
    blockchain_test(
        pre=pre,
        blocks=blocks_before_activation(Block(txs=[tx], exception=error)),
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.valid_at_transition_to("Wasp")
def test_set_code_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A set code transaction (EIP-7702, type 4) is valid in the activation
    block: the authority gets the delegation designator of the contract,
    and the call to it runs the code of the contract.
    """
    contract = pre.deploy_contract(Op.SSTORE(0, 1))
    authority = pre.fund_eoa(amount=0)
    tx = Transaction(
        ty=4,
        sender=pre.fund_eoa(),
        to=authority,
        gas_limit=100_000,
        max_fee_per_gas=10,
        max_priority_fee_per_gas=1,
        authorization_list=[
            AuthorizationTuple(address=contract, nonce=0, signer=authority)
        ],
    )
    blockchain_test(
        pre=pre,
        blocks=blocks_to_activation(Block(base_fee_per_gas=0, txs=[tx])),
        post={
            authority: Account(
                nonce=1, code=delegation(contract), storage={0: 1}
            ),
            contract: Account(storage={}),
        },
    )


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("Wasp")
@pytest.mark.parametrize(
    "header,exception",
    [
        pytest.param(
            Header(base_fee_per_gas=1),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_1",
        ),
        pytest.param(
            Header(base_fee_per_gas=7),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_7",
        ),
        pytest.param(
            Header(base_fee_per_gas=1_000_000_000),
            BlockException.INVALID_BASEFEE_PER_GAS,
            id="base_fee_1_gwei",
        ),
        pytest.param(
            Header(base_fee_per_gas=Header.REMOVE_FIELD),
            BlockException.INCORRECT_BLOCK_FORMAT,
            id="no_base_fee",
        ),
    ],
)
def test_wrong_base_fee_at_activation(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    header: Header,
    exception: BlockException,
) -> None:
    """
    ECIP-1131 test case 4 at the activation block: an activation block
    with a base fee other than 0, or without the field, is invalid.
    Ethereum's London fork block has a base fee of 1 gwei; the test
    framework uses 7.
    """
    blocks = blocks_to_activation(
        Block(base_fee_per_gas=0, rlp_modifier=header, exception=exception)
    )
    blockchain_test(pre=pre, blocks=blocks, post={})


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("Wasp")
def test_base_fee_before_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    ECIP-1131 test case 5: the block before the activation block with a
    base fee of 0 is invalid. Its header has a field its fork does not
    have.
    """
    blocks = blocks_before_activation(
        Block(
            rlp_modifier=Header(base_fee_per_gas=0),
            exception=BlockException.INCORRECT_BLOCK_FORMAT,
        )
    )
    blockchain_test(pre=pre, blocks=blocks, post={})


@pytest.mark.valid_at_transition_to("Wasp")
@pytest.mark.parametrize(
    "gas_limit",
    [
        pytest.param(7_992_189, id="lowest"),
        pytest.param(GAS_LIMIT, id="same"),
        pytest.param(8_007_811, id="highest"),
    ],
)
def test_gas_limit_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc, gas_limit: int
) -> None:
    """
    ECIP-1131 test case 11, valid limits: the gas limit of the activation
    block is checked against that of its parent, 8,000,000, which allows
    from 7,992,189 to 8,007,811.
    """
    blocks = blocks_to_activation(
        Block(
            base_fee_per_gas=0,
            gas_limit=gas_limit,
            header_verify=Header(gas_limit=gas_limit, base_fee_per_gas=0),
        )
    )
    blockchain_test(
        genesis_environment=Environment(gas_limit=GAS_LIMIT),
        pre=pre,
        blocks=blocks,
        post={},
    )


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("Wasp")
@pytest.mark.parametrize(
    "gas_limit",
    [
        pytest.param(7_992_188, id="below_lowest"),
        pytest.param(8_007_812, id="above_highest"),
        pytest.param(16_000_000, id="doubled"),
    ],
)
def test_invalid_gas_limit_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc, gas_limit: int
) -> None:
    """
    ECIP-1131 test case 11, invalid limits: with a parent gas limit of
    8,000,000, the activation block cannot have 7,992,188, 8,007,812, or
    16,000,000, which an elasticity multiplier of 2, as on Ethereum, would
    allow.
    """
    blocks = blocks_to_activation(
        Block(
            base_fee_per_gas=0,
            rlp_modifier=Header(gas_limit=gas_limit),
            exception=BlockException.INVALID_GASLIMIT,
        )
    )
    blockchain_test(
        genesis_environment=Environment(gas_limit=GAS_LIMIT),
        pre=pre,
        blocks=blocks,
        post={},
    )


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("Wasp")
def test_withdrawals_root_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    ECIP-1131 test case 12 at the activation block: a header of 17 items,
    with the withdrawals root of EIP-4895, is invalid.
    """
    blocks = blocks_to_activation(
        Block(
            base_fee_per_gas=0,
            rlp_modifier=Header(withdrawals_root=Hash(0)),
            exception=BlockException.INCORRECT_BLOCK_FORMAT,
        )
    )
    blockchain_test(pre=pre, blocks=blocks, post={})


@pytest.mark.valid_at_transition_to("Wasp")
@pytest.mark.parametrize(
    "code,name",
    [
        pytest.param(Op.TSTORE(0, 1) + Op.TLOAD(0), "TLOAD", id="eip1153"),
        pytest.param(Op.MCOPY(0, 32, 32), "MCOPY", id="eip5656"),
    ],
)
def test_instruction_available_at_activation(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    code: Op,
    name: str,
) -> None:
    """
    `TSTORE` and `TLOAD` (EIP-1153) and `MCOPY` (EIP-5656) are invalid
    instructions before the fork and are available from the activation
    block on.

    Each block calls a contract that runs the instruction and then stores 1
    under the block number. Before the activation block the call fails and
    stores nothing.
    """
    del name
    sender = pre.fund_eoa()
    contract = pre.deploy_contract(code + Op.SSTORE(Op.NUMBER, 1))
    blocks = [
        Block(
            txs=[Transaction(sender=sender, to=contract, gas_limit=100_000)],
            base_fee_per_gas=0 if number == ACTIVATION_BLOCK else None,
        )
        for number in range(1, ACTIVATION_BLOCK + 2)
    ]
    storage = {
        number: 0 if number < ACTIVATION_BLOCK else 1
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre, blocks=blocks, post={contract: Account(storage=storage)}
    )


@pytest.mark.valid_at_transition_to("Wasp")
def test_selfdestruct_keeps_account_from_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `SELFDESTRUCT` of a contract created in an earlier transaction deletes
    it before the fork and only moves its balance from the activation block
    on (EIP-6780).
    """
    sender = pre.fund_eoa()
    beneficiary = pre.fund_eoa(amount=0)
    before = pre.deploy_contract(Op.SELFDESTRUCT(beneficiary), balance=1)
    after = pre.deploy_contract(Op.SELFDESTRUCT(beneficiary), balance=2)
    blocks = blocks_before_activation(
        Block(txs=[Transaction(sender=sender, to=before, gas_limit=100_000)])
    ) + [
        Block(
            base_fee_per_gas=0,
            txs=[Transaction(sender=sender, to=after, gas_limit=100_000)],
        ),
    ]
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={
            before: Account.NONEXISTENT,
            after: Account(balance=0, code=Op.SELFDESTRUCT(beneficiary)),
            beneficiary: Account(balance=3),
        },
    )
