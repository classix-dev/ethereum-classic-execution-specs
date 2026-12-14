"""
Instructions of Wasp that differ from Ethereum's.

Wasp adopts EIP-1559 without EIP-3198, so `BASEFEE` (0x48) stays an
invalid instruction, and has none of the instructions of the EIPs that
ECIP-1132 omits or defers: `BLOBHASH` (0x49, EIP-4844), `BLOBBASEFEE` (0x4A,
EIP-7516) and `CLZ` (0x1E, EIP-7939). It keeps proof of work, so
`DIFFICULTY` (0x44) returns the block's difficulty and not `PREVRANDAO`
(EIP-4399).
"""

import pytest
from execution_testing import (
    Account,
    Alloc,
    Block,
    BlockchainTestFiller,
    Bytes,
    Environment,
    Header,
    Op,
    Transaction,
)

MINIMUM_DIFFICULTY = 0x20000
"""The minimum difficulty of a block."""


@pytest.mark.valid_from("Wasp")
@pytest.mark.parametrize(
    "opcode",
    [
        pytest.param(0x48, id="basefee_eip3198"),
        pytest.param(0x49, id="blobhash_eip4844"),
        pytest.param(0x4A, id="blobbasefee_eip7516"),
        pytest.param(0x1E, id="clz_eip7939"),
    ],
)
def test_instruction_invalid(
    blockchain_test: BlockchainTestFiller, pre: Alloc, opcode: int
) -> None:
    """
    A call to code that pushes 0, runs the instruction and stops fails;
    with the instruction, which takes at most one argument, it would
    succeed. The caller stores the result of the call, 0, and then 1 to
    show that it ran on.
    """
    callee = pre.deploy_contract(Bytes(bytes([0x60, 0x00, opcode, 0x00])))
    caller = pre.deploy_contract(
        Op.SSTORE(0, Op.CALL(50_000, callee, 0, 0, 0, 0, 0)) + Op.SSTORE(1, 1)
    )
    tx = Transaction(sender=pre.fund_eoa(), to=caller, gas_limit=200_000)
    blockchain_test(
        pre=pre,
        blocks=[Block(txs=[tx])],
        post={caller: Account(storage={0: 0, 1: 1})},
    )


GENESIS_TIMESTAMP = 1_000_000


def child_difficulty(parent_difficulty: int) -> int:
    """
    Return the difficulty of a block one second after a parent without
    ommers whose difficulty is `parent_difficulty`: one 2048th more
    (EIP-100, with no difficulty bomb).
    """
    return parent_difficulty + parent_difficulty // 2048


@pytest.mark.valid_from("Wasp")
def test_difficulty_is_block_difficulty(
    blockchain_test: BlockchainTestFiller, pre: Alloc
) -> None:
    """
    `DIFFICULTY` returns the difficulty of the block. The genesis block has
    the minimum difficulty, and each of the two blocks after it comes one
    second after its parent, so its difficulty is one 2048th above that of
    its parent: 131,136 and 131,200. The contract stores the result under
    the block number, and the header of each block has that difficulty.
    """
    # The framework names the instruction 0x44 after EIP-4399.
    contract = pre.deploy_contract(Op.SSTORE(Op.NUMBER, Op.PREVRANDAO))
    sender = pre.fund_eoa()
    difficulties = [child_difficulty(MINIMUM_DIFFICULTY)]
    difficulties.append(child_difficulty(difficulties[0]))
    blocks = [
        Block(
            timestamp=GENESIS_TIMESTAMP + number,
            txs=[Transaction(sender=sender, to=contract, gas_limit=100_000)],
            header_verify=Header(difficulty=difficulty),
        )
        for number, difficulty in enumerate(difficulties, start=1)
    ]
    blockchain_test(
        genesis_environment=Environment(
            timestamp=GENESIS_TIMESTAMP, difficulty=MINIMUM_DIFFICULTY
        ),
        pre=pre,
        blocks=blocks,
        post={
            contract: Account(storage={1: difficulties[0], 2: difficulties[1]})
        },
    )
