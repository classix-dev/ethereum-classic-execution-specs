"""
Calls with a gas argument of 2^64 or more, before EIP-150.

Before EIP-150, which Ethereum Classic adopted in Gas Reprice, a call
charges the whole gas argument to the calling frame. A gas argument that
does not fit in 64 bits is always more than the frame has, so the frame
halts out of gas: its storage writes are reverted and the transaction
consumes all its gas.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Op,
    StateTestFiller,
    Transaction,
)
from execution_testing.forks import Fork

SENDER_BALANCE = 10**18
GAS_LIMIT = 100_000
GAS_PRICE = 10


@pytest.mark.valid_from("Frontier")
@pytest.mark.valid_until("Homestead")
@pytest.mark.with_all_call_opcodes
@pytest.mark.parametrize(
    "gas",
    [pytest.param(2**64, id="2^64"), pytest.param(2**255, id="2^255")],
)
def test_call_gas_above_64_bits(
    state_test: StateTestFiller,
    pre: Alloc,
    call_opcode: Op,
    gas: int,
    fork: Fork,
) -> None:
    """
    A contract calls another one with the gas argument `gas`, stores the
    result of the call, then stores a marker. The call runs the frame out
    of gas, so neither value is stored and the sender pays for all the gas
    of the transaction.
    """
    callee = pre.deploy_contract(Op.STOP)
    caller = pre.deploy_contract(
        Op.SSTORE(0, call_opcode(gas=gas, address=callee))
        + Op.SSTORE(1, 1)
        + Op.STOP
    )
    sender = pre.fund_eoa(amount=SENDER_BALANCE)
    tx = Transaction(
        sender=sender,
        to=caller,
        gas_limit=GAS_LIMIT,
        gas_price=GAS_PRICE,
        protected=fork.supports_protected_txs(),
    )
    state_test(
        pre=pre,
        tx=tx,
        post={
            caller: Account(storage={}),
            sender: Account(
                nonce=1, balance=SENDER_BALANCE - GAS_LIMIT * GAS_PRICE
            ),
        },
    )
