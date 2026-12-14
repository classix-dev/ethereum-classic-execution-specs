"""Paths, constants, and the forks that the framework files define."""

from __future__ import annotations

import ast
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

FORKS_DIR = "src/ethereum/forks"
FRAMEWORK_DIR = "packages/testing/src/execution_testing/forks/forks"
UPSTREAM_TESTS_DIR = "tests/etc_upstream"
JSON_LOADER_PLUGIN = "etc_json_loader"
"""Plugin that runs ETC fixtures with the EELS block validator."""
CONFTEST = "etc_conftest"
"""Pytest fixtures that every test of the checkout gets."""

# Framework file in this repository -> upstream module that imports it.
FRAMEWORK_HOOKS = {
    "etc_forks.py": "forks.py",
    "etc_transition.py": "transition.py",
}

CHAIN_ID = 61
"""Chain identifier of Ethereum Classic, used by `fill` unless given."""

# Forks that Ethereum Classic shares with Ethereum. Every ETC fork follows
# them, so comparisons with them are already right.
SHARED_FORKS = ("Frontier", "Homestead")
# EIPs every fork after Homestead has, without a class in etc_forks.py.
INHERITED_EIPS = {2, 7}


class AssemblyError(Exception):
    """The assembly cannot be completed as described."""


@dataclass
class Problems:
    """
    The errors of an assembly that goes on past them (`--keep-going`). A
    step run in `step()` that raises an AssemblyError is recorded, and the
    assembly goes on with the next step. Without a `Problems`, the first
    error stops the assembly.
    """

    messages: list[str] = field(default_factory=list)

    @contextmanager
    def step(self) -> Iterator[None]:
        """Run a step, recording its AssemblyError."""
        try:
            yield
        except AssemblyError as error:
            self.messages.append(str(error))


@contextmanager
def step(problems: Problems | None) -> Iterator[None]:
    """
    Run a step: its AssemblyError is recorded in `problems`, or raised
    when there is none.
    """
    if problems is None:
        yield
    else:
        with problems.step():
            yield


@dataclass(frozen=True)
class Layout:
    """
    Where this repository (`root`) and the EELS checkout (`eels`) are, and
    what they say about forks. Tests give it temporary directories.
    """

    root: Path
    eels: Path

    @classmethod
    def default(cls) -> Layout:
        """The repository this tool is in, and its `.eels/`."""
        root = Path(__file__).resolve().parent.parent.parent
        return cls(root, root / ".eels")

    @property
    def manifest(self) -> Path:
        """The record of what the last assembly placed."""
        return self.eels / ".etc-assembly.json"

    def ethereum_fork_names(self) -> set[str]:
        """Names of the Ethereum forks after Homestead of the framework."""
        tree = ast.parse((self.eels / FRAMEWORK_DIR / "forks.py").read_text())
        names = {
            node.name for node in tree.body if isinstance(node, ast.ClassDef)
        }
        return names - set(SHARED_FORKS)

    def etc_fork_classes(self) -> list[str]:
        """The fork classes defined in `framework/etc_forks.py`, in order."""
        tree = ast.parse(
            (self.root / "framework" / "etc_forks.py").read_text()
        )
        return [
            node.name for node in tree.body if isinstance(node, ast.ClassDef)
        ]

    def etc_forks(self) -> list[str]:
        """The forks of Ethereum Classic in order, shared forks first."""
        return [*SHARED_FORKS, *self.etc_fork_classes()]

    def is_etc_fork(self, name: str) -> bool:
        """
        Whether a fork name in the data is a fork of Ethereum Classic:
        Frontier or Homestead, which it shares with Ethereum, or a fork
        class defined in `framework/etc_forks.py`.
        """
        return name in SHARED_FORKS or name in self.etc_fork_classes()

    def etc_fork_eips(self) -> set[int]:
        """EIPs that at least one ETC fork has, from the framework classes."""
        tree = ast.parse(
            (self.root / "framework" / "etc_forks.py").read_text()
        )
        found = {
            int(node.attr[3:])
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "eips"
            and node.attr.startswith("EIP")
            and node.attr[3:].isdigit()
        }
        return found | INHERITED_EIPS

    def has_eip_class(self, eip: int) -> bool:
        """Whether the framework of the checkout has a class for an EIP."""
        eips = self.eels / FRAMEWORK_DIR / "eips"
        return bool(list(eips.rglob(f"eip_{eip}.py")))


DEFAULT = Layout.default()
