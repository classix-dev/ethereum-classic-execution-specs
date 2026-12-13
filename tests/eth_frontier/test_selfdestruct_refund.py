"""
The refund of `SELFDESTRUCT` in Frontier and Homestead.

A transaction gets 24000 gas refunded for each account it destroys, not
for each `SELFDESTRUCT` it runs. An account that is called again after it
destroyed itself still has its code until the end of the transaction, so it
can destroy itself again, and the second time it earns no refund.

The refund is capped at half the gas used, so the transaction burns gas to
stay below the cap. The refund shows in the balance of the sender, which
each test states from the gas used and the refund, as the framework
computes them.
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

SENDER_BALANCE = 10**18
GAS_PRICE = 10
REFUND = 24_000
"""Gas refunded for each account that a transaction destroys."""
BURNED_SLOTS = 5
"""
Slots set to burn 100000 gas, so that the refund of two accounts, 48000,
stays below half the gas used.
"""


@pytest.mark.valid_from("Frontier")
@pytest.mark.valid_until("Homestead")
@pytest.mark.parametrize(
    "accounts,calls",
    [
        pytest.param(1, 2, id="one_account_called_twice"),
        pytest.param(1, 3, id="one_account_called_three_times"),
        pytest.param(2, 2, id="two_accounts_called_once"),
    ],
)
def test_selfdestruct_refund_once_per_account(
    state_test: StateTestFiller,
    pre: Alloc,
    fork: Fork,
    accounts: int,
    calls: int,
) -> None:
    """
    A contract calls `calls` times the accounts that destroy themselves,
    in turn, and then burns gas. The transaction is refunded 24000 gas for
    each of the `accounts` accounts, however many times it calls them.
    """
    beneficiary = pre.fund_eoa(amount=0)
    destroyers = [
        pre.deploy_contract(Op.SELFDESTRUCT(beneficiary), balance=1)
        for _ in range(accounts)
    ]
    code = Bytecode()
    for call in range(calls):
        code += Op.POP(
            Op.CALL(
                gas=50_000,
                address=destroyers[call % accounts],
                inner_call_cost=Op.SELFDESTRUCT(beneficiary).gas_cost(fork),
            )
        )
    for slot in range(BURNED_SLOTS):
        code += Op.SSTORE(slot, 1)
    caller = pre.deploy_contract(code)
    sender = pre.fund_eoa(amount=SENDER_BALANCE)
    tx = Transaction(
        sender=sender,
        to=caller,
        gas_limit=300_000,
        gas_price=GAS_PRICE,
        protected=fork.supports_protected_txs(),
    )

    used = fork.transaction_intrinsic_cost_calculator()() + code.gas_cost(fork)
    refund = min(accounts * REFUND, used // fork.max_refund_quotient())
    assert refund == accounts * REFUND
    state_test(
        pre=pre,
        tx=tx,
        post={
            caller: Account(storage=dict.fromkeys(range(BURNED_SLOTS), 1)),
            beneficiary: Account(balance=accounts),
            **dict.fromkeys(destroyers, Account.NONEXISTENT),
            sender: Account(
                nonce=1,
                balance=SENDER_BALANCE - (used - refund) * GAS_PRICE,
            ),
        },
    )
