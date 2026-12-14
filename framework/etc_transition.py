"""
Ethereum Classic transition fork definitions for the EELS test framework.

Assembly places this file next to `transition.py` in the framework and
appends `from .etc_transition import *` to it, so the framework collects
these classes like its own transition forks.

Each transition activates a fork at block 5, as the block-number
transitions of the framework do. The framework has no transition from
Frontier to Homestead, which Ethereum Classic also went through, so it is
defined here, with the name the `ethereum/tests` fixtures gave it.
"""

from ..transition_base_fork import TransitionBaseClass, transition_fork
from .etc_forks import (
    Agharta,
    Atlantis,
    DefuseDifficultyBomb,
    DieHard,
    GasReprice,
    Gotham,
    Magneto,
    Mystique,
    Phoenix,
    Spiral,
    Thanos,
    Wasp,
)
from .forks import Frontier, Homestead

__all__ = [
    "FrontierToHomesteadAt5",
    "HomesteadToGasRepriceAt5",
    "GasRepriceToDieHardAt5",
    "DieHardToGothamAt5",
    "GothamToDefuseDifficultyBombAt5",
    "DefuseDifficultyBombToAtlantisAt5",
    "AtlantisToAghartaAt5",
    "AghartaToPhoenixAt5",
    "PhoenixToThanosAt5",
    "ThanosToMagnetoAt5",
    "MagnetoToMystiqueAt5",
    "MystiqueToSpiralAt5",
    "SpiralToWaspAt5",
]


@transition_fork(to_fork=Homestead, from_fork=Frontier, at_block=5)
class FrontierToHomesteadAt5(TransitionBaseClass):
    """Frontier to Homestead transition at block 5."""

    pass


@transition_fork(to_fork=GasReprice, from_fork=Homestead, at_block=5)
class HomesteadToGasRepriceAt5(TransitionBaseClass):
    """Homestead to Gas Reprice transition at block 5."""

    pass


@transition_fork(to_fork=DieHard, from_fork=GasReprice, at_block=5)
class GasRepriceToDieHardAt5(TransitionBaseClass):
    """Gas Reprice to Die Hard transition at block 5."""

    pass


@transition_fork(to_fork=Gotham, from_fork=DieHard, at_block=5)
class DieHardToGothamAt5(TransitionBaseClass):
    """Die Hard to Gotham transition at block 5."""

    pass


@transition_fork(to_fork=DefuseDifficultyBomb, from_fork=Gotham, at_block=5)
class GothamToDefuseDifficultyBombAt5(TransitionBaseClass):
    """Gotham to Defuse Difficulty Bomb transition at block 5."""

    pass


@transition_fork(to_fork=Atlantis, from_fork=DefuseDifficultyBomb, at_block=5)
class DefuseDifficultyBombToAtlantisAt5(TransitionBaseClass):
    """Defuse Difficulty Bomb to Atlantis transition at block 5."""

    pass


@transition_fork(to_fork=Agharta, from_fork=Atlantis, at_block=5)
class AtlantisToAghartaAt5(TransitionBaseClass):
    """Atlantis to Agharta transition at block 5."""

    pass


@transition_fork(to_fork=Phoenix, from_fork=Agharta, at_block=5)
class AghartaToPhoenixAt5(TransitionBaseClass):
    """Agharta to Phoenix transition at block 5."""

    pass


@transition_fork(to_fork=Thanos, from_fork=Phoenix, at_block=5)
class PhoenixToThanosAt5(TransitionBaseClass):
    """Phoenix to Thanos transition at block 5."""

    pass


@transition_fork(to_fork=Magneto, from_fork=Thanos, at_block=5)
class ThanosToMagnetoAt5(TransitionBaseClass):
    """Thanos to Magneto transition at block 5."""

    pass


@transition_fork(to_fork=Mystique, from_fork=Magneto, at_block=5)
class MagnetoToMystiqueAt5(TransitionBaseClass):
    """Magneto to Mystique transition at block 5."""

    pass


@transition_fork(to_fork=Spiral, from_fork=Mystique, at_block=5)
class MystiqueToSpiralAt5(TransitionBaseClass):
    """Mystique to Spiral transition at block 5."""

    pass


@transition_fork(to_fork=Wasp, from_fork=Spiral, at_block=5)
class SpiralToWaspAt5(TransitionBaseClass):
    """Spiral to Wasp transition at block 5."""

    pass
