"""
Precompiles of Wasp.

Wasp has the precompiles of Spiral and none of the EIPs that ECIP-1132
omits or defers: the point evaluation of EIP-4844 (0x0A), the BLS12-381
operations of EIP-2537 (0x0B to 0x11) and the secp256r1 verification of
EIP-7951 (0x100) are empty accounts. `MODEXP` keeps the gas cost of
EIP-2565, without the increase of EIP-7883, and the input sizes of any
length, without the bound of 1024 bytes of EIP-7823.
"""

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)

ABSENT_PRECOMPILES = [
    pytest.param(0x0A, id="point_evaluation_eip4844"),
    *(
        pytest.param(address, id=f"bls12_381_{address:#04x}_eip2537")
        for address in range(0x0B, 0x12)
    ),
    pytest.param(0x100, id="p256verify_eip7951"),
]


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("address", ABSENT_PRECOMPILES)
def test_absent_precompile_is_empty_account(
    blockchain_test: BlockchainTestFiller, pre: Alloc, address: int
) -> None:
    """
    A call to the address, with 32 bytes of input and 100 gas, less than
    any of these precompiles costs, succeeds and returns nothing, as a call
    to an account without code, and the account is not created. The caller
    stores the result of the call, 1, and the size of the returned data,
    0.
    """
    caller = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(100, address, 0, 0, 32, 0, 32))
        + Op.SSTORE(1, Op.RETURNDATASIZE)
        + Op.SSTORE(2, 1)
    )
    tx = Transaction(sender=pre.fund_eoa(), to=caller, gas_limit=200_000)
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={
            caller: Account(storage={0: 1, 1: 0, 2: 1}),
            Address(address): Account.NONEXISTENT,
        },
    )


BASE_LENGTH = 1025
"""A base one byte longer than the bound of EIP-7823."""

MODEXP_GAS = 5547
"""
The gas cost of the call, under EIP-2565: the multiplication complexity is
the square of the number of words of the longer of the base and the
modulus, 129 ** 2 = 16641, the iteration count of an exponent of 2 is 1,
and the cost is 16641 * 1 // 3.
"""


@pytest.mark.valid_from("Wasp")
def test_modexp_long_base(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `MODEXP` of a base of 1025 bytes whose value is 3, an exponent of 2 and
    a modulus of 5 returns 4. Given exactly its cost under EIP-2565, 5547,
    the call succeeds; given one gas less, it fails. With the bound of
    EIP-7823 it would fail, and with the cost of EIP-7883 it would need
    more gas.
    """
    input_size = 96 + BASE_LENGTH + 2
    setup = (
        Op.MSTORE(0, BASE_LENGTH)
        + Op.MSTORE(32, 1)
        + Op.MSTORE(64, 1)
        + Op.MSTORE8(96 + BASE_LENGTH - 1, 3)
        + Op.MSTORE8(96 + BASE_LENGTH, 2)
        + Op.MSTORE8(96 + BASE_LENGTH + 1, 5)
    )
    caller = pre.deploy_contract(
        setup
        + Op.SSTORE(0, Op.CALL(MODEXP_GAS, 0x05, 0, 0, input_size, 2000, 1))
        + Op.SSTORE(1, Op.SHR(248, Op.MLOAD(2000)))
        + Op.SSTORE(
            2, Op.CALL(MODEXP_GAS - 1, 0x05, 0, 0, input_size, 3000, 1)
        )
    )
    tx = Transaction(sender=pre.fund_eoa(), to=caller, gas_limit=1_000_000)
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={caller: Account(storage={0: 1, 1: 4, 2: 0})},
    )
