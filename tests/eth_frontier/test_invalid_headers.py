"""
Blocks whose header disagrees with its parent or with the block's content,
or has a field that its fork does not have.

These checks hold for every fork, Frontier included, so they are filled
for all of them, but the base fee field only for the forks that do not
have it. Each block carries one value transfer, and one header field is
changed or added, so that the field is the only thing wrong with the
block. A block with the timestamp of its parent also gets the difficulty
that this timestamp gives. The valid block with the same transfer shows
that a block is rejected for the changed field alone.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    BlockException,
    Bytes,
    Environment,
    Hash,
    Header,
    Transaction,
)
from execution_testing.base_types import Bloom
from execution_testing.forks import Fork

GAS_USED = 21_000
"""Gas used by a value transfer."""
GENESIS_GAS_LIMIT = 8_000_000
GENESIS_TIMESTAMP = 1_000
GENESIS_DIFFICULTY = 0x20000

DIFFICULTY_AFTER_ZERO_SECONDS = GENESIS_DIFFICULTY + GENESIS_DIFFICULTY // 2048
"""
Difficulty of a block with the timestamp of its parent, the genesis: the
adjustment factor is 1 in every fork for a parent without ommers, and the
bomb adds nothing at block 1.
"""


@pytest.mark.exception_test
@pytest.mark.valid_from("Frontier")
@pytest.mark.parametrize(
    "header,exception",
    [
        pytest.param(
            Header(state_root=Hash(1)),
            BlockException.INVALID_STATE_ROOT,
            id="state_root",
        ),
        pytest.param(
            Header(transactions_trie=Hash(1)),
            BlockException.INVALID_TRANSACTIONS_ROOT,
            id="transactions_root",
        ),
        pytest.param(
            Header(receipts_root=Hash(1)),
            BlockException.INVALID_RECEIPTS_ROOT,
            id="receipts_root",
        ),
        pytest.param(
            Header(gas_used=GAS_USED + 1),
            BlockException.INVALID_GAS_USED,
            id="gas_used",
        ),
        pytest.param(
            Header(logs_bloom=Bloom(1)),
            BlockException.INVALID_LOG_BLOOM,
            id="logs_bloom",
        ),
        pytest.param(
            Header(ommers_hash=Hash(1)),
            BlockException.INVALID_UNCLES_HASH,
            id="ommers_hash",
        ),
        pytest.param(
            Header(gas_used=GENESIS_GAS_LIMIT + 1),
            BlockException.INVALID_GAS_USED_ABOVE_LIMIT,
            id="gas_used_above_gas_limit",
        ),
        pytest.param(
            Header(
                timestamp=GENESIS_TIMESTAMP,
                difficulty=DIFFICULTY_AFTER_ZERO_SECONDS,
            ),
            BlockException.INVALID_BLOCK_TIMESTAMP_OLDER_THAN_PARENT,
            id="timestamp_of_parent",
        ),
        pytest.param(
            Header(number=0),
            BlockException.INVALID_BLOCK_NUMBER,
            id="number_zero",
        ),
        pytest.param(
            Header(number=2),
            BlockException.INVALID_BLOCK_NUMBER,
            id="number_skips_one",
        ),
        pytest.param(
            Header(extra_data=Bytes(b"\x00" * 33)),
            BlockException.EXTRA_DATA_TOO_BIG,
            id="extra_data_33_bytes",
        ),
        pytest.param(
            Header(difficulty=1),
            BlockException.INVALID_DIFFICULTY,
            id="difficulty",
        ),
        pytest.param(
            Header(parent_hash=Hash(1)),
            BlockException.UNKNOWN_PARENT,
            id="parent_hash",
        ),
        # The forks before Wasp do not have the base fee of EIP-1559, so
        # the header gets a field its fork does not have. The base fee of
        # Wasp is tested in `tests/wasp`.
        pytest.param(
            Header(base_fee_per_gas=7),
            BlockException.INCORRECT_BLOCK_FORMAT,
            id="base_fee",
            marks=pytest.mark.valid_until("Spiral"),
        ),
    ],
)
def test_invalid_header(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    header: Header,
    exception: BlockException,
    fork: Fork,
) -> None:
    """A block with the changed header field is invalid."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        genesis_environment=Environment(
            gas_limit=GENESIS_GAS_LIMIT,
            timestamp=GENESIS_TIMESTAMP,
            difficulty=GENESIS_DIFFICULTY,
        ),
        pre=pre,
        blocks=[Block(txs=[tx], rlp_modifier=header, exception=exception)],
        post={recipient: Account.NONEXISTENT},
    )


@pytest.mark.valid_from("Frontier")
def test_valid_header(
    blockchain_test: BlockchainTestFiller,
    pre: Alloc,
    fork: Fork,
) -> None:
    """The block of `test_invalid_header`, with no field changed, is valid."""
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(
        sender=pre.fund_eoa(),
        to=recipient,
        value=1,
        protected=fork.supports_protected_txs(),
    )
    blockchain_test(
        genesis_environment=Environment(
            gas_limit=GENESIS_GAS_LIMIT,
            timestamp=GENESIS_TIMESTAMP,
            difficulty=GENESIS_DIFFICULTY,
        ),
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={recipient: Account(balance=1)},
    )
