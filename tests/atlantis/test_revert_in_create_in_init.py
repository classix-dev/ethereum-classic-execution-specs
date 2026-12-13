"""
A creation at a storage-only account whose initcode runs a creation that
reverts with data.

The outer creation clears the storage of the target and runs its initcode
there (see `tests/gas_reprice/test_create_storage_only_target.py`). The
inner creation reverts (EIP-140), and the outer initcode stores the size
and the first word of the data it returned (EIP-211). The storage of the
target then holds only what the outer initcode wrote.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Initcode,
    Op,
    StateTestFiller,
    Transaction,
    compute_create_address,
)

pytestmark = [
    pytest.mark.valid_from("Atlantis"),
    pytest.mark.pre_alloc_mutable,
]

PRE_STORAGE = {0x00: 0x01, 0x02: 0x02}
"""Storage of the target before the creation."""

REVERT_DATA = 0x112233
"""The word the inner initcode returns with `REVERT`."""

INNER_INITCODE = Op.MSTORE(0, REVERT_DATA) + Op.REVERT(0, 32)


def outer_initcode(create_opcode: Op) -> Initcode:
    """
    Initcode that runs the inner initcode with `create_opcode`, then stores
    the size of the returned data in slot 0 and its first word in slot 1.
    """
    inner = bytes(INNER_INITCODE)
    assert len(inner) <= 32
    return Initcode(
        deploy_code=Op.STOP,
        initcode_prefix=Op.MSTORE(0, Op.PUSH32(inner.ljust(32, b"\0")))
        + Op.POP(create_opcode(value=0, offset=0, size=len(inner)))
        + Op.SSTORE(0, Op.RETURNDATASIZE)
        + Op.RETURNDATACOPY(0, 0, 32)
        + Op.SSTORE(1, Op.MLOAD(0)),
    )


POST_STORAGE = {0x00: 0x20, 0x01: REVERT_DATA, 0x02: 0x00}
"""Storage of the target after the outer creation."""


@pytest.mark.with_all_create_opcodes
def test_revert_in_create_in_init_tx(
    state_test: StateTestFiller, pre: Alloc, create_opcode: Op
) -> None:
    """
    A contract creation transaction at a storage-only account, whose
    initcode runs a reverting `CREATE` or `CREATE2`.
    """
    initcode = outer_initcode(create_opcode)
    tx = Transaction(sender=pre.fund_eoa(), to=None, data=initcode)
    target = tx.created_contract
    pre[target] = Account(storage=PRE_STORAGE)
    state_test(
        pre=pre,
        tx=tx,
        post={
            target: Account(
                nonce=2,
                code=initcode.deploy_code,
                storage=POST_STORAGE,
            )
        },
    )


@pytest.mark.with_all_create_opcodes
def test_revert_in_create_in_init_opcode(
    state_test: StateTestFiller, pre: Alloc, create_opcode: Op
) -> None:
    """
    `CREATE` or `CREATE2` at a storage-only account, whose initcode runs a
    reverting creation with the same instruction.
    """
    initcode = outer_initcode(create_opcode)
    initcode_bytes = bytes(initcode)
    creator = pre.deploy_contract(
        Op.CALLDATACOPY(0, 0, Op.CALLDATASIZE)
        + Op.SSTORE(1, create_opcode(value=0, offset=0, size=Op.CALLDATASIZE))
    )
    target = compute_create_address(
        address=creator,
        nonce=1,
        salt=0,
        initcode=initcode_bytes,
        opcode=create_opcode,
    )
    pre[target] = Account(storage=PRE_STORAGE)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=creator,
        data=initcode_bytes,
        gas_limit=1_000_000,
    )
    state_test(
        pre=pre,
        tx=tx,
        post={
            creator: Account(nonce=2, storage={1: target}),
            target: Account(
                nonce=2,
                code=initcode.deploy_code,
                storage=POST_STORAGE,
            ),
        },
    )
