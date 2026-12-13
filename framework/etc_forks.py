"""
Ethereum Classic fork definitions for the EELS test framework.

Assembly places this file next to `forks.py` in the framework and appends
`from .etc_forks import *` to it, so the framework collects these classes
like its own forks.

Each fork is built from the previous Ethereum Classic fork and the EIPs it
adopted. Ethereum Classic shares Frontier and Homestead with Ethereum, which
left the chain with the DAO fork during Homestead, and continues from
Homestead.

The block reward is that of the first era of ECIP-1017 (5 ETC) for every
fork, which is the reward of every block a test can produce.
"""

from . import eips
from .forks import Homestead

__all__ = [
    "GasReprice",
    "DieHard",
    "Gotham",
    "DefuseDifficultyBomb",
    "Atlantis",
    "Agharta",
    "Phoenix",
    "Thanos",
    "Magneto",
    "Mystique",
    "Spiral",
]


class GasReprice(eips.EIP150, Homestead):
    """Gas Reprice fork (ECIP-1015), block 2,500,000."""

    pass


class DieHard(eips.EIP160, eips.EIP155, GasReprice):
    """Die Hard fork (ECIP-1010), block 3,000,000."""

    pass


class Gotham(DieHard):
    """
    Gotham fork (ECIP-1017, ECIP-1039), block 5,000,000.

    Its rewards differ from those of the previous forks only from block
    5,000,001 on, which tests do not reach.
    """

    pass


class DefuseDifficultyBomb(Gotham):
    """
    Defuse Difficulty Bomb fork (ECIP-1041), block 5,900,000.

    The bomb it removes adds nothing to the difficulty before block 200,000,
    which tests do not reach.
    """

    pass


class Atlantis(
    eips.EIP214,
    eips.EIP211,
    eips.EIP140,
    eips.EIP198,
    eips.EIP196,
    eips.EIP197,
    eips.EIP170,
    eips.EIP161,
    DefuseDifficultyBomb,
):
    """
    Atlantis fork (ECIP-1054), block 8,772,000.

    It has the Byzantium changes except EIP-649, so the block reward stays
    at 5 ETC. EIP-100 and EIP-658 have no class in the framework.
    """

    pass


class Agharta(eips.EIP1052, eips.EIP1014, eips.EIP145, Atlantis):
    """
    Agharta fork (ECIP-1056), block 9,573,000.

    It has the Constantinople changes as in Petersburg, except EIP-1234.
    """

    pass


class Phoenix(
    eips.EIP2200,
    eips.EIP2028,
    eips.EIP1884,
    eips.EIP1344,
    eips.EIP1108,
    eips.EIP152,
    Agharta,
):
    """Phoenix fork (ECIP-1088), block 10,500,839."""

    pass


class Thanos(Phoenix):
    """
    Thanos fork (ECIP-1099), block 11,700,000.

    It only changes the proof of work, which fixtures do not check.
    """

    pass


class Magneto(eips.EIP2930, eips.EIP2929, Thanos):
    """
    Magneto fork (ECIP-1103), block 13,189,133.

    EIP-2565 and EIP-2718 have no class in the framework.
    """

    pass


class Mystique(eips.EIP3529, Magneto):
    """
    Mystique fork (ECIP-1104), block 14,525,000.

    EIP-3541 has no class in the framework.
    """

    pass


class Spiral(eips.EIP3855, eips.EIP3860, Mystique):
    """
    Spiral fork (ECIP-1109), block 19,250,000.

    EIP-3651 has no class in the framework.
    """

    pass
