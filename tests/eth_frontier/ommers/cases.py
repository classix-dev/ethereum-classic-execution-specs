"""
Ommer tests: the rules of `validate_ommers` and of the ommer rewards.

They are those of the `ethereum/tests` suites `bcUncleTest`,
`bcUncleHeaderValidity` and `bcUncleSpecialTests`, for the forks of Ethereum
Classic. Each test is a function called with a `Chain` of one fork, whose
docstring says the rule it checks. Block 0 is the genesis block, and
`chain.ommer(n)` is a header built on the canonical block `n`, so its number
is `n + 1`; an ommer is valid when its parent is one of the six blocks before
the parent of the block that includes it.

The rewards are those of the first era of ECIP-1017, which ends at block
5,000,000, far above the blocks of a fixture: the ommer miner receives
`(8 - depth) / 8` of the block reward and the block miner 1/32 of it for
each ommer. The rewards of the later eras, and of the ommers in them
(ECIP-1039), are checked by `tests/etc_spec/test_rewards.py`.

Proof of work is not checked: the fixtures use the `NoProof` seal engine,
so the tests of the `ethereum/tests` suites about the nonce and the mix
hash of an ommer are not ported. The rules that ETC shares with Ethereum
only until the Merge are kept, and the post-Merge expectations are dropped.
"""

from typing import Any, Dict

from execution_testing.base_types import Address, Bytes, Hash
from execution_testing.exceptions import BlockException
from tools.ommers.chain import (
    OMMER_MINER,
    Chain,
    Registry,
    changed,
    ommers_hash,
)

registry = Registry()
ommer_test = registry.ommer_test

TRANSITIONS = (
    "Homestead",
    "Atlantis",
)
"""
Forks whose activation changes a rule that ommer headers follow: the
difficulty formula, changed by Homestead (EIP-2) and by Atlantis, whose
EIP-100 makes it depend on whether the parent includes ommers.
"""

BLOCK_REWARD = 5 * 10**18
"""Block reward of the first era of ECIP-1017."""

INCLUSION_REWARD = BLOCK_REWARD // 32
"""Reward of the block miner for each ommer it includes."""

INCLUDER = Address(0x3000)
"""Miner of the block that includes the ommers."""

SECOND_OMMER_MINER = Address(0x4000)
THIRD_OMMER_MINER = Address(0x5000)


def ommer_reward(depth: int) -> int:
    """Reward of the miner of an ommer `depth` blocks older than the block."""
    return (8 - depth) * BLOCK_REWARD // 8


# Valid blocks


@ommer_test(depth=range(1, 7))
def ommer_depth(chain: Chain, depth: int) -> None:
    """
    A block can include an ommer one to six blocks older than itself. Its
    miner receives 1/32 of the block reward for it, and the ommer miner
    `(8 - depth) / 8` of the block reward.
    """
    chain.mine(depth + 1)
    chain.block(chain.ommer(1), coinbase=INCLUDER)
    chain.mine()
    chain.expect(INCLUDER, BLOCK_REWARD + INCLUSION_REWARD)
    chain.expect(OMMER_MINER, ommer_reward(depth))


@ommer_test()
def ommer_on_genesis(chain: Chain) -> None:
    """
    An ommer can be a child of the genesis block: block 2 includes a sibling
    of block 1.
    """
    chain.mine()
    chain.block(chain.ommer(0), coinbase=INCLUDER)
    chain.expect(INCLUDER, BLOCK_REWARD + INCLUSION_REWARD)
    chain.expect(OMMER_MINER, ommer_reward(1))


@ommer_test()
def two_ommers_same_parent(chain: Chain) -> None:
    """
    A block can include two ommers, here two siblings of its parent. Each
    ommer miner is paid, and the block miner receives 1/32 of the block
    reward for each ommer.
    """
    chain.mine(2)
    chain.block(
        chain.ommer(1),
        chain.ommer(1, coinbase=SECOND_OMMER_MINER),
        coinbase=INCLUDER,
    )
    chain.expect(INCLUDER, BLOCK_REWARD + 2 * INCLUSION_REWARD)
    chain.expect(OMMER_MINER, ommer_reward(1))
    chain.expect(SECOND_OMMER_MINER, ommer_reward(1))


@ommer_test()
def two_ommers_different_depths(chain: Chain) -> None:
    """
    A block can include two ommers of different depths, here six and one.
    Each ommer miner is paid for the depth of its ommer.
    """
    chain.mine(7)
    chain.block(
        chain.ommer(1),
        chain.ommer(6, coinbase=SECOND_OMMER_MINER),
        coinbase=INCLUDER,
    )
    chain.expect(INCLUDER, BLOCK_REWARD + 2 * INCLUSION_REWARD)
    chain.expect(OMMER_MINER, ommer_reward(6))
    chain.expect(SECOND_OMMER_MINER, ommer_reward(1))


@ommer_test()
def ommer_miner_is_block_miner(chain: Chain) -> None:
    """
    The miner of a block can be the miner of its ommer: it receives both
    rewards.
    """
    chain.mine(2)
    chain.block(chain.ommer(1, coinbase=INCLUDER), coinbase=INCLUDER)
    chain.expect(INCLUDER, BLOCK_REWARD + INCLUSION_REWARD + ommer_reward(1))


@ommer_test()
def ommers_in_consecutive_blocks(chain: Chain) -> None:
    """
    Consecutive blocks can each include a different sibling of the same
    block: an ommer included by an ancestor excludes only itself.
    """
    chain.mine(2)
    chain.block(chain.ommer(1))
    chain.block(chain.ommer(1, coinbase=SECOND_OMMER_MINER))
    chain.expect(OMMER_MINER, ommer_reward(1))
    chain.expect(SECOND_OMMER_MINER, ommer_reward(2))


@ommer_test()
def ommer_on_block_with_ommers(chain: Chain) -> None:
    """
    The difficulty of an ommer follows the rule of any block. From Atlantis
    on (EIP-100) it depends on whether its parent includes ommers: here the
    parent of the ommer and the parent of the next block include one.
    """
    chain.mine(2)
    chain.block(chain.ommer(1))
    chain.mine()
    chain.block(chain.ommer(3, coinbase=SECOND_OMMER_MINER))
    chain.mine()
    chain.expect(OMMER_MINER, ommer_reward(1))
    chain.expect(SECOND_OMMER_MINER, ommer_reward(1))


UNCHECKED_FIELDS: Dict[str, Any] = {
    "state_root": Hash(0xBAD),
    "transactions_trie": Hash(0xBAD),
    "receipts_root": Hash(0xBAD),
    "logs_bloom": Bytes(b"\x01" * 256),
    "gas_used": None,
}
"""Header fields that depend on the body of a block, which an ommer lacks."""


@ommer_test(field=list(UNCHECKED_FIELDS))
def ommer_body_fields_not_checked(chain: Chain, field: str) -> None:
    """
    The fields of an ommer header that depend on its body, which the block
    does not carry, are not checked: the state root, the transactions and
    receipts roots, the bloom filter, and the gas used up to the gas limit.
    """
    chain.mine(2)
    ommer = chain.ommer(1)
    value = UNCHECKED_FIELDS[field]
    if value is None:
        value = ommer.gas_limit
    chain.block(chain.ommer(1, **{field: value}))
    chain.expect(OMMER_MINER, ommer_reward(1))


@ommer_test()
def ommer_later_than_block(chain: Chain) -> None:
    """
    The timestamp of an ommer is checked against its parent only: it can be
    later than the block that includes it. Its difficulty is that of its
    timestamp, here far enough after its parent to be the lowest possible.
    """
    chain.mine(2)
    chain.block(chain.ommer(1, seconds=50000))
    chain.expect(OMMER_MINER, ommer_reward(1))


@ommer_test(direction=["up", "down"])
def ommer_gas_limit_at_bound(chain: Chain, direction: str) -> None:
    """
    The gas limit of an ommer can differ from that of its parent by less
    than 1/1024 of it, like that of any block.
    """
    chain.mine(2)
    parent = int(chain.header(1).gas_limit)
    step = parent // 1024 - 1
    gas_limit = parent + step if direction == "up" else parent - step
    chain.block(chain.ommer(1, gas_limit=gas_limit))
    chain.expect(OMMER_MINER, ommer_reward(1))


@ommer_test()
def ommer_extra_data_32_bytes(chain: Chain) -> None:
    """The extra data of an ommer can be 32 bytes long."""
    chain.mine(2)
    chain.block(chain.ommer(1, extra_data=b"\x01" * 32))
    chain.expect(OMMER_MINER, ommer_reward(1))


# Invalid blocks: the ommers of the block


@ommer_test()
def three_ommers(chain: Chain) -> None:
    """A block can include at most two ommers, here three valid ones."""
    chain.mine(3)
    chain.block(
        chain.ommer(1),
        chain.ommer(1, coinbase=SECOND_OMMER_MINER),
        chain.ommer(2, coinbase=THIRD_OMMER_MINER),
        exception=BlockException.TOO_MANY_UNCLES,
    )


@ommer_test()
def duplicate_ommer(chain: Chain) -> None:
    """A block cannot include the same ommer twice."""
    chain.mine(2)
    ommer = chain.ommer(1)
    chain.block(ommer, ommer, exception=BlockException.UNCLE_IS_BROTHER)


@ommer_test(distance=[1, 2, 5])
def ommer_included_by_ancestor(chain: Chain, distance: int) -> None:
    """
    A block cannot include an ommer that one of the seven blocks before it
    already included, here the block `distance` blocks before it.
    """
    chain.mine(2)
    ommer = chain.ommer(1)
    chain.block(ommer)
    chain.mine(distance - 1)
    chain.block(ommer, exception=BlockException.UNCLE_IN_CHAIN)


@ommer_test(depth=range(1, 7))
def ommer_is_ancestor(chain: Chain, depth: int) -> None:
    """
    An ommer cannot be a canonical block: here it is the ancestor `depth`
    blocks before the block, a valid header with a canonical parent.
    """
    chain.mine(6)
    ancestor = chain.header(chain.head + 1 - depth)
    chain.block(ancestor, exception=BlockException.UNCLE_IS_ANCESTOR)


@ommer_test()
def ommer_is_genesis(chain: Chain) -> None:
    """
    An ommer cannot be the genesis block: it is an ancestor, and the number
    of an ommer is at least 1.
    """
    chain.mine()
    chain.block(chain.header(0), exception=BlockException.UNCLE_IS_ANCESTOR)


@ommer_test()
def valid_ommer_and_ancestor(chain: Chain) -> None:
    """
    Every ommer of a block must be valid: here the first one is, and the
    second is the grandparent of the block.
    """
    chain.mine(2)
    chain.block(
        chain.ommer(1),
        chain.header(1),
        exception=BlockException.UNCLE_IS_ANCESTOR,
    )


@ommer_test()
def ommer_is_sibling(chain: Chain) -> None:
    """
    An ommer cannot be a sibling of the block: it must be older than the
    block, and its parent must not be that of the block.
    """
    chain.mine(2)
    chain.block(
        chain.ommer(2), exception=BlockException.UNCLE_PARENT_INCORRECT
    )


@ommer_test()
def ommer_too_old(chain: Chain) -> None:
    """
    An ommer can be at most six blocks older than the block: its parent
    must be one of the seven blocks before the block. Here it is seven
    blocks older.
    """
    chain.mine(8)
    chain.block(
        chain.ommer(1), exception=BlockException.UNCLE_PARENT_INCORRECT
    )


@ommer_test(parent=["unknown", "ommer"])
def ommer_parent_not_canonical(chain: Chain, parent: str) -> None:
    """
    The parent of an ommer must be a canonical block: here it is a hash no
    block has, or a valid ommer of the chain, of which the ommer is a valid
    child.
    """
    chain.mine(3)
    if parent == "unknown":
        parent_hash = Hash(1)
        exception = BlockException.UNCLE_UNKNOWN_PARENT
    else:
        parent_hash = chain.ommer(1).block_hash
        exception = BlockException.UNCLE_PARENT_INCORRECT
    chain.block(chain.ommer(2, parent_hash=parent_hash), exception=exception)


# Invalid blocks: the header of an ommer


@ommer_test(number=["zero", "one", "of_block", "above_block"])
def ommer_number(chain: Chain, number: str) -> None:
    """
    The number of an ommer must follow that of its parent. Here the ommer,
    a child of block 1 included by block 3, has number 0, 1, 3 (that of the
    block) or 500.
    """
    values = {"zero": 0, "one": 1, "of_block": 3, "above_block": 500}
    chain.mine(2)
    chain.block(
        chain.ommer(1, number=values[number]),
        exception=BlockException.INVALID_BLOCK_NUMBER,
    )


@ommer_test(direction=["higher", "lower"])
def ommer_difficulty(chain: Chain, direction: str) -> None:
    """The difficulty of an ommer must follow from its parent and timestamp."""
    chain.mine(2)
    ommer = chain.ommer(1)
    step = 1 if direction == "higher" else -1
    chain.block(
        chain.ommer(1, difficulty=int(ommer.difficulty) + step),
        exception=BlockException.INVALID_DIFFICULTY,
    )


@ommer_test(timestamp=["equal", "earlier"])
def ommer_timestamp_not_after_parent(chain: Chain, timestamp: str) -> None:
    """
    The timestamp of an ommer must be later than that of its parent. Here
    it is equal, or one second earlier; its difficulty is that of a block
    with the timestamp of its parent.
    """
    chain.mine(2)
    ommer = chain.ommer(1, seconds=0)
    if timestamp == "earlier":
        ommer = changed(ommer, timestamp=int(ommer.timestamp) - 1)
    chain.block(
        ommer,
        exception=BlockException.INVALID_BLOCK_TIMESTAMP_OLDER_THAN_PARENT,
    )


@ommer_test(direction=["up", "down"])
def ommer_gas_limit_out_of_bound(chain: Chain, direction: str) -> None:
    """
    The gas limit of an ommer must differ from that of its parent by less
    than 1/1024 of it. Here it differs by exactly 1/1024.
    """
    chain.mine(2)
    parent = int(chain.header(1).gas_limit)
    step = parent // 1024
    gas_limit = parent + step if direction == "up" else parent - step
    chain.block(
        chain.ommer(1, gas_limit=gas_limit),
        exception=BlockException.INVALID_GASLIMIT,
    )


@ommer_test()
def ommer_gas_used_above_gas_limit(chain: Chain) -> None:
    """The gas used of an ommer cannot exceed its gas limit."""
    chain.mine(2)
    ommer = chain.ommer(1)
    chain.block(
        chain.ommer(1, gas_used=int(ommer.gas_limit) + 1),
        exception=BlockException.INVALID_GAS_USED_ABOVE_LIMIT,
    )


@ommer_test()
def ommer_extra_data_too_long(chain: Chain) -> None:
    """The extra data of an ommer can be at most 32 bytes long."""
    chain.mine(2)
    chain.block(
        chain.ommer(1, extra_data=b"\x01" * 33),
        exception=BlockException.EXTRA_DATA_TOO_BIG,
    )


# Invalid blocks: the ommers hash


@ommer_test(body=["with_ommer", "without_ommer"])
def ommers_hash_mismatch(chain: Chain, body: str) -> None:
    """
    The ommers hash of a header must be the hash of the ommers of the
    block. Here the body has an ommer and the hash is that of no ommers, or
    the body has none and the hash is that of an ommer.
    """
    chain.mine(2)
    ommer = chain.ommer(1)
    if body == "with_ommer":
        chain.block(
            ommer,
            ommers_hash=ommers_hash([]),
            exception=BlockException.INVALID_UNCLES_HASH,
        )
    else:
        chain.block(
            ommers_hash=ommers_hash([ommer]),
            exception=BlockException.INVALID_UNCLES_HASH,
        )


# Transitions


@ommer_test(at_transition_to=TRANSITIONS)
def ommers_across_activation(chain: Chain) -> None:
    """
    The ommer rules hold on both sides of the activation of a fork at block
    5: block 4 includes an ommer of the first fork, and block 6 an ommer of
    the second fork, whose parent (block 4) includes an ommer. Each ommer
    and the block after each of them follow the difficulty rule of their
    own fork.
    """
    chain.mine(3)
    chain.block(chain.ommer(2))
    chain.mine()
    chain.block(chain.ommer(4, coinbase=SECOND_OMMER_MINER))
    chain.mine()
    chain.expect(OMMER_MINER, ommer_reward(1))
    chain.expect(SECOND_OMMER_MINER, ommer_reward(1))
