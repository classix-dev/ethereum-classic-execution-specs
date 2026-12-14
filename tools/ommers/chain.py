"""
A chain of blocks with ommers, built and written with EELS pieces.

Every block and every ommer header is built by the EELS transition tool
(`T8N`) from the parent it names, so its difficulty, state root and other
computed fields are those of the specification of the fork active at its
number. The transition tool pays the block reward and the ommer rewards. The
chain is written with the EELS fixture models as a `blockchain_test`
fixture, the format `fill` writes.

Nothing of EELS is changed. Three steps that EELS does differently, or
leaves to the test, are done here:

- the ommers of a block are passed to the transition tool, which the
  `BlockchainTest` of EELS does not do;
- the RLP of a block is encoded from the encoded lists of its header and
  ommers, as `FixtureBlockBase.with_rlp` cannot encode ommer headers;
- the genesis block, a block or an ommer of a fork that pins the base fee
  of EIP-1559 gets the pinned base fee of its fork (ECIP-1131), which a
  test of `fill` sets itself, where the framework would give a genesis
  block, or a block that activates the fee market, its default base fee.
"""

from __future__ import annotations

import importlib
import inspect
import itertools
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from typing import Any, cast

import ethereum_rlp as eth_rlp
from ethereum_types.bytes import Bytes20
from execution_testing.base_types import Address, Bytes, Hash
from execution_testing.client_clis import (
    ExecutionSpecsTransitionTool,
    TransitionTool,
)
from execution_testing.evm_tools.t8n import T8N
from execution_testing.evm_tools.t8n.block_environment import Ommer
from execution_testing.exceptions import BlockException
from execution_testing.fixtures import BlockchainFixture
from execution_testing.fixtures.blockchain import (
    FixtureBlock,
    FixtureBlockBase,
    FixtureConfig,
    FixtureHeader,
    InvalidFixtureBlock,
)
from execution_testing.forks import Fork, TransitionFork
from execution_testing.specs.blockchain import (
    Block,
    BlockchainTest,
    Header,
    apply_new_parent,
    environment_from_parent_header,
)
from execution_testing.test_types import Alloc, Environment, Transaction

from ethereum.crypto.hash import keccak256
from ethereum_spec_tools.forks import Hardfork

MINER = Address(0x1000)
"""Default beneficiary of the canonical blocks."""

OMMER_MINER = Address(0x2000)
"""Default beneficiary of the ommers."""

DEFAULT_SECONDS = 12
"""Seconds between a block and its parent, as in `fill`."""

REWARDED_DEPTHS = range(0, 9)
"""
Depths of the ommers the transition tool pays. The reward of an ommer `d`
blocks older than the block is `(8 - d) / 8` of the block reward, which it
can compute for these depths. An ommer of another depth makes the block
invalid and is not paid.
"""


def ommers_hash(ommers: Sequence[FixtureHeader]) -> Hash:
    """Return the hash of a list of ommer headers."""
    return Hash(keccak256(eth_rlp.encode([o.rlp_encode_list for o in ommers])))


def pinned_base_fee(fork: Fork | TransitionFork) -> int:
    """
    Return the base fee of every block of `fork`: `PINNED_BASE_FEE` of the
    `ecip1131.py` of its specification package, which the framework does
    not give.
    """
    for spec in Hardfork.discover():
        if spec.short_name.title().replace("_", "") == fork.name():
            module = importlib.import_module(f"{spec.mod.__name__}.ecip1131")
            return int(module.PINNED_BASE_FEE)
    raise ValueError(f"no specification package for the fork {fork.name()}")


def changed(header: FixtureHeader, **fields: Any) -> FixtureHeader:
    """Return a copy of a header with some fields replaced."""
    return Header(**fields).apply(header)


@dataclass
class _Canonical:
    """A canonical block: its header, the environment and the post-state."""

    header: FixtureHeader
    env: Environment | None
    alloc: Alloc


class Chain:
    """
    A chain of empty blocks of one fork or transition, which a test extends
    block by block and gives ommers to.

    Block 0 is the genesis block of `fill`. The canonical blocks are those
    added by `mine` and `block`. A test ends with a valid block, or with one
    invalid block, which is not added to the chain.
    """

    def __init__(
        self,
        fork: Fork | TransitionFork,
        tool: ExecutionSpecsTransitionTool,
        chain_id: int,
    ):
        self.fork = fork
        self.tool = tool
        self.chain_id = chain_id
        genesis_fork = fork.fork_at(block_number=0, timestamp=0)
        genesis_environment = (
            Environment(base_fee_per_gas=pinned_base_fee(genesis_fork))
            if genesis_fork.header_base_fee_required()
            else Environment()
        )
        test = BlockchainTest(
            pre=Alloc(),
            post={},
            blocks=[],
            fork=fork,
            chain_id=chain_id,
            genesis_environment=genesis_environment,
        )
        self.pre, self.genesis = test.make_genesis(BlockchainFixture)
        self._canonical = [_Canonical(self.genesis.header, None, self.pre)]
        self._blocks: list[FixtureBlock | InvalidFixtureBlock] = []
        self._expected: dict[Address, int] = {}
        self._ended = False

    @property
    def head(self) -> int:
        """Number of the last canonical block."""
        return len(self._canonical) - 1

    def header(self, number: int) -> FixtureHeader:
        """Return the header of the canonical block `number`."""
        return self._canonical[number].header

    def mine(self, count: int = 1) -> None:
        """Add `count` blocks without ommers, mined by `MINER`."""
        for _ in range(count):
            self.block()

    def block(
        self,
        *ommers: FixtureHeader,
        coinbase: Address = MINER,
        ommers_hash: Hash | None = None,
        withdrawals: Sequence[Sequence[Any]] | None = None,
        exception: BlockException | None = None,
    ) -> FixtureHeader:
        """
        Add a block with `ommers` on the last canonical block.

        The rewards are paid as if every ommer were valid, so that the
        block is invalid for its ommers only. `ommers_hash`
        replaces the hash of the ommers in the header. `withdrawals`, a
        list of withdrawals (index, validator index, address and amount),
        is added to the body after the ommers, which `fill` cannot write
        for a fork without withdrawals. A block with an `exception` is the
        last block of the test and is not added to the chain.
        """
        if self._ended:
            raise ValueError("a block follows the invalid block of the test")
        header, env, alloc = self._build(self.head, coinbase, ommers=ommers)
        if ommers_hash is not None:
            header = changed(header, ommers_hash=ommers_hash)
        body = FixtureBlockBase(header=header, ommers=list(ommers))
        encoded_ommers = [o.rlp_encode_list for o in ommers]
        items: list[Any] = [header.rlp_encode_list, [], encoded_ommers]
        if withdrawals is not None:
            items.append([list(w) for w in withdrawals])
        rlp = Bytes(eth_rlp.encode(items))
        if exception is None:
            self._blocks.append(FixtureBlock(**body.model_dump(), rlp=rlp))
            self._canonical.append(_Canonical(header, env, alloc))
        else:
            self._blocks.append(
                InvalidFixtureBlock(
                    rlp=rlp, expect_exception=exception, rlp_decoded=body
                )
            )
            self._ended = True
        return header

    def ommer(
        self,
        parent: int,
        coinbase: Address = OMMER_MINER,
        seconds: int = DEFAULT_SECONDS,
        **fields: Any,
    ) -> FixtureHeader:
        """
        Return a header built on the canonical block `parent`, `seconds`
        after it, and mined by `coinbase`. It is not added to the chain.
        `fields` replace fields of the built header.
        """
        timestamp = int(self.header(parent).timestamp) + seconds
        header, _, _ = self._build(parent, coinbase, timestamp=timestamp)
        return changed(header, **fields) if fields else header

    def expect(self, address: Address, balance: int) -> None:
        """Require `address` to hold `balance` after the last valid block."""
        self._expected[address] = balance

    def fixture(self) -> BlockchainFixture:
        """Return the fixture of the chain, after checking the balances."""
        post = self._canonical[-1].alloc
        for address, balance in self._expected.items():
            account = post.get(address)
            got = 0 if account is None else int(account.balance)
            if got != balance:
                raise AssertionError(
                    f"{address} holds {got}, the test expects {balance}"
                )
        return BlockchainFixture(
            fork=self.fork,
            genesis=self.genesis.header,
            genesis_rlp=self.genesis.rlp,
            blocks=self._blocks,
            last_block_hash=self._canonical[-1].header.block_hash,
            pre=self.pre,
            post_state=post,
            config=FixtureConfig(fork=self.fork, chain_id=self.chain_id),
        )

    def _build(
        self,
        parent: int,
        coinbase: Address,
        ommers: Sequence[FixtureHeader] = (),
        timestamp: int | None = None,
    ) -> tuple[FixtureHeader, Environment, Alloc]:
        """
        Build an empty block on the canonical block `parent` with the
        transition tool, as `BlockchainTest.generate_block_data` does, and
        with `ommers` given to the transition tool.
        """
        before = self._canonical[parent]
        if before.env is None:
            env = environment_from_parent_header(before.header)
        else:
            env = apply_new_parent(before.env, before.header)
        block = Block(fee_recipient=coinbase, timestamp=timestamp)
        block_env = block.set_environment(env)
        fork = self.fork.fork_at(
            block_number=int(block_env.number),
            timestamp=int(block_env.timestamp),
        )
        if (
            fork.header_base_fee_required()
            and before.header.base_fee_per_gas is None
        ):
            # The block activates the fee market: the framework would give
            # it its default base fee, not the pinned one of the fork.
            block = Block(
                fee_recipient=coinbase,
                timestamp=timestamp,
                base_fee_per_gas=pinned_base_fee(fork),
            )
        env = block.set_environment(env).set_fork_requirements(fork)
        rewarded = []
        for ommer in ommers:
            depth = int(env.number) - int(ommer.number)
            if depth in REWARDED_DEPTHS:
                address = Bytes20(ommer.fee_recipient)
                rewarded.append(Ommer(delta=hex(depth), address=address))
        data = TransitionTool.TransitionToolData(
            alloc=before.alloc,
            txs=[],
            env=env,
            fork=fork,
            chain_id=self.chain_id,
            reward=fork.get_reward(),
            blob_schedule=fork.blob_schedule(),
        )
        output = T8N(data, cache=self.tool.fork_cache, ommers=rewarded).run()
        header = FixtureHeader(
            **(
                env.model_dump(
                    exclude_none=True, exclude={"blob_gas_used", "slot_number"}
                )
                | {"extra_data": b""}
                | output.result.model_dump(
                    exclude_none=True,
                    exclude={
                        "blob_gas_used",
                        "transactions_trie",
                        "block_hash",
                    },
                )
            ),
            transactions_trie=Transaction.list_root([]),
            ommers_hash=ommers_hash(ommers),
            fork=fork,
        )
        alloc = output.alloc.materialize()
        return header, env, alloc


@dataclass
class OmmerTest:
    """A test function, the values of its parameters and its forks."""

    function: Callable[..., None]
    parameters: dict[str, Sequence[Any]]
    at_transition_to: tuple[str, ...] | None
    only_if: Callable[[Fork], bool] | None = None

    @property
    def name(self) -> str:
        """Name of the test."""
        return self.function.__name__

    @property
    def description(self) -> str:
        """Docstring of the test."""
        return inspect.getdoc(self.function) or ""

    @property
    def line(self) -> int:
        """Line of the test in its file."""
        return inspect.getsourcelines(self.function)[1]

    def applies_to(self, fork: Fork | TransitionFork) -> bool:
        """Whether the test applies to a fork or transition."""
        if self.at_transition_to is None:
            return not fork.is_transition_fork and (
                self.only_if is None or self.only_if(cast(Fork, fork))
            )
        return (
            fork.is_transition_fork
            and fork.transitions_to().name() in self.at_transition_to
        )

    def cases(self) -> Iterator[tuple[str, dict[str, Any]]]:
        """The identifier suffix and the arguments of each case."""
        names = list(self.parameters)
        for values in itertools.product(*self.parameters.values()):
            arguments = dict(zip(names, values, strict=True))
            suffix = "".join(f"-{n}_{v}" for n, v in arguments.items())
            yield suffix, arguments


@dataclass
class Registry:
    """The tests declared with `ommer_test`."""

    tests: list[OmmerTest] = field(default_factory=list)

    def ommer_test(
        self,
        at_transition_to: tuple[str, ...] | None = None,
        only_if: Callable[[Fork], bool] | None = None,
        **parameters: Sequence[Any],
    ) -> Callable[[Callable[..., None]], Callable[..., None]]:
        """
        Declare a test. It is called with a `Chain` and one value of each
        parameter. It applies to every fork, to the forks for which
        `only_if` is true, or, with `at_transition_to`, to the transitions
        to the named forks.
        """
        if at_transition_to is not None and only_if is not None:
            raise ValueError(
                "at_transition_to and only_if cannot be given together"
            )

        def register(function: Callable[..., None]) -> Callable[..., None]:
            if not inspect.getdoc(function):
                raise ValueError(f"{function.__name__} has no docstring")
            self.tests.append(
                OmmerTest(
                    function, dict(parameters), at_transition_to, only_if
                )
            )
            return function

        return register
