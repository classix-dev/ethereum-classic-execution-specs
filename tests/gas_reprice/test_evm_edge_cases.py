"""
Edge cases of the EVM and of block validation that the reused upstream tests
do not reach for the Ethereum Classic forks.

They hold from Gas Reprice on, so they are filled for every fork.
"""

import pytest
from execution_testing import (
    EOA,
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    BlockException,
    Bytecode,
    Conditional,
    Environment,
    Header,
    Initcode,
    Op,
    StateTestFiller,
    Transaction,
    TransactionException,
    compute_create_address,
)
from execution_testing.forks import Fork

SENTINEL = 0xDEAD
"""Initial value of a slot that a test expects to be overwritten with 0."""


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "operation,expected",
    [
        pytest.param(Op.SDIV(2**255, 2**256 - 1), 2**255, id="sdiv_overflow"),
        pytest.param(Op.SIGNEXTEND(32, 0xFF), 0xFF, id="signextend_byte_32"),
        pytest.param(Op.BYTE(32, 2**256 - 1), 0, id="byte_index_32"),
    ],
)
def test_arithmetic_edge_cases(
    state_test: StateTestFiller,
    pre: Alloc,
    operation: Bytecode,
    expected: int,
    fork: Fork,
) -> None:
    """
    `SDIV(-2**255, -1)` overflows to `-2**255`. `SIGNEXTEND` with a byte
    index above 30 and `BYTE` with an index above 31 leave nothing to read:
    the first returns the value unchanged, the second returns 0.
    """
    contract = pre.deploy_contract(
        Op.SSTORE(0, operation), storage={0: SENTINEL}
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=contract,
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    state_test(pre=pre, tx=tx, post={contract: Account(storage={0: expected})})


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "callee_code",
    [
        pytest.param(Op.DUP1, id="dup_on_empty_stack"),
        pytest.param(Op.SWAP1, id="swap_on_empty_stack"),
    ],
)
def test_stack_underflow(
    state_test: StateTestFiller, pre: Alloc, callee_code: Bytecode, fork: Fork
) -> None:
    """A `DUP` or `SWAP` with too few stack items is an exceptional halt."""
    callee = pre.deploy_contract(callee_code)
    caller = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(gas=50_000, address=callee)) + Op.SSTORE(1, 1),
        storage={0: SENTINEL},
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=caller,
        gas_limit=200_000,
        protected=fork.supports_protected_txs(),
    )
    state_test(pre=pre, tx=tx, post={caller: Account(storage={0: 0, 1: 1})})


CALL_DEPTH_GAS = 10**12
"""Enough gas to reach a call depth of 1024 under the 63/64 rule."""


@pytest.mark.valid_from("GasReprice")
def test_call_depth_limit(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A contract calls itself with its depth as call data. The call made at
    depth 1024 fails without running, so the contract at depth 1024 stores
    its depth.
    """
    code = Op.MSTORE(0, Op.ADD(Op.CALLDATALOAD(0), 1)) + Conditional(
        condition=Op.ISZERO(
            Op.CALL(gas=Op.GAS, address=Op.ADDRESS, args_size=32)
        ),
        if_true=Op.SSTORE(0, Op.CALLDATALOAD(0)),
    )
    contract = pre.deploy_contract(code)
    tx = Transaction(
        sender=pre.fund_eoa(amount=CALL_DEPTH_GAS * 100),
        to=contract,
        gas_limit=CALL_DEPTH_GAS,
        protected=fork.supports_protected_txs(),
    )
    state_test(
        env=Environment(gas_limit=CALL_DEPTH_GAS * 2),
        pre=pre,
        tx=tx,
        post={contract: Account(storage={0: 1024})},
    )


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "operation",
    [
        pytest.param(Op.CREATE(value=1), id="create"),
        pytest.param(
            Op.CALLCODE(gas=50_000, address=0x1234, value=1), id="callcode"
        ),
        pytest.param(Op.CALL(gas=50_000, address=0x1234, value=1), id="call"),
    ],
)
def test_value_above_balance(
    state_test: StateTestFiller, pre: Alloc, operation: Bytecode, fork: Fork
) -> None:
    """
    A `CREATE`, `CALLCODE` or `CALL` that sends more than the balance of
    the contract fails without halting the contract, which gets back the
    gas it set aside for the call.
    """
    contract = pre.deploy_contract(
        Op.SSTORE(0, operation) + Op.SSTORE(1, 1),
        storage={0: SENTINEL},
        balance=0,
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=contract,
        gas_limit=200_000,
        protected=fork.supports_protected_txs(),
    )
    state_test(pre=pre, tx=tx, post={contract: Account(storage={0: 0, 1: 1})})


@pytest.mark.valid_from("GasReprice")
def test_call_cost_above_gas_left(
    state_test: StateTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A `CALL` that sends value to a new account costs more than the gas the
    callee has left: the callee halts out of gas, and its caller goes on.
    """
    callee = pre.deploy_contract(
        Op.CALL(gas=0, address=0x1234, value=1), balance=1
    )
    caller = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(gas=30_000, address=callee)) + Op.SSTORE(1, 1),
        storage={0: SENTINEL},
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=caller,
        gas_limit=200_000,
        protected=fork.supports_protected_txs(),
    )
    state_test(
        pre=pre,
        tx=tx,
        post={
            caller: Account(storage={0: 0, 1: 1}),
            callee: Account(balance=1),
        },
    )


@pytest.mark.valid_from("GasReprice")
def test_code_deployed_earlier_in_block(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A transaction runs code that an earlier transaction of the same block
    deployed.
    """
    sender = pre.fund_eoa()
    contract = compute_create_address(address=sender, nonce=0)
    deploy = Transaction(
        sender=sender,
        to=None,
        data=Initcode(deploy_code=Op.SSTORE(0, 1)),
        gas_limit=200_000,
        protected=fork.supports_protected_txs(),
    )
    call = Transaction(
        sender=sender,
        to=contract,
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[deploy, call])],
        post={contract: Account(storage={0: 1})},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("GasReprice")
def test_gas_limit_below_intrinsic_gas(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """A transaction with less gas than its intrinsic gas is invalid."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        gas_limit=20_999,
        error=TransactionException.INTRINSIC_GAS_TOO_LOW,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[tx], exception=TransactionException.INTRINSIC_GAS_TOO_LOW
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.exception_test
@pytest.mark.pre_alloc_mutable
@pytest.mark.valid_from("GasReprice")
def test_sender_with_code(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A transaction whose sender has code is invalid (EIP-3607, which
    applies to every fork).
    """
    sender = EOA(
        key=0x402790500EA083A617EC567407D9EC3BBB3A5C8B812547D9F66E8D7878B8A75D
    )
    pre[sender] = Account(balance=10**18, code=Op.STOP)
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=sender,
        to=recipient,
        value=1,
        error=TransactionException.SENDER_NOT_EOA,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[
            Block(txs=[tx], exception=TransactionException.SENDER_NOT_EOA)
        ],
        post={recipient: Account.NONEXISTENT},
    )


GENESIS_GAS_LIMIT = 8_000_000


@pytest.mark.exception_test
@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "gas_limit",
    [
        pytest.param(
            GENESIS_GAS_LIMIT + GENESIS_GAS_LIMIT // 1024, id="increase"
        ),
        pytest.param(
            GENESIS_GAS_LIMIT - GENESIS_GAS_LIMIT // 1024, id="decrease"
        ),
    ],
)
def test_gas_limit_change_too_large(
    blockchain_test: BlockchainTestFiller, pre: Alloc, gas_limit: int
) -> None:
    """
    A block's gas limit must differ from its parent's by less than 1/1024
    of the parent's.
    """
    blockchain_test(
        genesis_environment=Environment(gas_limit=GENESIS_GAS_LIMIT),
        pre=pre,
        blocks=[
            Block(
                rlp_modifier=Header(gas_limit=gas_limit),
                exception=BlockException.INVALID_GASLIMIT,
            )
        ],
        post={},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("GasReprice")
def test_wrong_gas_used(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """A block's gas used must be the gas its transactions used."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                txs=[tx],
                rlp_modifier=Header(gas_used=21_001),
                exception=BlockException.INVALID_GAS_USED,
            )
        ],
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.valid_from("GasReprice")
def test_storage_written_earlier_in_block(
    blockchain_test: BlockchainTestFiller, pre: Alloc, fork: Fork
) -> None:
    """
    A transaction reads a storage slot that an earlier transaction of the
    same block wrote.
    """
    sender = pre.fund_eoa()
    contract = pre.deploy_contract(
        Op.SSTORE(Op.CALLDATALOAD(0), Op.ADD(Op.SLOAD(0), 1))
    )
    write = Transaction(
        sender=sender,
        to=contract,
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    read = Transaction(
        sender=sender,
        to=contract,
        data=(1).to_bytes(32, "big"),
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[write, read])],
        post={contract: Account(storage={0: 1, 1: 2})},
    )


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize("push_size", range(1, 33))
def test_push_truncated_at_end_of_code(
    state_test: StateTestFiller, pre: Alloc, push_size: int, fork: Fork
) -> None:
    """
    A `PUSHn` at the end of the code with fewer than n bytes after it reads
    the missing bytes as zero and ends the code without an error.

    For every count of bytes present, from none to n - 1, a callee writes
    slot 0 and then runs the truncated `PUSHn`. The caller stores the
    result of each call: 1, and the write of the callee is kept.
    """
    opcode = bytes(Op.PUSH1)[0] + push_size - 1
    callees = [
        pre.deploy_contract(
            bytes(Op.SSTORE(0, 1))
            + bytes([opcode])
            + bytes(range(1, present + 1))
        )
        for present in range(push_size)
    ]
    caller_code = Bytecode()
    for slot, callee in enumerate(callees):
        caller_code += Op.SSTORE(slot, Op.CALL(gas=50_000, address=callee))
    caller = pre.deploy_contract(
        caller_code, storage=dict.fromkeys(range(push_size), SENTINEL)
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=caller,
        gas_limit=100_000 * push_size,
        protected=fork.supports_protected_txs(),
    )
    post = {callee: Account(storage={0: 1}) for callee in callees}
    post[caller] = Account(storage=dict.fromkeys(range(push_size), 1))
    state_test(pre=pre, tx=tx, post=post)


@pytest.mark.valid_from("GasReprice")
@pytest.mark.parametrize(
    "argument",
    [
        pytest.param(Op.PUSH32(2**64), id="2_pow_64"),
        pytest.param(
            Op.ADD(2**64, Op.SUB(Op.NUMBER, 1)), id="2_pow_64_plus_parent"
        ),
        pytest.param(
            Op.ADD(2**128, Op.SUB(Op.NUMBER, 1)), id="2_pow_128_plus_parent"
        ),
        pytest.param(
            Op.ADD(2**255, Op.SUB(Op.NUMBER, 1)), id="2_pow_255_plus_parent"
        ),
        pytest.param(Op.PUSH32(2**256 - 1), id="2_pow_256_minus_1"),
    ],
)
def test_blockhash_argument_above_64_bits(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    argument: Bytecode,
    fork: Fork,
) -> None:
    """
    `BLOCKHASH` of a number of 2**64 or more returns zero, also when the
    low 64 bits of the number are those of a block it would return the hash
    of. In the same call, the hash of the parent block is not zero.
    """
    contract = pre.deploy_contract(
        Op.SSTORE(0, Op.BLOCKHASH(argument))
        + Op.SSTORE(1, Op.ISZERO(Op.BLOCKHASH(Op.SUB(Op.NUMBER, 1)))),
        storage={0: SENTINEL, 1: SENTINEL},
    )
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=contract,
        gas_limit=100_000,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        pre=pre,
        blocks=[Block(), Block(txs=[tx])],
        post={contract: Account(storage={0: 0, 1: 0})},
    )
