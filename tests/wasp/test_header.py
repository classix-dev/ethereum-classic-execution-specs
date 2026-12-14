"""
The header and the body of a Wasp block (ECIP-1131).

A header is the list of the 15 fields of the forks before and the base fee
of EIP-1559, 16 items. The header fields that Ethereum added after the
Merge make a block invalid. A block with a list of withdrawals in its body
(ECIP-1131 test case 13) is a test of the ommer generator,
`withdrawals_in_body` in `tests/eth_frontier/ommers/cases.py`, as `fill`
does not write such a body.

The tests start Wasp at the genesis block. The test cases of ECIP-1131
that a docstring names are those of its "Test Cases" section.
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    BlockException,
    Environment,
    Hash,
    Header,
    Transaction,
)

POST_MERGE_FIELDS = {
    "withdrawals_root": Hash(0),
    "blob_gas_used": 0,
    "excess_blob_gas": 0,
    "parent_beacon_block_root": Hash(0),
    "requests_hash": Hash(0),
}
"""The header fields of Ethereum after the base fee, in their order."""


def header_with(*names: str) -> Header:
    """Return a header modifier that adds the post-Merge fields `names`."""
    return Header(**{name: POST_MERGE_FIELDS[name] for name in names})


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "header",
    [
        pytest.param(header_with("withdrawals_root"), id="17_items"),
        pytest.param(
            header_with(
                "withdrawals_root",
                "blob_gas_used",
                "excess_blob_gas",
                "parent_beacon_block_root",
            ),
            id="20_items",
        ),
        pytest.param(header_with(*POST_MERGE_FIELDS), id="21_items"),
        pytest.param(
            header_with("blob_gas_used", "excess_blob_gas"),
            id="18_items_blob_gas_without_withdrawals_root",
        ),
    ],
)
def test_post_merge_header_fields(
    blockchain_test: BlockchainTestFiller, pre: Alloc, header: Header
) -> None:
    """
    ECIP-1131 test case 12: a header of 17 items (with the withdrawals root
    of EIP-4895), 20 items (with the blob gas fields of EIP-4844 and the
    beacon block root of EIP-4788) or 21 items (with the requests hash of
    EIP-7685) is invalid, and so is a header with the blob gas fields
    alone after the base fee.
    """
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                rlp_modifier=header,
                exception=BlockException.INCORRECT_BLOCK_FORMAT,
            )
        ],
        post={},
    )


@pytest.mark.exception_test
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "root",
    [
        pytest.param(Hash(1), id="root_1"),
        pytest.param(Hash(0), id="root_0"),
    ],
)
def test_withdrawals_root_in_place_of_base_fee(
    blockchain_test: BlockchainTestFiller, pre: Alloc, root: Hash
) -> None:
    """
    A header of 16 items whose last item is a withdrawals root in place of
    the base fee is invalid: read as the base fee, it is not 0, or, for a
    root of 32 zero bytes, it is not the canonical encoding of 0, the empty
    string.
    """
    blockchain_test(
        pre=pre,
        blocks=[
            Block(
                rlp_modifier=Header(
                    base_fee_per_gas=Header.REMOVE_FIELD,
                    withdrawals_root=root,
                ),
                exception=[
                    BlockException.INVALID_BASEFEE_PER_GAS,
                    BlockException.INCORRECT_BLOCK_FORMAT,
                ],
            )
        ],
        post={},
    )


@pytest.mark.valid_from("Wasp")
def test_genesis_base_fee_zero(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    ECIP-1131 test case 14, valid genesis: with Wasp active at the genesis
    block, the genesis header has 16 items, the last of them a base fee of
    0, and the blocks on it are valid.

    That a genesis block with another base fee is refused cannot be a
    fixture: a client takes the genesis block of a fixture from its fields,
    and no rule of the specification validates the genesis block.
    """
    recipient = pre.fund_eoa(amount=0)
    tx = Transaction(sender=pre.fund_eoa(), to=recipient, value=1)
    blockchain_test(
        genesis_environment=Environment(base_fee_per_gas=0),
        pre=pre,
        blocks=[Block(txs=[tx], header_verify=Header(base_fee_per_gas=0))],
        post={recipient: Account(balance=1)},
    )
