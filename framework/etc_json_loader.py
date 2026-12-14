"""
Run the blockchain fixtures of the Ethereum Classic forks with the EELS
block validator (`tests/json_loader`).

The validator imports every block of a fixture with the spec of its fork,
as a client would. `tools/etc.py validate` places this file at
`tests/etc_json_loader.py` in the EELS checkout and loads it as the pytest
plugin of the validator, in place of `tests/json_loader/conftest.py`. It
takes the hooks of that conftest, except the one that collects the fixture
files, which it collects with subclasses of the classes of the validator,
defined here. No object of EELS is changed. The subclasses differ in two
things:

- The validator names forks by their title ("Gas Reprice"), while
  fixtures name them by their fork class ("GasReprice"). The fork class
  names of the ETC forks, the packages built from the recipes of this
  repository, which have a `PROVENANCE.toml` written by the alignment
  library, are translated to titles, in the network of a fixture and at
  either end of a transition. The fork options (`--fork`, `--from` and
  `--until`) take fork class names for them too.
- The validator takes the chain identifier from the genesis header, where
  fixtures do not carry it, and falls back to 1. The identifier in the
  fixture's `config` is copied to the genesis header of the loaded data.

Some bodies of the validator are copied here, because a subclass cannot
reuse them. The plugin records a hash of the source of each, and refuses
to load when the validator of the pinned EELS commit has another one, so
that a change of the validator is reviewed in the copy. A fixtures file
that cannot be read is an error. The `--optimized` option of the
validator, which patches EELS modules at run time, is refused.

A fixture whose genesis header has a block number other than 0 is an
error too. The validator takes the genesis as the fixture gives it, but
clients build the genesis of a blockchain test from its fields at block
0, and so get another genesis hash and reject the fixture. A state test
whose environment has the block number `n` becomes a blockchain test
whose genesis has the number `n - 1`, so a state test that is also filled
as a blockchain test must use the block number 1 (the default).

A fixture whose genesis header has a base fee other than 0 is an error as
well. The base fee of an Ethereum Classic fork is 0 in every block, the
genesis included (ECIP-1131), and the validator does not check the genesis.
The filler gives the genesis of every blockchain test of such a fork a base
fee of 0, whatever the test sets (`framework/etc_conftest.py`), so the
check fails only for a fixture written another way.
"""

import hashlib
import inspect
import json
from functools import cached_property
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional, Type

import pytest
from execution_testing.evm_tools.t8n import ForkCache
from pytest import Collector, Config, Item

from tests.json_loader import FORKS
from tests.json_loader import conftest as upstream_conftest
from tests.json_loader.conftest import (
    pytest_addoption,
    pytest_collection_modifyitems,
    pytest_runtest_teardown,
    pytest_unconfigure,
)
from tests.json_loader.helpers import (
    ALL_FIXTURE_TYPES,
    Fixture,
    FixturesFile,
)
from tests.json_loader.helpers.exceptional_test_patterns import (
    exceptional_blockchain_test_patterns,
)
from tests.json_loader.helpers.load_blockchain_tests import (
    BlockchainTestFixture,
    ForkTransition,
    spec_fork_name,
)
from tests.json_loader.helpers.select_tests import extract_affected_forks
from tests.json_loader.stash_keys import desired_forks_key, fork_cache_key

__all__ = [
    "pytest_addoption",
    "pytest_collect_file",
    "pytest_collection_modifyitems",
    "pytest_configure",
    "pytest_runtest_teardown",
    "pytest_unconfigure",
]

COPIES = {
    "BlockchainTestFixture.__init__": (
        BlockchainTestFixture.__init__,
        "098b65ca1750",
        "EtcBlockchainTestFixture.__init__",
    ),
    "BlockchainTestFixture.has_desired_fork": (
        BlockchainTestFixture.has_desired_fork.__func__,  # type: ignore
        "3157a825d598",
        "EtcBlockchainTestFixture.has_desired_fork",
    ),
    "FixturesFile.data": (
        FixturesFile.data.func,  # type: ignore
        "49662d94a4f2",
        "EtcFixturesFile.data",
    ),
    "FixturesFile.collect": (
        FixturesFile.collect,
        "0b3d60af957f",
        "EtcFixturesFile.collect",
    ),
    "json_loader.conftest.pytest_configure": (
        upstream_conftest.pytest_configure,
        "1f31f1446a84",
        "_desired_forks and pytest_configure",
    ),
}
"""
The functions of the validator whose bodies are copied below, each with
the hash of its source at the EELS commit of `eels.toml` and the copy to
update when it changes.
"""


def check_copies() -> None:
    """
    Fail when the source of a function of the validator that is copied
    here differs from the recorded one, so that a new EELS commit cannot
    change the validator without the copy being reviewed.
    """
    for name, (function, recorded, copy) in COPIES.items():
        source = inspect.getsource(function)
        found = hashlib.sha256(source.encode()).hexdigest()[:12]
        if found != recorded:
            raise RuntimeError(
                f"{name} of the EELS validator changed (source hash "
                f"{found}, recorded {recorded}). Update the copy "
                f"{copy} in framework/etc_json_loader.py, then record "
                f"the new hash in COPIES."
            )


check_copies()

BUILT_MARKER = "# Generated by eels_align."
"""Start of the `PROVENANCE.toml` of a package built from a recipe."""


def _built(fork: Any) -> bool:
    """Return whether the package of a fork was built from a recipe."""
    manifest = Path(fork.mod.__file__).parent / "PROVENANCE.toml"
    return manifest.is_file() and manifest.read_text().startswith(BUILT_MARKER)


TITLES: Dict[str, str] = {
    fork.short_name.title().replace("_", ""): key
    for key, fork in FORKS.items()
    if _built(fork)
}
"""Title of each ETC fork, by the name of its fork class."""


def title(name: str) -> str:
    """
    Return the name of the validator for the fork that fixtures name
    `name`: its title for an ETC fork, `name` otherwise.
    """
    return TITLES.get(name, name)


def transition(network: str) -> Optional[ForkTransition]:
    """
    Return the transition of a fixture's network, with both forks named
    as the validator names them, or `None` for a plain fork.
    """
    parsed = ForkTransition.parse(network)
    if parsed is None:
        return None
    return ForkTransition(
        title(parsed.from_fork), title(parsed.to_fork), parsed.criteria
    )


def _desired_forks(config: Config) -> List[str]:
    """
    Return the forks to run, as `pytest_configure` of the validator selects
    them, with fork class names accepted in the fork options.
    """
    all_forks = list(FORKS.keys())
    single_fork = title(config.getoption("single_fork", ""))
    forks_from = title(config.getoption("forks_from", ""))
    forks_until = title(config.getoption("forks_until", ""))
    file_list = config.getoption("file_list", None)

    if single_fork:
        if single_fork not in all_forks:
            raise ValueError(f"Unknown fork: {single_fork}")
        return [single_fork]
    if forks_from or forks_until:
        start_idx = 0
        end_idx = len(all_forks)
        if forks_from:
            try:
                start_idx = all_forks.index(forks_from)
            except ValueError as e:
                raise ValueError(f"Unknown fork: {forks_from}") from e
        if forks_until:
            try:
                # +1 to include the until fork
                end_idx = all_forks.index(forks_until) + 1
            except ValueError as e:
                raise ValueError(f"Unknown fork: {forks_until}") from e
        if start_idx >= end_idx:
            raise ValueError(f"{forks_until} is before {forks_from}")
        return all_forks[start_idx:end_idx]
    if file_list:
        return extract_affected_forks(config.rootpath, file_list, False)
    return all_forks


def pytest_configure(config: Config) -> None:
    """
    Configure as `pytest_configure` of the validator does, with fork class
    names taken in the fork options.
    """
    if config.getoption("optimized"):
        raise pytest.UsageError(
            "--optimized is not supported: it patches the EELS modules "
            "at run time, and this repository never does"
        )

    if config.getoption("evm_trace"):
        from execution_testing.evm_tools.t8n.evm_trace.eip3155 import (
            Eip3155Tracer,
        )

        import ethereum.trace

        ethereum.trace.set_evm_trace(Eip3155Tracer())

    desired_forks = _desired_forks(config)
    if not any(desired_forks):
        print("No fork specific tests will be run!!!")
    else:
        print(
            "Running tests for the following forks: "
            + ", ".join(desired_forks)
        )
    config.stash[desired_forks_key] = desired_forks

    fork_cache = ForkCache()
    fork_cache.__enter__()
    config.stash[fork_cache_key] = fork_cache


def pytest_collect_file(
    file_path: Path, parent: Collector
) -> Collector | None:
    """Collect the test cases of a fixtures file."""
    if file_path.suffix == ".json":
        return EtcFixturesFile.from_parent(parent, path=file_path)
    return None


class EtcBlockchainTestFixture(BlockchainTestFixture):
    """A blockchain test fixture, with its forks named as above."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Initialize the fixture as `BlockchainTestFixture` does, with the
        forks of its network named by the validator.
        """
        super(BlockchainTestFixture, self).__init__(*args, **kwargs)
        self.fork_name = self.test_dict["network"]
        self.add_marker(pytest.mark.fork(self.fork_name))
        self.add_marker("json_blockchain_tests")
        self.transition = transition(self.fork_name)
        if self.transition is None:
            spec_fork = spec_fork_name(title(self.fork_name))
        else:
            spec_fork = spec_fork_name(self.transition.to_fork)
        self.eels_fork = FORKS[spec_fork].short_name

        test_patterns = exceptional_blockchain_test_patterns(
            self.fork_name, self.eels_fork
        )
        if any(x.search(self.nodeid) for x in test_patterns.expected_fail):
            self.add_marker(pytest.mark.skip("Expected to fail"))
        if any(x.search(self.nodeid) for x in test_patterns.slow):
            self.add_marker("slow")
        if any(x.search(self.nodeid) for x in test_patterns.big_memory):
            self.add_marker("bigmem")

    @classmethod
    def has_desired_fork(
        cls, test_dict: Dict[str, Any], config: Config
    ) -> bool:
        """
        Check if the item fork is in the desired forks list, as
        `BlockchainTestFixture` does, with the forks named by the validator.
        """
        desired_forks = config.stash.get(desired_forks_key, None)
        if desired_forks is None:
            return True
        network = test_dict["network"]
        if spec_fork_name(title(network)) in desired_forks:
            return True
        parsed = transition(network)
        return (
            parsed is not None
            and spec_fork_name(parsed.from_fork) in FORKS
            and spec_fork_name(parsed.to_fork) in desired_forks
        )


FIXTURE_TYPES: List[Type[Fixture]] = [
    (
        EtcBlockchainTestFixture
        if fixture_type is BlockchainTestFixture
        else fixture_type
    )
    for fixture_type in ALL_FIXTURE_TYPES
]
"""The fixture types of the validator, with the blockchain type above."""


def _genesis_number(test_dict: Dict[str, Any]) -> int:
    """
    Return the block number of the genesis header of a fixture, or 0 when
    it has none.
    """
    header = test_dict.get("genesisBlockHeader")
    if not isinstance(header, dict):
        return 0
    number = header.get("number", 0)
    return int(number, 16) if isinstance(number, str) else int(number)


def _genesis_base_fee(test_dict: Dict[str, Any]) -> int:
    """
    Return the base fee of the genesis header of a fixture, or 0 when it
    has none.
    """
    header = test_dict.get("genesisBlockHeader")
    if not isinstance(header, dict):
        return 0
    base_fee = header.get("baseFeePerGas", 0)
    return int(base_fee, 16) if isinstance(base_fee, str) else int(base_fee)


class EtcFixturesFile(FixturesFile):
    """A fixtures file, with the chain identifier in the genesis headers."""

    @cached_property
    def data(self) -> Dict[str, Any]:
        """
        Return the JSON data of the full file, with the chain identifier
        of each fixture's `config` in its genesis header.
        """
        with self.fspath.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for test in data.values():
                if not isinstance(test, dict):
                    continue
                header = test.get("genesisBlockHeader")
                chain_id = test.get("config", {}).get("chainid")
                if isinstance(header, dict) and chain_id is not None:
                    header.setdefault("chainId", int(chain_id, 16))
        return data

    def collect(self) -> Generator[Item | Collector, None, None]:
        """
        Collect test cases from a single JSON fixtures file, as
        `FixturesFile` does, with the fixture types above. A file that
        cannot be read is an error, not a file without tests, and so is
        a fixture whose genesis header has a block number or a base fee
        other than 0.
        """
        try:
            loaded_file = self.data
        except Exception as error:
            raise self.CollectError(
                f"cannot read the fixtures file {self.path}: {error}"
            ) from error
        if isinstance(loaded_file, dict):
            for key, test_dict in loaded_file.items():
                if not isinstance(test_dict, dict):
                    continue
                number = _genesis_number(test_dict)
                if number:
                    raise self.CollectError(
                        f"{self.path}: the genesis header of {key} has the "
                        f"block number {number}; clients build the genesis "
                        "of a blockchain test at block 0"
                    )
                base_fee = _genesis_base_fee(test_dict)
                if base_fee:
                    raise self.CollectError(
                        f"{self.path}: the genesis header of {key} has the "
                        f"base fee {base_fee}; the base fee is 0 in every "
                        "block"
                    )
                for fixture_type in FIXTURE_TYPES:
                    if not fixture_type.is_format(test_dict):
                        continue
                    if not fixture_type.has_desired_fork(
                        test_dict, self.config
                    ):
                        continue
                    yield fixture_type.from_parent(  # type: ignore
                        parent=self,
                        name=key,
                        test_file=str(self.path),
                        test_key=key,
                    )
        self.clear_data_cache()
