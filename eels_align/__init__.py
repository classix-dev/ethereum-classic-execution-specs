"""
Alignment between EELS and the Ethereum Classic execution specifications.

An Ethereum Classic fork package is not stored: it is built from an EELS
checkout and a recipe. A recipe names an EELS fork as the base and lists
changes, each tied to an EIP or ECIP and made of declarative steps. See
`recipe` for the file format, `steps` for the steps, `locate` for the
addresses that steps use, `lock` for the lock of a recipe and `drift` for
the report of what changes between two EELS commits. Code that Ethereum
Classic does not share with Ethereum lives in Python modules of this
repository, which steps name.

The library reads the EELS checkout and never writes to it. It needs
Python 3.11 and ruff, and is run in the environment of the checkout:

    cd .eels
    PYTHONPATH=.. uv run python -m eels_align build \
        ../recipes/spiral/spec.toml --out <directory>
"""

from .build import Build, build_package
from .eels import Eels
from .errors import AlignError
from .recipe import Change, Recipe, explain, load

__all__ = [
    "AlignError",
    "Build",
    "Change",
    "Eels",
    "Recipe",
    "build_package",
    "explain",
    "load",
]
