"""
`SSTORE` gas and refunds of EIP-2200, adopted by Phoenix, in cases the
reused upstream tests do not reach for the Ethereum Classic forks.

The refunds show in the sender balance, which the fixture state root
covers. Each test also states the balance it expects, from the gas used
and the refund that the framework computes from the rules of EIP-2200 and
of the later forks, not from the specification, so that `fill` itself
checks the refund.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Bytecode,
    Op,
    StateTestFiller,
    Transaction,
)
from execution_testing.forks import Fork

SENTINEL = 0xDEAD
"""Initial value of a slot that a test expects to be overwritten with 0."""

SENDER_BALANCE = 10**18
GAS_PRICE = 10


def final_balance(fork: Fork, code: Bytecode) -> int:
    """
    Return the balance of the sender of a transaction that runs `code`, a
    transaction without data: its balance before, less the gas used and
    not refunded, at `GAS_PRICE`. The gas used is the intrinsic gas and
    the cost of the code, and the refund is that of the code, up to the
    share of the gas used that the fork allows.
    """
    used = fork.transaction_intrinsic_cost_calculator()() + code.gas_cost(fork)
    refund = min(code.refund(fork), used // fork.max_refund_quotient())
    return SENDER_BALANCE - (used - refund) * GAS_PRICE


@pytest.mark.valid_from("Phoenix")
@pytest.mark.parametrize("gas", [2_300, 2_306])
def test_sstore_with_stipend_gas(
    state_test: StateTestFiller, pre: Alloc, fork: Fork, gas: int
) -> None:
    """
    `SSTORE` halts out of gas when no more than 2300 gas is left, even if
    the write would cost less.

    The callee gets `gas` and spends 6 on two pushes: with 2300 it has
    2294 left at the `SSTORE`, with 2306 it has 2300 left. Both halt, and
    the call uses all `gas`. The caller then clears its slot 0, which is
    refunded, and sets its slot 1.
    """
    callee = pre.deploy_contract(Op.SSTORE(0, 0))
    code = Op.SSTORE(
        0,
        Op.CALL(gas=gas, address=callee, inner_call_cost=gas),
        original_value=SENTINEL,
        current_value=SENTINEL,
        new_value=0,
    ) + Op.SSTORE(1, 1)
    caller = pre.deploy_contract(code, storage={0: SENTINEL})
    sender = pre.fund_eoa(amount=SENDER_BALANCE)
    tx = Transaction(
        sender=sender, to=caller, gas_limit=200_000, gas_price=GAS_PRICE
    )
    state_test(
        pre=pre,
        tx=tx,
        post={
            caller: Account(storage={0: 0, 1: 1}),
            sender: Account(nonce=1, balance=final_balance(fork, code)),
        },
    )


@pytest.mark.valid_from("Phoenix")
@pytest.mark.parametrize(
    "writes",
    [
        pytest.param((0, 2), id="clear_then_set"),
        pytest.param((2, 1), id="update_then_restore"),
        pytest.param((0, 1), id="clear_then_restore"),
    ],
)
def test_sstore_refund_adjustments(
    state_test: StateTestFiller,
    pre: Alloc,
    fork: Fork,
    writes: tuple[int, int],
) -> None:
    """
    Writing a slot twice in a transaction adjusts the refund of the first
    write: setting a cleared slot again takes back the clearing refund, and
    restoring a slot's original value refunds most of the first write.
    """
    code = Bytecode()
    current = 1
    for index, value in enumerate(writes):
        code += Op.SSTORE(
            0,
            value,
            original_value=1,
            current_value=current,
            new_value=value,
            key_warm=index > 0,
        )
        current = value
    contract = pre.deploy_contract(code, storage={0: 1})
    sender = pre.fund_eoa(amount=SENDER_BALANCE)
    tx = Transaction(
        sender=sender, to=contract, gas_limit=100_000, gas_price=GAS_PRICE
    )
    state_test(
        pre=pre,
        tx=tx,
        post={
            contract: Account(storage={0: writes[-1]}),
            sender: Account(nonce=1, balance=final_balance(fork, code)),
        },
    )
