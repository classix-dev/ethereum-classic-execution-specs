# Unit tests of the specification

The tests in this directory call the functions of the Ethereum Classic fork packages directly and compare their results with values taken from the ECIPs. They produce no fixtures.

## What they check

The fixtures of this repository are filled with the specification as the oracle: a client is right when it agrees with the specification. These tests check the oracle itself, where no EELS test backs it and no fixture can reach it.

| File | Rule |
| --- | --- |
| `test_rewards.py` | Block and ommer rewards. |
| `test_difficulty_bomb.py` | The difficulty bomb and its pause (ECIP-1010). |
| `test_ommers.py` | Ommer validation, which the ommer fixtures (`tests/eth_frontier/ommers/`) also check through whole blocks. |
| `test_proof_of_work.py` | The proof of work check of every fork. |
| `test_fork_documentation.py` | The documentation of each fork agrees with its definitions. |

## What they do not check

They do not test any client. Fixtures cannot express these rules, for reasons of the EELS test framework and fixture formats:

- the bomb pause starts at a block number that a blockchain fixture, starting at block 0, does not reach; the difficulty fixtures (see [Difficulty fixtures](../../README.md#difficulty-fixtures)) do, at the block numbers of mainnet;
- fixtures are filled and run without proof of work.

A client checks the rules that blockchain fixtures cannot express with its own tests. The expected values in these files are the reference for them: a client test of the same rule should use the same inputs and expect the same results.

## Running them

```
tools/etc.py run uv run pytest tests/etc_spec
```
