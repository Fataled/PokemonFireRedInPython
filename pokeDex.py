from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Dict
import pokemonMoves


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
    moves_level: Tuple[str, ...] = ()
    moves_tm: Tuple[str, ...] = ()
    moves_hm: Tuple[str, ...] = ()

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
    # ————— Grass line —————
    "Bulbasaur": Species(
        "Bulbasaur", ("Grass","Poison"),
        45, 49, 65, 49, 65, 45,
        16, "Ivysaur", None,
        # level-up
        ("Growl","Tackle","Leech Seed","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        # TMs
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
         "Rest","Substitute"),
        # HMs (R/B)
        ("Cut",)
    ),
    "Ivysaur": Species(
        "Ivysaur", ("Grass","Poison"),
        60, 62, 80, 63, 65, 60,
        32, "Venusaur", None,
        ("Growl","Leech Seed","Tackle","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
         "Rest","Substitute"),
        ("Cut",)
    ),
    "Venusaur": Species(
        "Venusaur", ("Grass","Poison"),
        80, 82, 100, 83, 100, 80,
        None, None, None,
        ("Growl","Leech Seed","Tackle","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Hyper Beam","Mega Drain","SolarBeam","Mimic","Double Team",
         "Reflect","Bide","Rest","Substitute"),
        ("Cut",)
    ),

    # ————— Fire line —————
    "Charmander": Species(
        "Charmander", ("Fire",),
        39, 52, 60, 43, 50, 65,
        16, "Charmeleon", None,
        ("Growl","Scratch","Ember","Leer","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Submission","Counter","Seismic Toss","Rage","Dragon Rage",
         "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
         "Skull Bash","Rest","Substitute"),
        ("Cut","Strength")  # (Yellow also allows Fly, but not in R/B)
    ),
    "Charmeleon": Species(
        "Charmeleon", ("Fire",),
        58, 64, 80, 58, 65, 80,
        36, "Charizard", None,
        ("Ember","Growl","Scratch","Leer","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Submission","Counter","Seismic Toss","Rage","Dragon Rage",
         "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
         "Skull Bash","Rest","Substitute"),
        ("Cut","Strength")  # (Yellow: still no Fly until Charizard)
    ),
    "Charizard": Species(
        "Charizard", ("Fire","Flying"),
        78, 84, 109, 78, 85, 100,
        None, None, None,
        ("Ember","Growl","Leer","Scratch","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Hyper Beam","Submission","Counter","Seismic Toss","Rage",
         "Dragon Rage","Earthquake","Fissure","Dig","Mimic","Double Team",
         "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"),
        ("Cut","Strength")  # (Yellow ALSO: "Fly")
    ),

    # ————— Water line —————
    "Squirtle": Species(
        "Squirtle", ("Water",),
        44, 48, 50, 65, 64, 43,
        16, "Wartortle", None,
        ("Tackle","Tail Whip","Bubble","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
         "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
         "Skull Bash","Rest","Substitute"),
        ("Surf","Strength")
    ),
    "Wartortle": Species(
        "Wartortle", ("Water",),
        59, 63, 65, 80, 80, 58,
        36, "Blastoise", None,
        ("Bubble","Tackle","Tail Whip","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
         "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
         "Skull Bash","Rest","Substitute"),
        ("Surf","Strength")
    ),
    "Blastoise": Species(
        "Blastoise", ("Water",),
        79, 83, 85, 100, 105, 78,
        None, None, None,
        ("Bubble","Tackle","Tail Whip","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "Counter","Seismic Toss","Rage","Earthquake","Fissure","Dig",
         "Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        ("Surf","Strength")
    ),
}