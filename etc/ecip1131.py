"""
The base fee of [EIP-1559] pinned at zero, as ECIP-1131 specifies.

The fee market transactions, the header field `base_fee_per_gas` and the
processing of transactions are those of EIP-1559, but the base fee is not
computed from the parent: it is `PINNED_BASE_FEE` in every block, the first
one included. The gas target of a block is its gas limit (an elasticity
multiplier of 1), so every block, the first one included, checks its gas
limit against that of its parent with the rule that the fork already has,
and the gas limit is not doubled at activation.

The header gains exactly one field, so an ommer numbered before the
activation block is a header of the fork before, with 15 fields, and is
validated under the rules of its own number (`validate_ommer_header`).

The recipe of the fork package that adopts ECIP-1131 makes `fork.py` import
`calculate_base_fee_per_gas`, compute the expected base fee of a header
with `base_fee_per_gas`, validate ommers with `validate_ommer_header` and
hash the proof of work fields of a header with `pow_fields`, and makes the
ommers of a block `OmmerHeader`s (change ECIP-1131 of
`recipes/wasp/spec.toml`).

[EIP-1559]: https://eips.ethereum.org/EIPS/eip-1559
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, Any, Tuple, Union

from ethereum_rlp import rlp
from ethereum_types.bytes import Bytes, Bytes8, Bytes32
from ethereum_types.frozen import slotted_freezable
from ethereum_types.numeric import U256, Uint

from ethereum.crypto.hash import Hash32, keccak256
from ethereum.exceptions import InvalidBlock
from ethereum.fork_criteria import ByBlockNumber
from ethereum.state import Address, Root

from .fork_types import Bloom

if TYPE_CHECKING:
    from .blocks import Header
    from .fork import BlockChain

PINNED_BASE_FEE = Uint(0)
"""
The base fee of every block. See ECIP-1131.
"""


@slotted_freezable
@dataclass
class PreForkHeader:
    """
    The header of a block numbered before the activation block: the fields
    of `Header` without `base_fee_per_gas`. A block of the fork has one only
    as an ommer. See ECIP-1131.
    """

    parent_hash: Hash32
    ommers_hash: Hash32
    coinbase: Address
    state_root: Root
    transactions_root: Root
    receipt_root: Root
    bloom: Bloom
    difficulty: Uint
    number: Uint
    gas_limit: Uint
    gas_used: Uint
    timestamp: U256
    extra_data: Bytes
    mix_digest: Bytes32
    nonce: Bytes8


OmmerHeader = Union["Header", PreForkHeader]
"""
The header of an ommer: a `Header`, or a `PreForkHeader` for an ommer
numbered before the activation block. The name `Header` is resolved in
`blocks.py`, which defines it and the `Block` that holds the ommers.
"""


def calculate_base_fee_per_gas(
    block_gas_limit: Uint,
    parent_gas_limit: Uint,
    parent_gas_used: Uint,
    parent_base_fee_per_gas: Uint,
) -> Uint:
    """
    The base fee of a block whose parent has a base fee: `PINNED_BASE_FEE`,
    after the check of its gas limit against that of its parent. The gas
    used and the base fee of the parent do not change it. See ECIP-1131.
    """
    from .fork import check_gas_limit

    del parent_gas_used, parent_base_fee_per_gas
    if not check_gas_limit(block_gas_limit, parent_gas_limit):
        raise InvalidBlock
    return PINNED_BASE_FEE


def base_fee_per_gas(header: Header, parent_header: Any) -> Uint:
    """
    The base fee that a header must have: `PINNED_BASE_FEE`, after the
    check of its gas limit against that of its parent. This holds for the
    activation block too, whose parent has no base fee. See ECIP-1131.
    """
    from .fork import check_gas_limit

    if not check_gas_limit(header.gas_limit, parent_header.gas_limit):
        raise InvalidBlock
    return PINNED_BASE_FEE


def is_before_fork(number: Uint) -> bool:
    """
    Whether a block number is before the activation block. A fork that is
    not scheduled by block number has no activation block, so no number is.
    """
    # `fork.py` imports this module, and the validator of EELS replaces
    # `FORK_CRITERIA` in the package while a transition runs.
    from . import FORK_CRITERIA

    return (
        isinstance(FORK_CRITERIA, ByBlockNumber)
        and number < FORK_CRITERIA.block_number
    )


def validate_ommer_header(chain: BlockChain, header: OmmerHeader) -> None:
    """
    Validate the header of an ommer under the rules of its own number. An
    ommer numbered from the activation block on is a `Header`, validated as
    the header of a block. An ommer numbered before it is a
    `PreForkHeader`, validated under the rules of the fork before, which
    are those of `validate_header` without the base fee. Either shape at
    the other numbers is invalid. See ECIP-1131.
    """
    from .fork import validate_header

    if not isinstance(header, PreForkHeader):
        if is_before_fork(header.number):
            raise InvalidBlock
        validate_header(chain, header)
    elif is_before_fork(header.number):
        validate_pre_fork_header(chain, header)
    else:
        raise InvalidBlock


def validate_pre_fork_header(chain: BlockChain, header: PreForkHeader) -> None:
    """
    Validate a header numbered before the activation block, under the rules
    of the fork before: those of `validate_header`, without the base fee.
    """
    from .fork import (
        EMPTY_OMMER_HASH,
        calculate_block_difficulty,
        check_gas_limit,
        validate_proof_of_work,
    )

    if header.number < Uint(1):
        raise InvalidBlock
    parent_header_number = header.number - Uint(1)
    first_block_number = chain.blocks[0].header.number
    last_block_number = chain.blocks[-1].header.number
    if (
        parent_header_number < first_block_number
        or parent_header_number > last_block_number
    ):
        raise InvalidBlock
    parent_header = chain.blocks[
        parent_header_number - first_block_number
    ].header

    if header.gas_used > header.gas_limit:
        raise InvalidBlock
    if not check_gas_limit(header.gas_limit, parent_header.gas_limit):
        raise InvalidBlock

    parent_has_ommers = parent_header.ommers_hash != EMPTY_OMMER_HASH
    if header.timestamp <= parent_header.timestamp:
        raise InvalidBlock
    if header.number != parent_header.number + Uint(1):
        raise InvalidBlock
    if len(header.extra_data) > 32:
        raise InvalidBlock

    block_difficulty = calculate_block_difficulty(
        header.number,
        header.timestamp,
        parent_header.timestamp,
        parent_header.difficulty,
        parent_has_ommers,
    )
    if header.difficulty != block_difficulty:
        raise InvalidBlock

    if header.parent_hash != keccak256(rlp.encode(parent_header)):
        raise InvalidBlock

    validate_proof_of_work(header)


def pow_fields(header: OmmerHeader) -> Tuple[Any, ...]:
    """
    The fields of a header that its proof of work hashes: all of them but
    `mix_digest` and `nonce`, in order, so `base_fee_per_gas` only when the
    header has it.
    """
    return tuple(
        getattr(header, field.name)
        for field in fields(header)
        if field.name not in ("mix_digest", "nonce")
    )
