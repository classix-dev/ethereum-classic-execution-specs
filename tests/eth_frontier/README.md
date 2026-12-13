# Frontier tests

Tests of Frontier that EELS does not have. Frontier is shared with Ethereum, so its package and class are those of EELS; the directory has the `eth_` prefix because EELS has its own `tests/frontier/`.

- `ommers/`: the ommer tests, whose fixtures `fill` cannot build. See [Ommer fixtures](../../README.md#ommer-fixtures).
- `difficulty/`: the inputs of the difficulty fixtures, which `tools/difficulty/` turns into fixtures. See [Difficulty fixtures](../../README.md#difficulty-fixtures).
- `test_call_gas_above_64_bits.py`: calls with a gas argument of 2^64 or more before EIP-150.
- `test_invalid_headers.py`: blocks whose header is wrong.
- `test_selfdestruct_refund.py`: the refund of `SELFDESTRUCT`.
- `test_identity.py`: the identity precompile.
