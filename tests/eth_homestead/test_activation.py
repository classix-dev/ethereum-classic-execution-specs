"""Activation of Homestead (EIP-2, EIP-7) at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
    compute_create_address,
)
from execution_testing.forks import Fork

ACTIVATION_BLOCK = 5


@pytest.mark.valid_at_transition_to("Homestead")
def test_delegatecall_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    `DELEGATECALL` is an invalid instruction before the fork and runs from
    the activation block on (EIP-7).

    Each block calls a contract that runs `DELEGATECALL`, and stores under
    its number whether that call succeeded.
    """
    sender = pre.fund_eoa()
    target = pre.deploy_contract(Op.STOP)
    delegating = pre.deploy_contract(
        Op.POP(Op.DELEGATECALL(50_000, target, 0, 0, 0, 0)) + Op.STOP
    )
    caller = pre.deploy_contract(
        Op.SSTORE(Op.NUMBER, Op.CALL(100_000, delegating, 0, 0, 0, 0, 0))
    )
    blocks = [
        Block(
            txs=[
                Transaction(
                    sender=sender,
                    to=caller,
                    gas_limit=200_000,
                    protected=fork.transitions_from().supports_protected_txs(),
                )
            ]
        )
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: int(number >= ACTIVATION_BLOCK)
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={caller: Account(storage=storage)},
    )


@pytest.mark.valid_at_transition_to("Homestead")
def test_code_deposit_out_of_gas_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A creation that cannot pay for the deposit of its code leaves an
    account without code before the fork, and fails from the activation
    block on (EIP-2).

    Each block has one creation transaction whose initcode returns 1,000
    bytes, which cost 200,000 gas to deposit, more than the transaction
    has left.
    """
    sender = pre.fund_eoa()
    initcode = Op.RETURN(0, 1_000)
    blocks = [
        Block(
            txs=[
                Transaction(
                    sender=sender,
                    to=None,
                    data=initcode,
                    gas_limit=120_000,
                    protected=fork.transitions_from().supports_protected_txs(),
                )
            ]
        )
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    post = {
        compute_create_address(address=sender, nonce=nonce): (
            Account(code=b"", nonce=0)
            if nonce + 1 < ACTIVATION_BLOCK
            else Account.NONEXISTENT
        )
        for nonce in range(ACTIVATION_BLOCK + 1)
    }
    blockchain_test(pre=pre, blocks=blocks, post=post)
