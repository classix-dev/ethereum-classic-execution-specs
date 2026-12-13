"""Activation of Die Hard (ECIP-1010) at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
    TransactionException,
)

ACTIVATION_BLOCK = 5


@pytest.mark.valid_at_transition_to("DieHard")
def test_exp_cost_changes_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `EXP` costs 10 gas plus 10 per exponent byte before the fork and 10 gas
    plus 50 per exponent byte from the activation block on (EIP-160).

    Each block stores, under its number, the gas used by two pushes, `EXP`
    with a two-byte exponent, `POP` and `GAS`: 10 gas plus the cost of
    `EXP`.
    """
    sender = pre.fund_eoa()
    code = (
        Op.GAS
        + Op.EXP(2, 0x0100)
        + Op.POP
        + Op.GAS
        + Op.SWAP1
        + Op.SUB
        + Op.NUMBER
        + Op.SSTORE
    )
    contract = pre.deploy_contract(code)
    # Transactions without a chain identifier are valid before and after the
    # activation.
    blocks = [
        Block(
            txs=[
                Transaction(
                    sender=sender,
                    to=contract,
                    gas_limit=100_000,
                    protected=False,
                )
            ]
        )
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 10 + 10 + 2 * (10 if number < ACTIVATION_BLOCK else 50)
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )


@pytest.mark.exception_test
@pytest.mark.valid_at_transition_to("DieHard")
def test_protected_transaction_before_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A transaction signed with a chain identifier (EIP-155) is invalid in the
    block before the activation block.
    """
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)
    blocks = [Block() for _ in range(ACTIVATION_BLOCK - 2)]
    blocks.append(
        Block(
            txs=[
                Transaction(
                    sender=sender,
                    to=recipient,
                    value=1,
                    protected=True,
                    error=TransactionException.INVALID_SIGNATURE_VRS,
                )
            ],
            exception=TransactionException.INVALID_SIGNATURE_VRS,
        )
    )
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.valid_at_transition_to("DieHard")
def test_protected_transaction_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A transaction signed with the chain identifier of the chain is valid
    from the activation block on, as is one signed without it.
    """
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)
    blocks = [Block() for _ in range(ACTIVATION_BLOCK - 1)]
    blocks.append(
        Block(
            txs=[
                Transaction(
                    sender=sender, to=recipient, value=1, protected=True
                ),
                Transaction(
                    sender=sender, to=recipient, value=2, protected=False
                ),
            ]
        )
    )
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={recipient: Account(balance=3)},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("DieHard")
def test_transaction_for_another_chain(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    A transaction signed for the chain identifier of Ethereum (1) is invalid
    on Ethereum Classic, whose chain identifier is 61.
    """
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[
                    Transaction(
                        sender=sender,
                        to=recipient,
                        value=1,
                        chain_id=1,
                        error=TransactionException.INVALID_CHAINID,
                    )
                ],
                exception=TransactionException.INVALID_CHAINID,
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )
