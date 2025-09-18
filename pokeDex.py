from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Dict


@dataclass(frozen=True)
class Species:
    name: str
    types: Tuple[str, ...]
    base_hp: int
    base_atk: int
    base_def: int
    base_spa: int
    base_spd: int
    base_speed: int
    evolves_at: int | None = None
    evolves_to: str | None = None
    ability: str | None = None

    def stats(self) -> dict[str, int]:
        return {
            'HP': self.base_hp,
            'Atk': self.base_atk,
            'SpA': self.base_spa,
            'Def': self.base_def,
            'SpD': self.base_spd,
            'Speed': self.base_speed,
        }

POKEDEX: Dict[str, Species] = {
    "Bulbasaur": Species("Bulbasaur", ("Grass","Poison"), 45, 49, 65, 49, 65, 45, 16, "Ivysaur", None),
    "Ivysaur":   Species("Ivysaur",   ("Grass","Poison"), 60, 62, 80, 63, 65, 60, 32, "Venusaur", None),
    "Venusaur":  Species("Venusaur",  ("Grass","Poison"), 80, 82, 100, 83, 100, 80, None, None, None),

    "Charmander": Species("Charmander", ("Fire",), 39, 52, 60, 43, 50, 65, 16, "Charmeleon", None),
    "Charmeleon": Species("Charmeleon", ("Fire",), 58, 64, 80, 58, 65, 80, 36, "Charizard", None),
    "Charizard":  Species("Charizard",  ("Fire","Flying"), 78, 84, 109, 78, 85, 100, None),

    "Squirtle":  Species("Squirtle",  ("Water",), 44, 48, 50, 65, 64, 43, 16, "Wartortle", None),
    "Wartortle": Species("Wartortle", ("Water",), 59, 63, 65, 80, 80, 58, 36, "Blastoise", None),
    "Blastoise": Species("Blastoise", ("Water",), 79, 83, 85, 100, 105, 78, None),
}

