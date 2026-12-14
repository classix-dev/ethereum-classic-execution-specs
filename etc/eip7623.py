"""
No calldata floor: Ethereum Classic has not adopted [EIP-7623].

From Prague on, the EELS transactions compute two intrinsic costs: the
regular cost, and a floor on the cost of calldata that a transaction pays
when its execution uses less. The recipes of the fork packages that take
these transactions make `calculate_intrinsic_cost` of `transactions.py`
compute the floor with `no_calldata_floor` (change EIP-7623). A floor of
zero never applies, so a transaction pays its regular cost, as before
Prague.

[EIP-7623]: https://eips.ethereum.org/EIPS/eip-7623
"""

from ethereum_types.numeric import Uint


def no_calldata_floor() -> Uint:
    """
    The calldata floor of a transaction, which is zero without
    [EIP-7623].

    [EIP-7623]: https://eips.ethereum.org/EIPS/eip-7623
    """
    return Uint(0)
