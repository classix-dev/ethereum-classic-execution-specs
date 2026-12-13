"""
Proof of work check of every Ethereum Classic fork.

Fixtures are filled without proof of work, so only these tests run the
check. Headers are built at block 1, in epoch 0, and sealed with the
Ethash implementation of EELS.
"""

from dataclasses import replace
from functools import lru_cache
from importlib import import_module
from typing import Any, Tuple

import pytest
from ethereum_types.bytes import Bytes, Bytes8, Bytes32, Bytes256
from ethereum_types.numeric import U32, U256, Uint

from ethereum import ethash
from ethereum.exceptions import InvalidBlock
from ethereum.state import Address

ETHASH_FORKS = [
    "gas_reprice",
    "die_hard",
    "gotham",
    "defuse_difficulty_bomb",
    "atlantis",
    "agharta",
    "phoenix",
]

EMPTY_TRIE = Bytes32(
    bytes.fromhex(
        "56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421"
    )
)
NONCE = Bytes8.fromhex("0102030405060708")


@lru_cache(maxsize=1)
def epoch_zero_cache() -> Tuple[Tuple[U32, ...], ...]:
    """Return the Ethash cache of epoch 0."""
    return ethash.generate_cache(Uint(1))


def sealed_header(package: str, difficulty: int) -> Any:
    """
    Return a header of block 1 of `package` with `difficulty`, whose mix
    digest is the one Ethash computes for its nonce.
    """
    fork = import_module(f"ethereum.forks.{package}.fork")
    blocks = import_module(f"ethereum.forks.{package}.blocks")
    header = blocks.Header(
        parent_hash=Bytes32(b"\x11" * 32),
        ommers_hash=Bytes32(b"\x22" * 32),
        coinbase=Address(b"\x33" * 20),
        state_root=EMPTY_TRIE,
        transactions_root=EMPTY_TRIE,
        receipt_root=EMPTY_TRIE,
        bloom=Bytes256(b"\x00" * 256),
        difficulty=Uint(difficulty),
        number=Uint(1),
        gas_limit=Uint(8_000_000),
        gas_used=Uint(0),
        timestamp=U256(1_000_000),
        extra_data=Bytes(b"etc"),
        mix_digest=Bytes32(b"\x00" * 32),
        nonce=NONCE,
    )
    mix_digest, _ = ethash.hashimoto_light(
        fork.generate_header_hash_for_pow(header),
        NONCE,
        epoch_zero_cache(),
        ethash.dataset_size(Uint(1)),
    )
    return replace(header, mix_digest=mix_digest)


def use_epoch_zero_cache(package: str, monkeypatch: pytest.MonkeyPatch) -> Any:
    """Return the fork module of `package`, with the cache precomputed."""
    fork = import_module(f"ethereum.forks.{package}.fork")
    monkeypatch.setattr(
        fork, "generate_cache", lambda _number: epoch_zero_cache()
    )
    return fork


@pytest.mark.slow
@pytest.mark.parametrize("package", ETHASH_FORKS)
def test_sealed_header(package: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """A header with the right mix digest and difficulty 1 is valid."""
    fork = use_epoch_zero_cache(package, monkeypatch)
    fork.validate_proof_of_work(sealed_header(package, 1))


@pytest.mark.slow
@pytest.mark.parametrize("package", ETHASH_FORKS)
def test_wrong_mix_digest(
    package: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A header whose mix digest is not the computed one is invalid."""
    fork = use_epoch_zero_cache(package, monkeypatch)
    header = sealed_header(package, 1)
    with pytest.raises(InvalidBlock):
        fork.validate_proof_of_work(
            replace(header, mix_digest=Bytes32(b"\x00" * 32))
        )


@pytest.mark.slow
@pytest.mark.parametrize("package", ETHASH_FORKS)
def test_result_above_target(
    package: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    A header whose result is above `2**256 / difficulty` is invalid, even
    with the right mix digest. With a difficulty of `2**255`, the result
    must be below 2.
    """
    fork = use_epoch_zero_cache(package, monkeypatch)
    with pytest.raises(InvalidBlock):
        fork.validate_proof_of_work(sealed_header(package, 2**255))
