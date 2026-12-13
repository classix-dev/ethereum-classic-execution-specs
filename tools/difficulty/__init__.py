"""
Difficulty fixtures: the difficulty of a block, from the specification.

A difficulty fixture holds the inputs of the difficulty of a block (its
number and timestamp, and the timestamp, difficulty and ommers of its
parent) and the difficulty the specification gives for them. The EELS test
framework has no difficulty tests, and `fill` writes none, so this package
writes them:

- `__main__.py` combines the values of
  `tests/eth_frontier/difficulty/vectors.py` into the vectors of every fork
  with an activation block, calls `calculate_block_difficulty` of the fork
  package for each, and writes one file per fork; the generator has no
  difficulty arithmetic of its own, so the fixtures cannot disagree with
  the specification.

The block numbers are mainnet block numbers, as the difficulty bomb is
defined for them.

Run it through `tools/etc.py difficulty`, which assembles the EELS checkout
and runs this package in its environment, from this repository.
"""
