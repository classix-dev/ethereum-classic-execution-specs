"""
Edge cases of the rules Atlantis adopts that the reused upstream tests do
not reach for the Ethereum Classic forks.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Bytecode,
    Op,
    StateTestFiller,
    Transaction,
)

SENTINEL = 0xDEAD
"""Initial value of a slot that a test expects to be overwritten with 0."""

MAX_CODE_SIZE = 0x6000
"""The largest code a contract can have (EIP-170)."""


@pytest.mark.valid_from("Atlantis")
@pytest.mark.parametrize(
    "callee_code",
    [
        pytest.param(
            Op.RETURNDATACOPY(0, 0, 1), id="returndatacopy_out_of_bounds"
        ),
        pytest.param(Op.CREATE(0, 0, 0), id="create_in_static_call"),
    ],
)
def test_exceptional_halt_in_static_call(
    state_test: StateTestFiller, pre: Alloc, callee_code: Bytecode
) -> None:
    """
    In a static call, copying return data beyond what the last call
    returned (EIP-211) and creating a contract (EIP-214) are exceptional
    halts.
    """
    callee = pre.deploy_contract(callee_code)
    caller = pre.deploy_contract(
        Op.SSTORE(0, Op.STATICCALL(gas=100_000, address=callee))
        + Op.SSTORE(1, 1),
        storage={0: SENTINEL},
    )
    tx = Transaction(sender=pre.fund_eoa(), to=caller, gas_limit=300_000)
    state_test(pre=pre, tx=tx, post={caller: Account(storage={0: 0, 1: 1})})


@pytest.mark.valid_from("Atlantis")
@pytest.mark.parametrize("code_size", [MAX_CODE_SIZE, MAX_CODE_SIZE + 1])
def test_code_size_limit(
    state_test: StateTestFiller, pre: Alloc, code_size: int
) -> None:
    """
    `CREATE` deploys code of up to 0x6000 bytes. Longer code fails the
    creation (EIP-170), even with enough gas to pay for it.
    """
    initcode = Op.RETURN(0, code_size)
    factory = pre.deploy_contract(
        Op.MSTORE(0, Op.PUSH32(bytes(initcode).ljust(32, b"\x00")))
        + Op.SSTORE(0, Op.ISZERO(Op.CREATE(0, 0, len(initcode))))
    )
    tx = Transaction(sender=pre.fund_eoa(), to=factory, gas_limit=10_000_000)
    created = code_size <= MAX_CODE_SIZE
    state_test(
        pre=pre,
        tx=tx,
        post={factory: Account(storage={0: 0 if created else 1})},
    )


ACTIVATION_BLOCK = 5


@pytest.mark.valid_at_transition_to("Atlantis")
def test_empty_coinbase_with_zero_fee(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    From Atlantis on, a transaction with a zero gas price touches the
    coinbase, so an empty coinbase is deleted after the transaction
    (EIP-161).

    Before Atlantis, a call that sends nothing creates the empty account
    that later blocks use as coinbase. The block reward then funds the
    coinbase again, so the post-state of the coinbase is the same whether
    it was deleted or not: the test checks that clients process such a
    block.
    """
    sender = pre.fund_eoa()
    coinbase = pre.fund_eoa(amount=0)
    toucher = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(gas=50_000, address=coinbase))
    )
    blocks = [Block(txs=[Transaction(sender=sender, to=toucher)])]
    blocks += [Block() for _ in range(ACTIVATION_BLOCK - 2)]
    blocks.append(
        Block(
            fee_recipient=coinbase,
            txs=[
                Transaction(
                    sender=sender, to=toucher, gas_price=0, gas_limit=100_000
                )
            ],
        )
    )
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={toucher: Account(storage={0: 1})},
    )
