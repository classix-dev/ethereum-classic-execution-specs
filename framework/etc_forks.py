"""
Ethereum Classic fork definitions for the EELS test framework.

Assembly places this file next to `forks.py` in the framework and appends
`from .etc_forks import *` to it, so the framework collects these classes
like its own forks.

Each fork is built from the previous Ethereum Classic fork and the EIPs it
adopted. Ethereum Classic shares Frontier and Homestead with Ethereum, which
left the chain with the DAO fork during Homestead, and continues from
Homestead.

Every fork has the block reward of Frontier, 5 ETC.
"""

from . import eips
from .forks import Homestead

__all__ = [
    "GasReprice",
    "DieHard",
]


class GasReprice(eips.EIP150, Homestead):
    """Gas Reprice fork (ECIP-1015), block 2,500,000."""

    pass


class DieHard(eips.EIP160, eips.EIP155, GasReprice):
    """Die Hard fork (ECIP-1010), block 3,000,000."""

    pass
