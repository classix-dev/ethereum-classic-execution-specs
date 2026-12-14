# Unit tests of the specification

The tests in this directory call the functions of the Ethereum Classic fork packages directly and compare their results with values taken from the ECIPs and from Ethereum Classic mainnet. They produce no fixtures.

## What they check

The fixtures of this repository are filled with the specification as the oracle: a client is right when it agrees with the specification. These tests check the oracle itself, where no EELS test backs it and no fixture can reach it.

| File | Rule |
| --- | --- |
| `test_rewards.py` | Block and ommer rewards of ECIP-1017 and ECIP-1039, in every era. |
| `test_difficulty_bomb.py` | The pause of the difficulty bomb (ECIP-1010) and its removal (ECIP-1041). |
| `test_ommers.py` | Ommer validation, which the ommer fixtures (`tests/eth_frontier/ommers/`) also check through whole blocks. |
| `test_ecip1131.py` | The base fee pinned at 0 and the validation of the ommers numbered before the activation block of Wasp (ECIP-1131), one rule per case. |
| `test_proof_of_work.py` | The proof of work check of every fork, and the hash it seals for both shapes of the header of Wasp. |
| `test_etchash.py` | Etchash (ECIP-1099), with mainnet block 11,700,000. |
| `test_transaction_decoding.py` | Decoding of the transactions of a block body, from Magneto on. |
| `test_fork_documentation.py` | The documentation of each fork agrees with its definitions. |

## What they do not check

They do not test any client. Fixtures cannot express these rules, for reasons of the EELS test framework and fixture formats:

- the framework pays one block reward per fork, whatever the block number, so ECIP-1017 eras cannot be filled. The ommer fixtures (`tests/eth_frontier/ommers/`), which are written outside `fill`, pay the ommer rewards of the first era only;
- the eras, the bomb pause and the bomb removal start at block numbers that a blockchain fixture, starting at block 0, does not reach. A chain can start at a higher block number, but the framework then writes the reward of the fork, not that of the era. The difficulty fixtures (see [Difficulty fixtures](../../README.md#difficulty-fixtures)) reach the bomb pause and the bomb removal, at the block numbers of mainnet;
- the framework does not build block bodies that do not decode;
- fixtures are filled and run without proof of work.

A client checks the rules that blockchain fixtures cannot express with its own tests. The expected values in these files are the reference for them: a client test of the same rule should use the same inputs and expect the same results.

## Running them

```
tools/etc.py run uv run pytest tests/etc_spec
```
