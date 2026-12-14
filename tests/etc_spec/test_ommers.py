"""
Ommer (uncle) validation of the Ethereum Classic forks.

The ommer fixtures (`tests/eth_frontier/ommers/`) check these rules through
whole blocks. The tests here build a short chain of headers and call
`validate_ommers` directly, for every fork. Proof of work is not checked
here (see `test_proof_of_work.py`): every header passes it.
"""

from dataclasses import fields, replace
from importlib import import_module
from types import ModuleType
from typing import Any, Dict, List, Tuple

import pytest
from ethereum_rlp import rlp
from ethereum_types.bytes import Bytes, Bytes8, Bytes32, Bytes256
from ethereum_types.numeric import U64, U256, Uint

from ethereum.crypto.hash import keccak256
from ethereum.exceptions import InvalidBlock
from ethereum.state import Address
from ethereum.state_mpt import State

ALL_FORKS = [
    "gas_reprice",
    "die_hard",
    "gotham",
    "defuse_difficulty_bomb",
    "atlantis",
    "agharta",
    "phoenix",
    "thanos",
    "magneto",
    "mystique",
    "spiral",
    "wasp",
]
ATLANTIS_AND_LATER = ALL_FORKS[4:]

EMPTY_TRIE = Bytes32(
    bytes.fromhex(
        "56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421"
    )
)
CHAIN_LENGTH = 10
"""Number of canonical blocks after the genesis block."""


class Chain:
    """A chain of headers of one fork, without transactions."""

    def __init__(self, package: str, monkeypatch: pytest.MonkeyPatch):
        self.fork: ModuleType = import_module(f"ethereum.forks.{package}.fork")
        self.blocks_module = import_module(f"ethereum.forks.{package}.blocks")
        self.has_ommer_difficulty = package in ATLANTIS_AND_LATER
        monkeypatch.setattr(
            self.fork, "validate_proof_of_work", lambda _header: None
        )
        genesis = self.blocks_module.Header(
            parent_hash=Bytes32(b"\x00" * 32),
            ommers_hash=self.ommers_hash(()),
            coinbase=Address(b"\x00" * 20),
            state_root=EMPTY_TRIE,
            transactions_root=EMPTY_TRIE,
            receipt_root=EMPTY_TRIE,
            bloom=Bytes256(b"\x00" * 256),
            difficulty=Uint(0x20000),
            number=Uint(0),
            gas_limit=Uint(8_000_000),
            gas_used=Uint(0),
            timestamp=U256(1_000_000),
            extra_data=Bytes(b""),
            mix_digest=Bytes32(b"\x00" * 32),
            nonce=Bytes8(b"\x00" * 8),
            **self.base_fee(),
        )
        self.blocks: List[Any] = [self.block(genesis)]
        for _ in range(CHAIN_LENGTH):
            self.blocks.append(self.block(self.child(self.blocks[-1].header)))

    def base_fee(self) -> Dict[str, Uint]:
        """
        Return the base fee field of a header, zero, for the forks whose
        headers have one (EIP-1559).
        """
        names = {field.name for field in fields(self.blocks_module.Header)}
        if "base_fee_per_gas" in names:
            return {"base_fee_per_gas": Uint(0)}
        return {}

    @staticmethod
    def ommers_hash(ommers: Tuple[Any, ...]) -> Bytes32:
        """Return the hash of a list of ommer headers."""
        return keccak256(rlp.encode(ommers))

    def block(self, header: Any, ommers: Tuple[Any, ...] = ()) -> Any:
        """Return a block without transactions."""
        return self.blocks_module.Block(
            header=replace(header, ommers_hash=self.ommers_hash(ommers)),
            transactions=(),
            ommers=ommers,
        )

    def child(self, parent: Any, seconds: int = 13, extra: bytes = b"") -> Any:
        """Return a valid child header of `parent`."""
        number = parent.number + Uint(1)
        timestamp = parent.timestamp + U256(seconds)
        arguments = [number, timestamp, parent.timestamp, parent.difficulty]
        if self.has_ommer_difficulty:
            arguments.append(parent.ommers_hash != self.ommers_hash(()))
        return replace(
            parent,
            parent_hash=keccak256(rlp.encode(parent)),
            ommers_hash=self.ommers_hash(()),
            number=number,
            timestamp=timestamp,
            difficulty=self.fork.calculate_block_difficulty(*arguments),
            extra_data=Bytes(extra),
        )

    def ommer(self, age: int, extra: bytes = b"ommer") -> Any:
        """
        Return a valid ommer for the next block: a header `age` blocks older
        than the next block, on the canonical block before it, and not
        canonical itself.
        """
        parent = self.blocks[len(self.blocks) - age - 1].header
        return self.child(parent, seconds=14, extra=extra)

    def validate(self, ommers: Tuple[Any, ...], **changes: Any) -> None:
        """Validate `ommers` as the ommers of the next block."""
        changes.setdefault("ommers_hash", self.ommers_hash(ommers))
        header = replace(self.child(self.blocks[-1].header), **changes)
        chain = self.fork.BlockChain(
            blocks=self.blocks, state=State(), chain_id=U64(61)
        )
        self.fork.validate_ommers(ommers, header, chain)


@pytest.fixture(params=ALL_FORKS)
def chain(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> Chain:
    """A chain of `CHAIN_LENGTH` blocks of each fork."""
    return Chain(request.param, monkeypatch)


@pytest.mark.parametrize("age", [1, 2, 3, 6])
def test_valid_ommer(chain: Chain, age: int) -> None:
    """
    An ommer one to six blocks older than the block is valid. An ommer one
    block older is a sibling of the block's parent.
    """
    chain.validate((chain.ommer(age),))


def test_two_ommers(chain: Chain) -> None:
    """A block can include two ommers."""
    chain.validate((chain.ommer(2), chain.ommer(3)))


def test_no_ommers(chain: Chain) -> None:
    """A block without ommers is valid."""
    chain.validate(())


def test_wrong_ommers_hash(chain: Chain) -> None:
    """The ommers hash of the header must be the hash of the ommers."""
    with pytest.raises(InvalidBlock):
        chain.validate((chain.ommer(2),), ommers_hash=chain.ommers_hash(()))


def test_three_ommers(chain: Chain) -> None:
    """A block can include at most two ommers."""
    ommers = (chain.ommer(2), chain.ommer(3), chain.ommer(4))
    with pytest.raises(InvalidBlock):
        chain.validate(ommers)


def test_duplicate_ommer(chain: Chain) -> None:
    """A block cannot include the same ommer twice."""
    ommer = chain.ommer(2)
    with pytest.raises(InvalidBlock):
        chain.validate((ommer, ommer))


def test_ommer_too_old(chain: Chain) -> None:
    """An ommer more than six blocks older than the block is invalid."""
    with pytest.raises(InvalidBlock):
        chain.validate((chain.ommer(7),))


def test_ommer_not_older_than_block(chain: Chain) -> None:
    """An ommer with the block's number or a later one is invalid."""
    ommer = replace(chain.ommer(2), number=Uint(CHAIN_LENGTH + 1))
    with pytest.raises(InvalidBlock):
        chain.validate((ommer,))


def test_invalid_ommer_header(chain: Chain) -> None:
    """An ommer must be a valid header: here its difficulty is wrong."""
    ommer = chain.ommer(2)
    ommer = replace(ommer, difficulty=ommer.difficulty + Uint(1))
    with pytest.raises(InvalidBlock):
        chain.validate((ommer,))


def test_canonical_block_as_ommer(chain: Chain) -> None:
    """A canonical block cannot be an ommer."""
    with pytest.raises(InvalidBlock):
        chain.validate((chain.blocks[-2].header,))


def test_ommer_included_twice(chain: Chain) -> None:
    """An ommer already included by a recent block cannot be included."""
    ommer = chain.ommer(2)
    last = chain.blocks.pop()
    other = chain.ommer(1, extra=b"other ommer")
    chain.blocks.append(chain.block(last.header, ommers=(other,)))
    chain.validate((ommer,))
    chain.blocks[-1] = chain.block(last.header, ommers=(ommer,))
    with pytest.raises(InvalidBlock):
        chain.validate((ommer,))
