"""
No system contracts in Wasp.

ECIP-1132 omits or defers the EIPs whose contracts the client calls at the
start or the end of a block: the history of block hashes of EIP-2935, the
beacon block root of EIP-4788, and the withdrawal and consolidation
requests of EIP-7002 and EIP-7251. A block of Wasp calls none of them, so
code at their addresses runs only when a transaction calls it.
"""

import pytest
from execution_testing import (
    Account,
    Address,
    Alloc,
    Block,
    BlockchainTestFiller,
    Op,
    Transaction,
)

SYSTEM_CONTRACTS = [
    pytest.param(
        Address(0x0000F90827F1C53A10CB7A02335B175320002935),
        id="history_storage_eip2935",
    ),
    pytest.param(
        Address(0x000F3DF6D732807EF1319FB7B8BB8522D0BEAC02),
        id="beacon_roots_eip4788",
    ),
    pytest.param(
        Address(0x00000961EF480EB55E80D19AD83579A64C007002),
        id="withdrawal_requests_eip7002",
    ),
    pytest.param(
        Address(0x0000BBDDC7CE488642FB579F8B00F3A590007251),
        id="consolidation_requests_eip7251",
    ),
]


@pytest.mark.pre_alloc_mutable
@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize("address", SYSTEM_CONTRACTS)
def test_no_system_call(
    blockchain_test: BlockchainTestFiller, pre: Alloc, address: Address
) -> None:
    """
    The test places code that stores 1 under the block number at the
    address of the system contract (`pre_alloc_mutable`). Two blocks with
    a transaction each, to another account, leave its storage empty: no
    block calls it.
    """
    code = Op.SSTORE(Op.NUMBER, 1)
    pre.deploy_contract(code, address=address)
    sender = pre.fund_eoa()
    recipient = pre.fund_eoa(amount=0)
    blocks = [
        Block(txs=[Transaction(sender=sender, to=recipient, value=1)])
        for _ in range(2)
    ]
    blockchain_test(
        pre=pre,
        blocks=blocks,
        post={
            address: Account(code=code, nonce=1, balance=0, storage={}),
            recipient: Account(balance=2),
        },
    )
