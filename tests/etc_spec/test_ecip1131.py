"""
The base fee pinned at 0 and the ommers numbered before the activation
block of Wasp (ECIP-1131), in `etc/ecip1131.py`.

The fixtures reach these functions through whole blocks, where a later or
earlier check can hide a missing one. The tests here call them directly,
with one broken rule per case. Proof of work is not checked here (see
`test_proof_of_work.py`): every header passes it.
"""

from dataclasses import replace
from importlib import import_module
from types import ModuleType, SimpleNamespace
from typing import Any, List

import pytest
from ethereum_rlp import rlp
from ethereum_types.bytes import Bytes, Bytes8, Bytes32, Bytes256
from ethereum_types.numeric import U256, Uint

from ethereum.crypto.hash import keccak256
from ethereum.exceptions import InvalidBlock
from ethereum.fork_criteria import ByBlockNumber, Unscheduled
from ethereum.state import Address

PACKAGE = "ethereum.forks.wasp"

EMPTY_TRIE = Bytes32(
    bytes.fromhex(
        "56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421"
    )
)
EMPTY_OMMERS_HASH = keccak256(rlp.encode([]))

GAS_LIMIT = 8_000_000
"""The gas limit of every block of the chain."""

ACTIVATION_BLOCK = 5
"""The activation block of Wasp in the tests that schedule it."""


def module(name: str) -> ModuleType:
    """Return a module of the Wasp package."""
    return import_module(f"{PACKAGE}.{name}")


@pytest.fixture
def ecip1131(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """
    Return the module of ECIP-1131, with the proof of work check of the
    fork package turned off.
    """
    monkeypatch.setattr(
        module("fork"), "validate_proof_of_work", lambda _header: None
    )
    return module("ecip1131")


def pre_fork_header(number: int, parent: Any = None, **changes: Any) -> Any:
    """
    Return a valid header of 15 fields numbered `number`: the child of
    `parent`, 13 seconds after it, or a genesis header.
    """
    fork = module("fork")
    if parent is None:
        header = module("ecip1131").PreForkHeader(
            parent_hash=Bytes32(b"\x00" * 32),
            ommers_hash=EMPTY_OMMERS_HASH,
            coinbase=Address(b"\x00" * 20),
            state_root=EMPTY_TRIE,
            transactions_root=EMPTY_TRIE,
            receipt_root=EMPTY_TRIE,
            bloom=Bytes256(b"\x00" * 256),
            difficulty=Uint(0x20000),
            number=Uint(number),
            gas_limit=Uint(GAS_LIMIT),
            gas_used=Uint(0),
            timestamp=U256(1_000_000),
            extra_data=Bytes(b""),
            mix_digest=Bytes32(b"\x00" * 32),
            nonce=Bytes8(b"\x00" * 8),
        )
    else:
        timestamp = parent.timestamp + U256(13)
        header = replace(
            parent,
            parent_hash=keccak256(rlp.encode(parent)),
            number=Uint(number),
            timestamp=timestamp,
            difficulty=fork.calculate_block_difficulty(
                Uint(number),
                timestamp,
                parent.timestamp,
                parent.difficulty,
                parent.ommers_hash != EMPTY_OMMERS_HASH,
            ),
            extra_data=Bytes(b"ommer"),
        )
    return replace(header, **changes)


def chain_of(*numbers: int) -> SimpleNamespace:
    """
    Return a chain whose blocks have the headers of 15 fields numbered
    `numbers`, each the child of the one before.
    """
    headers: List[Any] = [pre_fork_header(numbers[0])]
    for number in numbers[1:]:
        headers.append(pre_fork_header(number, headers[-1]))
    return SimpleNamespace(
        blocks=[SimpleNamespace(header=header) for header in headers]
    )


CHAIN = (0, 1, 2, 3, 4)
"""The block numbers of the chain of most tests."""


def ommer_of(chain: SimpleNamespace, position: int, **changes: Any) -> Any:
    """
    Return a header of 15 fields that is a valid child of the block at
    `position` in the chain, with `changes`.
    """
    parent = chain.blocks[position].header
    return replace(pre_fork_header(int(parent.number) + 1, parent), **changes)


def test_valid_pre_fork_header(ecip1131: ModuleType) -> None:
    """A header of 15 fields that follows the rules of Spiral is valid."""
    chain = chain_of(*CHAIN)
    ecip1131.validate_pre_fork_header(chain, ommer_of(chain, 3))


def test_pre_fork_header_number_zero(ecip1131: ModuleType) -> None:
    """A header numbered 0 has no parent, and is invalid."""
    chain = chain_of(*CHAIN)
    with pytest.raises(InvalidBlock):
        ecip1131.validate_pre_fork_header(
            chain, ommer_of(chain, 0, number=Uint(0))
        )


@pytest.mark.parametrize(
    "numbers,number",
    [
        pytest.param((2, 3, 4), 2, id="parent_before_first_block"),
        pytest.param(CHAIN, 6, id="parent_after_last_block"),
    ],
)
def test_pre_fork_header_parent_not_in_chain(
    ecip1131: ModuleType, numbers: tuple, number: int
) -> None:
    """
    A header whose parent number is outside the blocks of the chain is
    invalid: here the chain starts at block 2 and the header is numbered 2,
    or the chain ends at block 4 and the header is numbered 6.
    """
    chain = chain_of(*numbers)
    header = ommer_of(chain, len(numbers) - 2, number=Uint(number))
    with pytest.raises(InvalidBlock):
        ecip1131.validate_pre_fork_header(chain, header)


def test_pre_fork_header_number_not_after_parent(
    ecip1131: ModuleType,
) -> None:
    """
    A header whose number does not follow that of its parent is invalid.
    The parent is looked up by number, so only a chain whose blocks are not
    numbered one after the other can show it: here block 3 of the chain is
    numbered 7, and the header, numbered 4, is a valid child of it in every
    other way.
    """
    chain = chain_of(0, 1, 2, 7)
    parent = chain.blocks[3].header
    header = pre_fork_header(8, parent)
    header = replace(
        header,
        number=Uint(4),
        difficulty=module("fork").calculate_block_difficulty(
            Uint(4),
            header.timestamp,
            parent.timestamp,
            parent.difficulty,
            False,
        ),
    )
    with pytest.raises(InvalidBlock):
        ecip1131.validate_pre_fork_header(chain, header)


@pytest.mark.parametrize(
    "field",
    [
        "gas_used",
        "gas_limit_up",
        "gas_limit_down",
        "timestamp_equal",
        "timestamp_earlier",
        "extra_data",
        "difficulty",
        "parent_hash",
    ],
)
def test_pre_fork_header_rule(ecip1131: ModuleType, field: str) -> None:
    """
    A header of 15 fields that breaks one header rule of Spiral is invalid:
    a gas used above its gas limit, a gas limit that differs from that of
    its parent by 1/1024 of it, a timestamp equal to or one second before
    that of its parent (with the difficulty of that timestamp), 33 bytes of
    extra data, a difficulty one above the one that follows from its
    parent, or the hash of block 2 as its parent hash.
    """
    chain = chain_of(*CHAIN)
    parent = chain.blocks[3].header
    header = ommer_of(chain, 3)
    delta = Uint(GAS_LIMIT // 1024)
    if field == "gas_used":
        header = replace(header, gas_used=header.gas_limit + Uint(1))
    elif field == "gas_limit_up":
        header = replace(header, gas_limit=parent.gas_limit + delta)
    elif field == "gas_limit_down":
        header = replace(header, gas_limit=parent.gas_limit - delta)
    elif field.startswith("timestamp"):
        header = replace(
            header,
            timestamp=parent.timestamp,
            difficulty=module("fork").calculate_block_difficulty(
                header.number,
                parent.timestamp,
                parent.timestamp,
                parent.difficulty,
                False,
            ),
        )
        if field == "timestamp_earlier":
            header = replace(header, timestamp=parent.timestamp - U256(1))
    elif field == "extra_data":
        header = replace(header, extra_data=Bytes(b"\x01" * 33))
    elif field == "difficulty":
        header = replace(header, difficulty=header.difficulty + Uint(1))
    else:
        header = replace(
            header,
            parent_hash=keccak256(rlp.encode(chain.blocks[2].header)),
        )
    with pytest.raises(InvalidBlock):
        ecip1131.validate_pre_fork_header(chain, header)


def test_pre_fork_header_extra_data_32_bytes(ecip1131: ModuleType) -> None:
    """A header of 15 fields with 32 bytes of extra data is valid."""
    chain = chain_of(*CHAIN)
    header = ommer_of(chain, 3, extra_data=Bytes(b"\x01" * 32))
    ecip1131.validate_pre_fork_header(chain, header)


def test_pre_fork_header_proof_of_work(
    ecip1131: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A header of 15 fields goes through the proof of work check."""
    chain = chain_of(*CHAIN)
    checked: List[Any] = []
    monkeypatch.setattr(
        module("fork"), "validate_proof_of_work", checked.append
    )
    header = ommer_of(chain, 3)
    ecip1131.validate_pre_fork_header(chain, header)
    assert checked == [header]


@pytest.mark.parametrize(
    "parent_gas_used,parent_base_fee",
    [(0, 0), (6_000_000, 0), (GAS_LIMIT, 0), (0, 7), (GAS_LIMIT, 10**9)],
)
@pytest.mark.parametrize(
    "gas_limit",
    [
        GAS_LIMIT,
        GAS_LIMIT + GAS_LIMIT // 1024 - 1,
        GAS_LIMIT - GAS_LIMIT // 1024 + 1,
    ],
)
def test_base_fee_is_pinned(
    parent_gas_used: int, parent_base_fee: int, gas_limit: int
) -> None:
    """
    The base fee of a block with a valid gas limit is 0, whatever the gas
    used and the base fee of its parent (ECIP-1131).
    """
    base_fee = module("ecip1131").calculate_base_fee_per_gas(
        Uint(gas_limit),
        Uint(GAS_LIMIT),
        Uint(parent_gas_used),
        Uint(parent_base_fee),
    )
    assert base_fee == Uint(0)


@pytest.mark.parametrize(
    "gas_limit",
    [
        pytest.param(GAS_LIMIT + GAS_LIMIT // 1024, id="up_by_1_1024"),
        pytest.param(GAS_LIMIT - GAS_LIMIT // 1024, id="down_by_1_1024"),
        pytest.param(GAS_LIMIT * 2, id="doubled"),
    ],
)
def test_base_fee_gas_limit_out_of_bounds(gas_limit: int) -> None:
    """
    The base fee of a block whose gas limit differs from that of its parent
    by 1/1024 of it or more cannot be computed: the block is invalid. The
    gas limit is not doubled at the activation (an elasticity multiplier of
    1), so a doubled gas limit is out of bounds too.
    """
    with pytest.raises(InvalidBlock):
        module("ecip1131").calculate_base_fee_per_gas(
            Uint(gas_limit), Uint(GAS_LIMIT), Uint(0), Uint(0)
        )


def test_is_before_fork_unscheduled(monkeypatch: pytest.MonkeyPatch) -> None:
    """While Wasp is not scheduled, no block number is before it."""
    monkeypatch.setattr(
        import_module(PACKAGE), "FORK_CRITERIA", Unscheduled(order_index=0)
    )
    assert not module("ecip1131").is_before_fork(Uint(0))


@pytest.mark.parametrize(
    "number,before", [(0, True), (4, True), (5, False), (6, False)]
)
def test_is_before_fork_scheduled(
    monkeypatch: pytest.MonkeyPatch, number: int, before: bool
) -> None:
    """With Wasp activated at block 5, the blocks 0 to 4 are before it."""
    monkeypatch.setattr(
        import_module(PACKAGE),
        "FORK_CRITERIA",
        ByBlockNumber(ACTIVATION_BLOCK),
    )
    assert module("ecip1131").is_before_fork(Uint(number)) is before


def test_ommer_shape_must_match_number(
    ecip1131: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    With Wasp activated at block 5, an ommer of 15 fields numbered 5 or
    later is invalid, and so is an ommer of 16 fields numbered before 5,
    whatever its other fields.
    """
    monkeypatch.setattr(
        import_module(PACKAGE),
        "FORK_CRITERIA",
        ByBlockNumber(ACTIVATION_BLOCK),
    )
    chain = chain_of(0, 1, 2, 3, 4, 5)
    with pytest.raises(InvalidBlock):
        ecip1131.validate_ommer_header(chain, ommer_of(chain, 4))
    pre_fork = ommer_of(chain, 3)
    header = module("blocks").Header(
        **{
            name: getattr(pre_fork, name)
            for name in pre_fork.__dataclass_fields__
        },
        base_fee_per_gas=Uint(0),
    )
    with pytest.raises(InvalidBlock):
        ecip1131.validate_ommer_header(chain, header)


@pytest.mark.parametrize(
    "gas_limit,valid",
    [
        pytest.param(GAS_LIMIT, True, id="same"),
        pytest.param(
            GAS_LIMIT + GAS_LIMIT // 1024 - 1, True, id="up_in_bounds"
        ),
        pytest.param(GAS_LIMIT + GAS_LIMIT // 1024, False, id="up_by_1_1024"),
        pytest.param(
            GAS_LIMIT - GAS_LIMIT // 1024, False, id="down_by_1_1024"
        ),
        pytest.param(GAS_LIMIT * 2, False, id="doubled"),
    ],
)
def test_header_base_fee(gas_limit: int, valid: bool) -> None:
    """
    The base fee that a header must have is 0, also for the activation
    block, whose parent has no base fee, and a header whose gas limit
    differs from that of its parent by 1/1024 of it or more is invalid.
    """
    chain = chain_of(*CHAIN)
    parent = chain.blocks[4].header
    header = SimpleNamespace(gas_limit=Uint(gas_limit))
    base_fee_per_gas = module("ecip1131").base_fee_per_gas
    if valid:
        assert base_fee_per_gas(header, parent) == Uint(0)
    else:
        with pytest.raises(InvalidBlock):
            base_fee_per_gas(header, parent)
