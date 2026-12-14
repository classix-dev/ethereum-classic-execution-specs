"""
The documentation of each fork agrees with its definitions.

A fork is described in two places that EELS also keeps apart: the
`__init__.py` of its package (`recipes/<package>/__init__.py`), whose
docstring lists the EIPs the fork adopts and whose `FORK_CRITERIA` holds its
activation block, and its class in the test framework
(`framework/etc_forks.py`), which enables EIPs and names the block. These
tests keep them in step:

- every EIP the class enables over the previous fork is listed in the
  "Changes" of the docstring;
- every EIP of the "Changes" that has a class in the framework is enabled
  by that fork, not by an earlier or a later one;
- the block in the docstring of the class is the block of `FORK_CRITERIA`,
  and a fork whose `FORK_CRITERIA` is `Unscheduled` is described as not
  scheduled, with no block.

The framework has no class for some EIPs (such as EIP-100 or EIP-3651),
so the docstring may list more EIPs than the class enables.
"""

import re
from importlib import import_module
from typing import List, Set, Tuple, Type

import pytest
from execution_testing.forks.base_fork import BaseFork
from execution_testing.forks.forks import eips, etc_forks
from execution_testing.forks.forks.forks import Homestead

from ethereum.fork_criteria import Unscheduled

FRAMEWORK_EIPS: Set[int] = {
    int(name[3:]) for name in dir(eips) if re.fullmatch(r"EIP\d+", name)
}


def package_of(fork: Type[BaseFork]) -> str:
    """Return the package of a fork class, e.g. "die_hard"."""
    return re.sub(r"(?<!^)(?=[A-Z])", "_", fork.__name__).lower()


def forks() -> List[Tuple[Type[BaseFork], Type[BaseFork]]]:
    """Return each Ethereum Classic fork with the fork it follows."""
    classes = [getattr(etc_forks, name) for name in etc_forks.__all__]
    return list(zip(classes, [Homestead, *classes], strict=False))


def listed_eips(package: str) -> Set[int]:
    """Return the EIPs listed in the "Changes" of a package docstring."""
    doc = import_module(f"ethereum.forks.{package}").__doc__ or ""
    section = re.search(r"### Changes\n(.*?)(?=\n### |\Z)", doc, re.S)
    if section is None:
        return set()
    return {int(n) for n in re.findall(r"\[EIP-(\d+)", section.group(1))}


@pytest.mark.parametrize(
    "fork,previous", forks(), ids=lambda fork: fork.__name__
)
def test_changes_match_enabled_eips(
    fork: Type[BaseFork], previous: Type[BaseFork]
) -> None:
    """The EIPs of the docstring are those the fork class enables."""
    new = fork._enabled_eips - previous._enabled_eips
    listed = listed_eips(package_of(fork))
    assert not new - listed, (
        f"{fork.__name__} enables EIPs its docstring does not list: "
        f"{sorted(new - listed)}"
    )
    assert not (listed & FRAMEWORK_EIPS) - new, (
        f"the docstring of {package_of(fork)} lists EIPs that "
        f"{fork.__name__} does not enable: "
        f"{sorted((listed & FRAMEWORK_EIPS) - new)}"
    )


@pytest.mark.parametrize(
    "fork,previous", forks(), ids=lambda fork: fork.__name__
)
def test_block_matches_fork_criteria(
    fork: Type[BaseFork], previous: Type[BaseFork]
) -> None:
    """The block named by the fork class is that of `FORK_CRITERIA`."""
    del previous
    match = re.search(r"block ([\d,]+)", fork.__doc__ or "")
    criteria = import_module(f"ethereum.forks.{package_of(fork)}")
    if isinstance(criteria.FORK_CRITERIA, Unscheduled):
        assert match is None, f"{fork.__name__} names a block"
        assert "not scheduled" in (fork.__doc__ or ""), (
            f"{fork.__name__} does not say that it is not scheduled"
        )
        assert not fork.is_deployed(), f"{fork.__name__} is deployed"
        return
    assert match, f"{fork.__name__} does not name its block"
    block = int(match.group(1).replace(",", ""))
    assert int(criteria.FORK_CRITERIA.block_number) == block
