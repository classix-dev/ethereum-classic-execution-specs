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

__all__: list[str] = []
