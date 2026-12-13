"""
The identity precompile (0x04) in Frontier and Homestead, when a call succeeds.

The precompile returns its input and costs 15 gas plus 3 gas for each word
of the input. A call that is given that gas succeeds, and a call that is
given one gas less fails and writes nothing. The returned data is copied
into the memory region of the call, as far as that region goes: the call
does not touch the bytes it has no data for.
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

IDENTITY = 4
INPUT = bytes(range(1, 65))
"""The memory from offset 0 when the call is made: the input is a prefix."""
FILL = b"\xff" * 64
"""The memory at the return offset before the call."""
RETURN_OFFSET = 64


def identity_cost(size: int) -> int:
    """Return the gas of the precompile for an input of `size` bytes."""
    return 15 + 3 * ((size + 31) // 32)


@pytest.mark.valid_from("Frontier")
@pytest.mark.valid_until("Homestead")
@pytest.mark.with_all_call_opcodes
@pytest.mark.parametrize("enough_gas", [True, False])
@pytest.mark.parametrize(
    "size,return_size",
    [
        pytest.param(0, 0, id="empty"),
        pytest.param(1, 1, id="1_byte"),
        pytest.param(31, 31, id="31_bytes"),
        pytest.param(32, 32, id="32_bytes"),
        pytest.param(33, 33, id="33_bytes"),
        pytest.param(32, 16, id="return_region_shorter"),
        pytest.param(32, 64, id="return_region_longer"),
        pytest.param(33, 0, id="no_return_region"),
    ],
)
def test_identity_returns_its_input(
    state_test: StateTestFiller,
    pre: Alloc,
    call_opcode: Op,
    size: int,
    return_size: int,
    enough_gas: bool,
    fork: Fork,
) -> None:
    """
    A contract fills its memory, calls the precompile with the first
    `size` bytes and a return region of `return_size` bytes, and stores the
    result of the call and the return region.
    """
    gas = identity_cost(size) - (0 if enough_gas else 1)
    caller = pre.deploy_contract(
        Op.MSTORE(0, int.from_bytes(INPUT[:32]))
        + Op.MSTORE(32, int.from_bytes(INPUT[32:]))
        + Op.MSTORE(RETURN_OFFSET, int.from_bytes(FILL[:32]))
        + Op.MSTORE(RETURN_OFFSET + 32, int.from_bytes(FILL[32:]))
        + Op.SSTORE(
            0,
            call_opcode(
                gas=gas,
                address=IDENTITY,
                args_offset=0,
                args_size=size,
                ret_offset=RETURN_OFFSET,
                ret_size=return_size,
            ),
        )
        + Op.SSTORE(1, Op.MLOAD(RETURN_OFFSET))
        + Op.SSTORE(2, Op.MLOAD(RETURN_OFFSET + 32))
    )

    region = bytearray(FILL)
    if enough_gas:
        copied = min(size, return_size)
        region[:copied] = INPUT[:copied]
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
            caller: Account(
                storage={
                    0: int(enough_gas),
                    1: int.from_bytes(region[:32]),
                    2: int.from_bytes(region[32:]),
                }
            )
        },
    )
