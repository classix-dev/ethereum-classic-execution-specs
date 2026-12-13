"""Activation of Mystique (ECIP-1104) at a block number."""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)

ACTIVATION_BLOCK = 5

# Init code that returns the one-byte code 0xEF.
INITCODE = bytes.fromhex("60ef60005360016000f3")


@pytest.mark.valid_at_transition_to("Mystique")
def test_code_starting_with_ef_rejected_at_activation(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `CREATE` of code that starts with the byte 0xEF succeeds before the fork
    and fails from the activation block on (EIP-3541).

    Each block calls a contract that runs such a `CREATE` and stores 1 under
    the block number if it returned an address.
    """
    sender = pre.fund_eoa()
    code = Op.MSTORE(
        0, int.from_bytes(INITCODE.ljust(32, b"\0"), "big")
    ) + Op.SSTORE(
        Op.NUMBER,
        Op.ISZERO(Op.ISZERO(Op.CREATE(0, 0, len(INITCODE)))),
    )
    contract = pre.deploy_contract(code)
    blocks = [
        Block(txs=[Transaction(sender=sender, to=contract, gas_limit=200_000)])
        for _ in range(ACTIVATION_BLOCK + 1)
    ]
    storage = {
        number: 1 if number < ACTIVATION_BLOCK else 0
        for number in range(1, ACTIVATION_BLOCK + 2)
    }
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={contract: Account(storage=storage)},
    )
