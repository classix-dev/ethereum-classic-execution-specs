"""
Contract creation at an address whose account has storage but no code and
a zero nonce.

The collision rule of EIP-684 looks at the code and the nonce of the
target, not at its storage, so such an account does not stop a creation:
the storage is cleared and the initcode runs. A failed initcode leaves the
account as it was. Accounts of this shape exist on Ethereum Classic.

The upstream tests of this rule, in `tests/frontier/create/
test_create_collision.py`, are skipped upstream, where they wait on
EIP-8253, which no Ethereum Classic fork has. These tests cover the rule
for every Ethereum Classic fork, with `CREATE` from Gas Reprice and
`CREATE2` from Agharta.
"""

from typing import Tuple

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Bytecode,
    Fork,
    GasConsumer,
    Initcode,
    Op,
    StateTestFiller,
    Transaction,
    compute_create_address,
)

pytestmark = [
    pytest.mark.valid_from("GasReprice"),
    pytest.mark.pre_alloc_mutable,
]

PRE_STORAGE = {0x01: 0x01, 0x02: 0x02}
"""Storage of the target before the creation."""

PROBE_INITCODE = Initcode(
    deploy_code=Op.STOP,
    initcode_prefix=Op.SSTORE(0, Op.ADD(Op.SLOAD(1), 1)),
)
"""
Initcode that stores in slot 0 one more than slot 1: 1 if the storage was
cleared before it ran, 2 if not.
"""

POST_STORAGE = {0x00: 0x01, 0x01: 0x00, 0x02: 0x00}
"""Storage of the target after a creation that succeeded."""

OUTCOMES = [
    pytest.param("success", id="success"),
    pytest.param("revert", id="revert"),
    pytest.param("out_of_gas", id="out_of_gas"),
]


def created_nonce(fork: Fork) -> int:
    """Nonce of a new contract: one from EIP-161 on, zero before."""
    return 1 if fork.is_eip_enabled(161) else 0


def target_case(
    outcome: str, fork: Fork, balance: int
) -> Tuple[Bytecode, Account]:
    """
    Return the initcode of an outcome and the target account it leaves.

    Before EIP-140 `REVERT` is an undefined instruction, which also fails
    the initcode.
    """
    if outcome == "success":
        return PROBE_INITCODE, Account(
            nonce=created_nonce(fork),
            balance=balance,
            code=PROBE_INITCODE.deploy_code,
            storage=POST_STORAGE,
        )
    retained = Account(nonce=0, balance=balance, code=b"", storage=PRE_STORAGE)
    if outcome == "revert":
        return Op.REVERT(0, 0), retained
    return GasConsumer.out_of_gas(fork), retained


@pytest.mark.parametrize("outcome", OUTCOMES)
@pytest.mark.parametrize("balance", [0, 1])
def test_create_tx_storage_only_target(
    state_test: StateTestFiller,
    pre: Alloc,
    fork: Fork,
    outcome: str,
    balance: int,
) -> None:
    """
    A contract creation transaction at a storage-only account clears its
    storage and deploys. A failed initcode leaves the account unchanged.
    """
    initcode, target_post = target_case(outcome, fork, balance)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=None,
        data=initcode,
        gas_limit=500_000,
        protected=fork.supports_protected_txs(),
    )
    target = tx.created_contract
    pre[target] = Account(balance=balance, storage=PRE_STORAGE)
    state_test(pre=pre, tx=tx, post={target: target_post})


@pytest.mark.parametrize("outcome", OUTCOMES)
@pytest.mark.parametrize("balance", [0, 1])
@pytest.mark.with_all_create_opcodes
def test_create_opcode_storage_only_target(
    state_test: StateTestFiller,
    pre: Alloc,
    fork: Fork,
    create_opcode: Op,
    outcome: str,
    balance: int,
) -> None:
    """
    `CREATE` and `CREATE2` at a storage-only account clear its storage and
    deploy, and return the address. A failed initcode leaves the account
    unchanged, and the instruction returns zero. A failed initcode uses
    the gas it was given, and the creator keeps 1/64 of its gas (EIP-150),
    which the gas limit makes enough for the writes that follow.
    """
    initcode, target_post = target_case(outcome, fork, balance)
    assert len(initcode) <= 32
    creator = pre.deploy_contract(
        Op.MSTORE(0, Op.PUSH32(bytes(initcode).ljust(32, b"\0")))
        + Op.SSTORE(1, create_opcode(value=0, offset=0, size=len(initcode)))
        + Op.SSTORE(2, 1),
        storage={1: 0xDEAD},
    )
    target = compute_create_address(
        address=creator,
        nonce=1,
        salt=0,
        initcode=initcode,
        opcode=create_opcode,
    )
    pre[target] = Account(balance=balance, storage=PRE_STORAGE)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=creator,
        gas_limit=5_000_000,
        protected=fork.supports_protected_txs(),
    )
    created = target if outcome == "success" else 0
    state_test(
        pre=pre,
        tx=tx,
        post={
            target: target_post,
            creator: Account(storage={1: created, 2: 1}),
        },
    )


def test_create_tx_storage_only_target_later_tx(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    The storage that a creation cleared stays cleared for a later
    transaction of the same block, which reads the old slots as zero.
    """
    runtime = Op.SSTORE(3, Op.ADD(Op.SLOAD(2), 1))
    initcode = Initcode(
        deploy_code=runtime,
        initcode_prefix=Op.SSTORE(0, Op.ADD(Op.SLOAD(1), 1)),
    )
    sender = pre.fund_eoa()
    create = Transaction(
        sender=sender,
        to=None,
        data=initcode,
        gas_limit=500_000,
        protected=fork.supports_protected_txs(),
    )
    target = create.created_contract
    pre[target] = Account(storage=PRE_STORAGE)
    call = Transaction(
        sender=sender,
        to=target,
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[create, call])],
        post={
            target: Account(
                nonce=created_nonce(fork),
                code=runtime,
                storage={**POST_STORAGE, 0x03: 0x01},
            )
        },
    )
