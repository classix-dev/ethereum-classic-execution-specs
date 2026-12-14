"""
Etchash, the proof of work of Thanos and later forks (ECIP-1099).

The block is block 11,700,000 of Ethereum Classic mainnet, the first block
of Thanos.
"""

from dataclasses import replace
from functools import lru_cache
from importlib import import_module

import pytest
from ethereum_rlp import rlp
from ethereum_types.bytes import Bytes, Bytes8, Bytes32, Bytes256
from ethereum_types.numeric import U256, Uint

from ethereum import ethash
from ethereum.crypto.hash import keccak256
from ethereum.exceptions import InvalidBlock
from ethereum.forks.thanos import etchash
from ethereum.forks.thanos.blocks import Header
from ethereum.state import Address

BLOCK_HASH = bytes.fromhex(
    "3cdbd6d80f7fd983ac2a6b13230f56c61dc58cef3deeaeaffda36ca5efc6cb31"
)
EMPTY_TRIE = bytes.fromhex(
    "56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421"
)

HEADER = Header(
    parent_hash=Bytes32.fromhex(
        "adaa50fd7a72baa19df873163b563c7cfa5ad254ca8dcf3b019076499e219e2e"
    ),
    ommers_hash=Bytes32.fromhex(
        "1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347"
    ),
    coinbase=Address.fromhex("df7d7e053933b5cc24372f878c90e62dadad5d42"),
    state_root=Bytes32.fromhex(
        "373bd9a0991eff6c03f5ead0f25a0466a2ae10cf80cb37bd51d144f68668af29"
    ),
    transactions_root=Bytes32(EMPTY_TRIE),
    receipt_root=Bytes32(EMPTY_TRIE),
    bloom=Bytes256(b"\x00" * 256),
    difficulty=Uint(0x317DF020BDE4),
    number=Uint(11_700_000),
    gas_limit=Uint(0x7A6D21),
    gas_used=Uint(0),
    timestamp=U256(0x5FC2A999),
    extra_data=Bytes(bytes.fromhex("7374726174756d2d65752d31")),
    mix_digest=Bytes32.fromhex(
        "5f688fe8043392fd60d661edd5744dcb3d557042d3e472e7a708294c34216fb8"
    ),
    nonce=Bytes8.fromhex("69710a743181b923"),
)


def test_header_hash() -> None:
    """The header above is the mainnet header of block 11,700,000."""
    assert keccak256(rlp.encode(HEADER)) == BLOCK_HASH


def test_epoch() -> None:
    """An Etchash epoch is 60,000 blocks long."""
    assert etchash.epoch(Uint(11_699_999)) == Uint(194)
    assert etchash.epoch(Uint(11_700_000)) == Uint(195)
    assert etchash.epoch(Uint(11_759_999)) == Uint(195)
    assert etchash.epoch(Uint(11_760_000)) == Uint(196)


def test_seed_continues_ethash_seeds() -> None:
    """
    The seed of Etchash epoch 195 is the seed of Ethash epoch 390, the
    Ethash epoch of block 11,700,000, so no earlier seed is used again.
    """
    assert etchash.generate_seed(Uint(11_700_000)) == ethash.generate_seed(
        Uint(11_700_000)
    )
    assert etchash.generate_seed(Uint(11_760_000)) == ethash.generate_seed(
        Uint(11_760_000)
    )


def test_sizes_follow_etchash_epoch() -> None:
    """
    Cache and dataset sizes are those of Ethash for the Etchash epoch, so
    they are those of Ethash epoch 195 at block 11,700,000.
    """
    ethash_block = Uint(195 * 30_000)
    assert etchash.cache_size(Uint(11_700_000)) == ethash.cache_size(
        ethash_block
    )
    assert etchash.dataset_size(Uint(11_700_000)) == ethash.dataset_size(
        ethash_block
    )
    assert etchash.cache_size(Uint(11_700_000)) < ethash.cache_size(
        Uint(11_700_000)
    )


cached_cache = lru_cache(maxsize=1)(etchash.generate_cache)
"""The Etchash cache, generated once for all forks."""


@pytest.mark.slow
@pytest.mark.parametrize(
    "package", ["thanos", "magneto", "mystique", "spiral"]
)
def test_proof_of_work_of_block_11700000(
    package: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    The mainnet header of block 11,700,000 passes the Etchash proof of work
    check of every fork that uses Etchash and has the header of that block,
    and fails it with another nonce. Wasp also uses Etchash, but its header
    has a base fee: `test_proof_of_work.py` covers it.

    Generating the cache takes a few seconds, once.
    """
    fork_module = import_module(f"ethereum.forks.{package}.fork")
    monkeypatch.setattr(fork_module, "generate_cache", cached_cache)
    fork_module.validate_proof_of_work(HEADER)
    with pytest.raises(InvalidBlock):
        fork_module.validate_proof_of_work(
            replace(HEADER, nonce=Bytes8.fromhex("69710a743181b924"))
        )
