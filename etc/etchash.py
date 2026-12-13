"""
Etchash: Ethash with a longer epoch.

.. contents:: Table of Contents
    :backlinks: none
    :local:

Introduction
------------

[ECIP-1099] doubles the length of an Ethash epoch, from 30,000 to 60,000
blocks, so that the cache and the dataset grow at half the rate. The cache
and dataset sizes are computed from the new epoch number. The seed is still
derived with the old epoch length, so that no seed of an earlier epoch is
used again.

Everything else, including the hashing, is that of Ethash, and is taken
from [`ethereum.ethash`].

[ECIP-1099]: https://ecips.ethereumclassic.org/ECIPs/ecip-1099
[`ethereum.ethash`]: ref:ethereum.ethash
"""

from typing import Tuple

from ethereum_types.bytes import Bytes
from ethereum_types.numeric import U32, Uint

from ethereum.crypto.hash import Hash32, keccak256, keccak512
from ethereum.ethash import (
    CACHE_EPOCH_GROWTH_SIZE,
    CACHE_ROUNDS,
    DATASET_EPOCH_GROWTH_SIZE,
    HASH_BYTES,
    INITIAL_CACHE_SIZE,
    INITIAL_DATASET_SIZE,
    MIX_BYTES,
)
from ethereum.ethash import EPOCH_SIZE as SEED_EPOCH_SIZE
from ethereum.utils.numeric import is_prime, le_bytes_to_uint32_sequence

EPOCH_SIZE = Uint(60000)
"""
Number of blocks in an epoch. The Ethash epoch length,
`ethereum.ethash.EPOCH_SIZE`, is still used to derive the seed.
"""


def epoch(block_number: Uint) -> Uint:
    """
    Obtain the epoch number to which the block identified by `block_number`
    belongs. The first epoch is numbered zero.
    """
    return block_number // EPOCH_SIZE


def cache_size(block_number: Uint) -> Uint:
    """
    Obtain the cache size (in bytes) of the epoch to which `block_number`
    belongs: the highest prime number of hashes below what linear growth by
    epoch gives, as in Ethash.
    """
    size = INITIAL_CACHE_SIZE + (CACHE_EPOCH_GROWTH_SIZE * epoch(block_number))
    size -= HASH_BYTES
    while not is_prime(size // HASH_BYTES):
        size -= Uint(2) * HASH_BYTES

    return size


def dataset_size(block_number: Uint) -> Uint:
    """
    Obtain the dataset size (in bytes) of the epoch to which `block_number`
    belongs: the highest prime number of mixes below what linear growth by
    epoch gives, as in Ethash.
    """
    size = INITIAL_DATASET_SIZE + (
        DATASET_EPOCH_GROWTH_SIZE * epoch(block_number)
    )
    size -= MIX_BYTES
    while not is_prime(size // MIX_BYTES):
        size -= Uint(2) * MIX_BYTES

    return size


def generate_seed(block_number: Uint) -> Hash32:
    """
    Obtain the cache generation seed for the block identified by
    `block_number`.

    The seed is the zero hash hashed once per Ethash epoch up to the first
    block of the Etchash epoch, that is twice per Etchash epoch.
    """
    first_block = epoch(block_number) * EPOCH_SIZE + Uint(1)
    rounds = first_block // SEED_EPOCH_SIZE
    seed = b"\x00" * 32
    while rounds != 0:
        seed = keccak256(seed)
        rounds -= Uint(1)
    return Hash32(seed)


def generate_cache(block_number: Uint) -> Tuple[Tuple[U32, ...], ...]:
    """
    Generate the cache for the block identified by `block_number`, as Ethash
    does, from the Etchash seed and cache size.
    """
    seed = generate_seed(block_number)
    cache_size_bytes = cache_size(block_number)
    cache_size_words = cache_size_bytes // HASH_BYTES
    cache = [keccak512(seed)]
    for index in range(1, cache_size_words):
        cache_item = keccak512(cache[index - 1])
        cache.append(cache_item)

    for _ in range(CACHE_ROUNDS):
        for index in range(cache_size_words):
            # Converting `cache_size_words` to int as `-1 + Uint(5)` is an
            # error.
            first_cache_item = cache[
                (index - 1 + int(cache_size_words)) % int(cache_size_words)
            ]
            second_cache_item = cache[
                U32.from_le_bytes(cache[index][0:4]) % U32(cache_size_words)
            ]
            items = zip(first_cache_item, second_cache_item, strict=True)
            result = Bytes([a ^ b for a, b in items])
            cache[index] = keccak512(result)

    return tuple(
        le_bytes_to_uint32_sequence(cache_item) for cache_item in cache
    )
