from __future__ import annotations
from dataclasses import dataclass, field
from typing import Tuple, Dict, Optional
import pokemonMoves as Pm
import pygame
from spriteSheet import *


# --- small helpers to safely map names -> move objects (skips unknowns) ---
def _m(name: str) -> Optional[Pm.PokemonMove]:
    return Pm.MOVES.get(name)

def _moves(*names: str) -> Tuple[Pm.PokemonMove, ...]:
    out = []
    for n in names:
        mv = Pm.MOVES.get(n)
        if mv is not None:
            out.append(mv)
    return tuple(out)


@dataclass(frozen=True)
class Species:
    name: str
    types: Tuple[str, ...]
    base_hp: int
    base_atk: int
    base_def: int
    base_spa: int
    base_spd: int
    base_spe: int
    catchRate: float
    evolves_at: int | None = None
    evolves_to: str | None = None
    ability: str | None = None

    # UPDATED: level-up learnset as dict[level] = tuple(move objects)
    moves_lvl: Dict[int, Tuple[Pm.PokemonMove, ...]] = field(default_factory=dict)

    # UPDATED: TM / HM learnsets as tuples of move objects
    moves_tm: Tuple[Pm.PokemonMove, ...] = ()
    moves_hm: Tuple[Pm.PokemonMove, ...] = ()

    frontImg: Optional[pygame.Surface] = None
    backImg: Optional[pygame.Surface] = None

    def stats(self) -> dict[str, int]:
        return {
            'HP': self.base_hp,
            'Atk': self.base_atk,
            'SpA': self.base_spa,
            'Def': self.base_def,
            'SpD': self.base_spd,
            'Spe': self.base_spe,
        }

# Gen 1 (R/B/Y) learn levels used below.
POKEDEX: Dict[str, Species] = {
    # ————— Grass line —————
    "Bulbasaur": Species(
        "Bulbasaur", ("Grass","Poison"),
        45, 49, 65, 49, 65, 45,
        45.0,
        16, "Ivysaur", None,
        moves_lvl={
            1:  _moves("Tackle", "Growl"),
            7:  _moves("Leech Seed"),
            13: _moves("Vine Whip"),
            20: _moves("PoisonPowder"),
            27: _moves("Razor Leaf"),
            34: _moves("Growth"),
            41: _moves("Sleep Powder"),
            48: _moves("SolarBeam"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
            "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        frontImg=PkMnFrontByDex(1),
        backImg=PkMnBackByDex(1),
    ),
    "Ivysaur": Species(
        "Ivysaur", ("Grass","Poison"),
        60, 62, 80, 63, 65, 60,
        45.0,
        32, "Venusaur", None,
        moves_lvl={
            1:  _moves("Tackle", "Growl", "Leech Seed"),
            13: _moves("Vine Whip"),
            22: _moves("PoisonPowder"),
            30: _moves("Razor Leaf"),
            38: _moves("Growth"),
            46: _moves("Sleep Powder"),
            54: _moves("SolarBeam"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
            "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        frontImg=PkMnFrontByDex(3),
        backImg=PkMnBackByDex(3),
    ),
    "Venusaur": Species(
        "Venusaur", ("Grass","Poison"),
        80, 82, 100, 83, 100, 80,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle", "Growl", "Leech Seed"),
            13: _moves("Vine Whip"),
            22: _moves("PoisonPowder"),
            30: _moves("Razor Leaf"),
            43: _moves("Growth"),
            55: _moves("Sleep Powder"),
            65: _moves("SolarBeam"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge",
            "Hyper Beam","Mega Drain","SolarBeam","Mimic","Double Team",
            "Reflect","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        frontImg=PkMnFrontByDex(5),
        backImg=PkMnBackByDex(5),
    ),

    # ————— Fire line —————
    "Charmander": Species(
        "Charmander", ("Fire",),
        39, 52, 60, 43, 50, 65,
        45.0,
        16, "Charmeleon", None,
        moves_lvl={
            1:  _moves("Scratch", "Growl"),
            9:  _moves("Ember"),
            15: _moves("Leer"),
            22: _moves("Rage"),
            30: _moves("Slash"),
            38: _moves("Flamethrower"),
            46: _moves("Fire Spin"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge",
            "Submission","Counter","Seismic Toss","Rage","Dragon Rage",
            "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Cut","Strength"),
        frontImg=PkMnFrontByDex(7),
        backImg=PkMnBackByDex(7),
    ),
    "Charmeleon": Species(
        "Charmeleon", ("Fire",),
        58, 64, 80, 58, 65, 80,
        45.0,
        36, "Charizard", None,
        moves_lvl={
            1:  _moves("Scratch", "Growl", "Ember"),
            15: _moves("Leer"),
            24: _moves("Rage"),
            33: _moves("Slash"),
            42: _moves("Flamethrower"),
            56: _moves("Fire Spin"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge",
            "Submission","Counter","Seismic Toss","Rage","Dragon Rage",
            "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Cut","Strength"),
        frontImg=PkMnFrontByDex(9),
        backImg=PkMnBackByDex(9),
    ),
    "Charizard": Species(
        "Charizard", ("Fire","Flying"),
        78, 84, 109, 78, 85, 100,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch", "Growl", "Ember"),
            15: _moves("Leer"),
            24: _moves("Rage"),
            36: _moves("Slash"),
            46: _moves("Flamethrower"),
            55: _moves("Fire Spin"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge",
            "Hyper Beam","Submission","Counter","Seismic Toss","Rage",
            "Dragon Rage","Earthquake","Fissure","Dig","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute",
            "Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Cut","Strength","Fly"),
        frontImg=PkMnFrontByDex(11),
        backImg=PkMnBackByDex(11),
    ),

    # ————— Water line —————
    "Squirtle": Species(
        "Squirtle", ("Water",),
        44, 48, 50, 65, 64, 43,
        45.0,
        16, "Wartortle", None,
        moves_lvl={
            1:  _moves("Tackle", "Tail Whip"),
            8:  _moves("Bubble"),
            15: _moves("Water Gun"),
            22: _moves("Bite"),
            28: _moves("Withdraw"),
            35: _moves("Skull Bash"),
            42: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge",
            "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
            "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Surf","Strength"),
        frontImg=PkMnFrontByDex(13),
        backImg=PkMnBackByDex(13),
    ),
    "Wartortle": Species(
        "Wartortle", ("Water",),
        59, 63, 65, 80, 80, 58,
        45.0,
        36, "Blastoise", None,
        moves_lvl={
            1:  _moves("Tackle", "Tail Whip", "Bubble"),
            15: _moves("Water Gun"),
            24: _moves("Bite"),
            31: _moves("Withdraw"),
            39: _moves("Skull Bash"),
            47: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge",
            "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
            "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Surf","Strength"),
        frontImg=PkMnFrontByDex(15),
        backImg=PkMnBackByDex(15),
    ),
    "Blastoise": Species(
        "Blastoise", ("Water",),
        79, 83, 85, 100, 105, 78,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle", "Tail Whip", "Bubble"),
            15: _moves("Water Gun"),
            24: _moves("Bite"),
            31: _moves("Withdraw"),
            42: _moves("Skull Bash"),
            52: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge",
            "Counter","Seismic Toss","Rage","Earthquake","Fissure","Dig",
            "Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute",
            "Mega Punch","Mega Kick","Ice Beam","Blizzard","BubbleBeam","Water Gun"
        ),
        moves_hm=_moves("Surf","Strength"),
        frontImg=PkMnFrontByDex(17),
        backImg=PkMnBackByDex(17),
    ),
}

