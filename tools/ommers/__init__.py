"""
Blockchain test fixtures whose blocks include ommers.

The EELS test framework does not build blocks with ommers: the ommers of a
`Block` never reach the transition tool, and the fixtures it writes have no
ommer headers. The EELS specification validates ommers and pays their
rewards, and the EELS transition tool pays ommer rewards when it is given
ommers, so this package builds the chains itself with those pieces:

- `chain.py` builds a chain block by block with the EELS transition tool,
  and writes it as a `blockchain_test` fixture with the EELS fixture
  models; it also holds the decorator that declares the tests;
- `__main__.py` writes the fixtures of every test for the selected forks
  into the output directory of `fill`.

The tests are in `tests/eth_frontier/ommers/cases.py`, one function each,
whose docstring says which rule it checks. They are Frontier rules, so they
are under the directory of the Frontier tests.

Run it through `tools/etc.py ommers`, which assembles the EELS checkout and
runs this package in its environment, from this repository.
"""
