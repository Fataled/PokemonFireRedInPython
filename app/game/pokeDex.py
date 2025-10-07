# ---- imports / helpers ----
import pygame
from dataclasses import dataclass, field
from typing import Tuple, Dict, Optional
from app.spriteRelated.spriteSheet import PkMnFrontByDex, PkMnBackByDex

# Import the dict as PMOVES (for lookups) AND the class for type hints
from .pokemonMoves import MOVES as PMOVES, PokemonMove
# --- ENTIRE CLASS DESCRIPTION HERE ---
# This is the pokedex it contains all the base data off all the original 151 pokemon
# Describes all th base stats pokedex number, sprites for both regular and shiny and possible moves it can learn
# uses m as an helper to get type hints (easier for me to remember order)

def _m(name: str) -> Optional[PokemonMove]:
    # PMOVES is an _AliasDict; use .get directly (no nested MOVES)
    return PMOVES.get(name)

def _moves(*names: str):
    # Compact helper that filters out missing names safely
    return tuple(m for n in names if (m := PMOVES.get(n)) is not None)

def dex_sprites(dex: int):
    """Returns (front, back, shinyFront, shinyBack) using dex and dex+1."""
    return (
        PkMnFrontByDex(dex),
        PkMnBackByDex(dex),
        PkMnFrontByDex(dex + 1),
        PkMnBackByDex(dex + 1),
    )

def sprite_kwargs(dex: int):
    f, b, sf, sb = dex_sprites(dex)
    return dict(frontImg=f, backImg=b, shinyFront=sf, shinyBack=sb)

# ---- dataclass ----
@dataclass(frozen=True)
class Species:
    dex: int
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

    moves_lvl: Dict[int, Tuple[PokemonMove, ...]] = field(default_factory=dict)
    moves_tm: Tuple[PokemonMove, ...] = ()
    moves_hm: Tuple[PokemonMove, ...] = ()

    frontImg: Optional[pygame.Surface] = None
    backImg: Optional[pygame.Surface] = None
    shinyFront: Optional[pygame.Surface] = None
    shinyBack: Optional[pygame.Surface] = None

    def stats(self) -> dict[str, int]:
        return {
            'HP': self.base_hp,
            'Atk': self.base_atk,
            'SpA': self.base_spa,
            'Def': self.base_def,
            'SpD': self.base_spd,
            'Spe': self.base_spe,
        }

# ---- species helper (keeps your class unchanged) ----
def S(
    dex: int,
    name: str,
    types: Tuple[str, ...],
    hp: int, atk: int, defe: int, spa: int, spd: int, spe: int,
    catch: float,
    evolves_at: Optional[int] = None,
    evolves_to: Optional[str] = None,
    ability: Optional[str] = None,
    moves_lvl: Optional[Dict[int, Tuple[PokemonMove, ...]]] = None,
    moves_tm: Tuple[PokemonMove, ...] = (),
    moves_hm: Tuple[PokemonMove, ...] = ()
) -> Species:
    return Species(
        dex, name, types, hp, atk, defe, spa, spd, spe, catch,
        evolves_at=evolves_at, evolves_to=evolves_to, ability=ability,
        moves_lvl=moves_lvl or {},
        moves_tm=moves_tm,
        moves_hm=moves_hm,
        **sprite_kwargs(dex)
    )

# ---- POKEDEX (Bulbasaur/Charmander/Squirtle lines) ----
# =========================
# POKEDEX (#001 – #051)
# =========================
POKEDEX: Dict[str, Species] = {
    # 001 Bulbasaur
    "Bulbasaur": S(1, "Bulbasaur", ("Grass","Poison"),
        45, 49, 49, 65, 65, 45, 45.0,
        evolves_at=16, evolves_to="Ivysaur",
        moves_lvl={
            1:  _moves("Tackle","Growl"),
            7:  _moves("Leech Seed"),
            13: _moves("Vine Whip"),
            20: _moves("Poison Powder"),
            27: _moves("Razor Leaf"),
            34: _moves("Growth"),
            41: _moves("Sleep Powder"),
            48: _moves("SolarBeam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain",
                        "SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 002 Ivysaur
    "Ivysaur": S(3, "Ivysaur", ("Grass","Poison"),
        60, 62, 63, 80, 80, 60, 45.0,
        evolves_at=32, evolves_to="Venusaur",
        moves_lvl={
            1:  _moves("Tackle","Growl","Leech Seed"),
            13: _moves("Vine Whip"),
            22: _moves("Poison Powder"),
            30: _moves("Razor Leaf"),
            38: _moves("Growth"),
            46: _moves("Sleep Powder"),
            54: _moves("SolarBeam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain",
                        "SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 003 Venusaur
    "Venusaur": S(5, "Venusaur", ("Grass","Poison"),
        80, 82, 83, 100, 100, 80, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Growl","Leech Seed","Vine Whip"),
            22: _moves("Poison Powder"),
            32: _moves("Razor Leaf"),
            43: _moves("Growth"),
            55: _moves("Sleep Powder"),
            65: _moves("SolarBeam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain",
                        "SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 004 Charmander
    "Charmander": S(7, "Charmander", ("Fire",),
        39, 52, 43, 60, 50, 65, 45.0,
        evolves_at=16, evolves_to="Charmeleon",
        moves_lvl={
            1:  _moves("Scratch","Growl"),
            7:  _moves("Ember"),
            13: _moves("Smokescreen"),
            19: _moves("Rage"),
            25: _moves("Slash"),
            31: _moves("Flamethrower"),
            37: _moves("Fire Spin"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Counter","Seismic Toss","Rage","Dragon Rage","Dig","Mimic","Double Team",
                        "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 005 Charmeleon
    "Charmeleon": S(9, "Charmeleon", ("Fire",),
        58, 64, 58, 80, 65, 80, 45.0,
        evolves_at=36, evolves_to="Charizard",
        moves_lvl={
            1:  _moves("Scratch","Growl","Ember"),
            13: _moves("Smokescreen"),
            20: _moves("Rage"),
            27: _moves("Slash"),
            34: _moves("Flamethrower"),
            41: _moves("Fire Spin"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Counter","Seismic Toss","Rage","Dragon Rage","Dig","Mimic","Double Team",
                        "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 006 Charizard
    "Charizard": S(11, "Charizard", ("Fire","Flying"),
        78, 84, 78, 109, 85, 100, 45.0,
        moves_lvl={
            1:  _moves("Scratch","Growl","Ember","Rage"),
            27: _moves("Slash"),
            36: _moves("Wing Attack"),
            46: _moves("Flamethrower"),
            55: _moves("Fire Spin"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Hyper Beam","Counter","Seismic Toss","Rage","Dragon Rage","Earthquake","Dig",
                        "Mimic","Double Team","Reflect","Bide","Fire Blast","Swift","Skull Bash",
                        "Rest","Substitute"),
        moves_hm=_moves("Cut","Fly","Strength")
    ),

    # 007 Squirtle
    "Squirtle": S(13, "Squirtle", ("Water",),
        44, 48, 65, 50, 64, 43, 45.0,
        evolves_at=16, evolves_to="Wartortle",
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            7:  _moves("Bubble"),
            13: _moves("Water Gun"),
            19: _moves("Withdraw"),
            25: _moves("Bite"),
            31: _moves("Skull Bash"),
            37: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Counter","Seismic Toss","Rage",
                        "Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 008 Wartortle
    "Wartortle": S(15, "Wartortle", ("Water",),
        59, 63, 80, 65, 80, 58, 45.0,
        evolves_at=36, evolves_to="Blastoise",
        moves_lvl={
            1:  _moves("Tackle","Tail Whip","Bubble"),
            13: _moves("Water Gun"),
            20: _moves("Withdraw"),
            27: _moves("Bite"),
            34: _moves("Skull Bash"),
            42: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Counter","Seismic Toss","Rage",
                        "Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 009 Blastoise
    "Blastoise": S(17, "Blastoise", ("Water",),
        79, 83, 100, 85, 105, 78, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip","Bubble","Water Gun"),
            20: _moves("Withdraw"),
            28: _moves("Bite"),
            35: _moves("Skull Bash"),
            52: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Counter","Seismic Toss","Rage",
                        "Earthquake","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 010 Caterpie
    "Caterpie": S(19, "Caterpie", ("Bug",),
        45, 30, 35, 20, 20, 45, 255.0,
        evolves_at=7, evolves_to="Metapod",
        moves_lvl={ 1: _moves("Tackle","String Shot") }
    ),

    # 011 Metapod
    "Metapod": S(21, "Metapod", ("Bug",),
        50, 20, 55, 25, 25, 30, 120.0,
        evolves_at=10, evolves_to="Butterfree",
        moves_lvl={ 1: _moves("Harden") }
    ),

    # 012 Butterfree
    "Butterfree": S(23, "Butterfree", ("Bug","Flying"),
        60, 45, 50, 90, 80, 70, 45.0,
        moves_lvl={
            1:  _moves("Confusion"),
            12: _moves("Poison Powder"),
            13: _moves("Stun Spore"),
            14: _moves("Sleep Powder"),
            28: _moves("Psybeam"),
        },
        moves_tm=_moves("Mega Drain","SolarBeam","Toxic","Rage","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 013 Weedle
    "Weedle": S(25, "Weedle", ("Bug","Poison"),
        40, 35, 30, 20, 20, 50, 255.0,
        evolves_at=7, evolves_to="Kakuna",
        moves_lvl={ 1: _moves("Poison Sting","String Shot") }
    ),

    # 014 Kakuna
    "Kakuna": S(27, "Kakuna", ("Bug","Poison"),
        45, 25, 50, 25, 25, 35, 120.0,
        evolves_at=10, evolves_to="Beedrill",
        moves_lvl={ 1: _moves("Harden") }
    ),

    # 015 Beedrill
    "Beedrill": S(29, "Beedrill", ("Bug","Poison"),
        65, 90, 40, 45, 80, 75, 45.0,
        moves_lvl={
            1:  _moves("Fury Attack"),
            12: _moves("Focus Energy"),
            16: _moves("Twineedle"),
            20: _moves("Rage"),
            30: _moves("Pin Missile"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Rest","Substitute")
    ),

    # 016 Pidgey
    "Pidgey": S(31, "Pidgey", ("Normal","Flying"),
        40, 45, 40, 35, 35, 56, 255.0,
        evolves_at=18, evolves_to="Pidgeotto",
        moves_lvl={
            1:  _moves("Gust"),
            5:  _moves("Sand Attack"),
            12: _moves("Quick Attack"),
            19: _moves("Whirlwind"),
            28: _moves("Wing Attack"),
            36: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 017 Pidgeotto
    "Pidgeotto": S(33, "Pidgeotto", ("Normal","Flying"),
        63, 60, 55, 50, 50, 71, 120.0,
        evolves_at=36, evolves_to="Pidgeot",
        moves_lvl={
            1:  _moves("Gust","Sand Attack","Quick Attack"),
            20: _moves("Whirlwind"),
            31: _moves("Wing Attack"),
            40: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 018 Pidgeot
    "Pidgeot": S(35, "Pidgeot", ("Normal","Flying"),
        83, 80, 75, 70, 70, 101, 45.0,
        moves_lvl={
            1:  _moves("Gust","Sand Attack","Quick Attack","Whirlwind"),
            31: _moves("Wing Attack"),
            44: _moves("Agility"),
            54: _moves("Sky Attack"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 019 Rattata
    "Rattata": S(37, "Rattata", ("Normal",),
        30, 56, 35, 25, 35, 72, 255.0,
        evolves_at=20, evolves_to="Raticate",
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            7:  _moves("Quick Attack"),
            14: _moves("Focus Energy"),
            22: _moves("Hyper Fang"),
            30: _moves("Super Fang"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 020 Raticate
    "Raticate": S(39, "Raticate", ("Normal",),
        55, 81, 60, 50, 70, 97, 127.0,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip","Quick Attack","Hyper Fang"),
            27: _moves("Focus Energy"),
            34: _moves("Super Fang"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 021 Spearow
    "Spearow": S(41, "Spearow", ("Normal","Flying"),
        40, 60, 30, 31, 31, 70, 255.0,
        evolves_at=20, evolves_to="Fearow",
        moves_lvl={
            1:  _moves("Peck","Growl"),
            9:  _moves("Fury Attack"),
            15: _moves("Mirror Move"),
            25: _moves("Drill Peck"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 022 Fearow
    "Fearow": S(43, "Fearow", ("Normal","Flying"),
        65, 90, 65, 61, 61, 100, 90.0,
        moves_lvl={
            1:  _moves("Peck","Growl","Fury Attack"),
            15: _moves("Mirror Move"),
            34: _moves("Drill Peck"),
            43: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 023 Ekans
    "Ekans": S(45, "Ekans", ("Poison",),
        35, 60, 44, 40, 54, 55, 255.0,
        evolves_at=22, evolves_to="Arbok",
        moves_lvl={
            1:  _moves("Wrap","Leer"),
            10: _moves("Poison Sting"),
            17: _moves("Bite"),
            24: _moves("Glare"),
            31: _moves("Screech"),
            38: _moves("Acid"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain","Earthquake","Dig",
                        "Mimic","Double Team","Bide","Skull Bash","Rest","Substitute")
    ),

    # 024 Arbok
    "Arbok": S(47, "Arbok", ("Poison",),
        60, 95, 69, 65, 79, 80, 90.0,
        moves_lvl={
            1:  _moves("Wrap","Leer","Poison Sting","Bite"),
            24: _moves("Glare"),
            36: _moves("Screech"),
            47: _moves("Acid"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain","Earthquake","Dig",
                        "Mimic","Double Team","Bide","Skull Bash","Rest","Substitute")
    ),

    # 025 Pikachu
    "Pikachu": S(49, "Pikachu", ("Electric",),
        35, 55, 40, 50, 50, 90, 190.0,
        evolves_to="Raichu",
        moves_lvl={
            1:  _moves("Thunder Shock","Growl"),
            8:  _moves("Thunder Wave"),
            16: _moves("Quick Attack"),
            26: _moves("Swift"),
            33: _moves("Agility"),
            43: _moves("Thunder"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 026 Raichu
    "Raichu": S(51, "Raichu", ("Electric",),
        60, 90, 55, 90, 80, 110, 75.0,
        moves_lvl={
            1: _moves("Thunder Shock","Growl","Thunder Wave","Quick Attack"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 027 Sandshrew
    "Sandshrew": S(53, "Sandshrew", ("Ground",),
        50, 75, 85, 20, 30, 40, 255.0,
        evolves_at=22, evolves_to="Sandslash",
        moves_lvl={
            1:  _moves("Scratch","Sand Attack"),
            10: _moves("Slash"),
            17: _moves("Poison Sting"),
            24: _moves("Swift"),
            31: _moves("Fury Swipes"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 028 Sandslash
    "Sandslash": S(55, "Sandslash", ("Ground",),
        75, 100, 110, 45, 55, 65, 90.0,
        moves_lvl={
            1:  _moves("Scratch","Sand Attack","Slash"),
            24: _moves("Swift"),
            33: _moves("Fury Swipes"),
            42: _moves("Earthquake"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 029 Nidoran♀
    "Nidoran♀": S(57, "Nidoran♀", ("Poison",),
        55, 47, 52, 40, 40, 41, 235.0,
        evolves_at=16, evolves_to="Nidorina",
        moves_lvl={
            1:  _moves("Growl","Tackle"),
            8:  _moves("Scratch"),
            14: _moves("Poison Sting"),
            21: _moves("Tail Whip"),
            29: _moves("Bite"),
            36: _moves("Fury Swipes"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage",
                        "BubbleBeam","Water Gun","Ice Beam","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 030 Nidorina
    "Nidorina": S(59, "Nidorina", ("Poison",),
        70, 62, 67, 55, 55, 56, 120.0,
        evolves_to="Nidoqueen",
        moves_lvl={
            1:  _moves("Growl","Tackle","Scratch","Poison Sting"),
            23: _moves("Tail Whip"),
            32: _moves("Bite"),
            41: _moves("Fury Swipes"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage",
                        "BubbleBeam","Water Gun","Ice Beam","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 031 Nidoqueen
    "Nidoqueen": S(61, "Nidoqueen", ("Poison","Ground"),
        90, 92, 87, 75, 85, 76, 45.0,
        moves_lvl={
            1: _moves("Scratch","Tail Whip","Poison Sting","Bite"),
            23: _moves("Body Slam"),
            35: _moves("Earthquake"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 032 Nidoran♂
    "Nidoran♂": S(63, "Nidoran♂", ("Poison",),
        46, 57, 40, 40, 40, 50, 235.0,
        evolves_at=16, evolves_to="Nidorino",
        moves_lvl={
            1:  _moves("Leer","Tackle"),
            8:  _moves("Horn Attack"),
            14: _moves("Poison Sting"),
            21: _moves("Focus Energy"),
            29: _moves("Double Kick"),
            36: _moves("Fury Attack"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage",
                        "BubbleBeam","Water Gun","Ice Beam","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 033 Nidorino
    "Nidorino": S(65, "Nidorino", ("Poison",),
        61, 72, 57, 55, 55, 65, 120.0,
        evolves_to="Nidoking",
        moves_lvl={
            1:  _moves("Leer","Tackle","Horn Attack","Poison Sting"),
            23: _moves("Focus Energy"),
            32: _moves("Double Kick"),
            41: _moves("Fury Attack"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Thunder","Thunderbolt","Rage",
                        "BubbleBeam","Water Gun","Ice Beam","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 034 Nidoking
    "Nidoking": S(67, "Nidoking", ("Poison","Ground"),
        81, 102, 77, 85, 75, 85, 45.0,
        moves_lvl={
            1: _moves("Leer","Tackle","Horn Attack","Poison Sting"),
            23: _moves("Thrash"),
            35: _moves("Earthquake"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 035 Clefairy
    "Clefairy": S(69, "Clefairy", ("Normal",),
        70, 45, 48, 60, 65, 35, 150.0,
        evolves_to="Clefable",
        moves_lvl={
            1:  _moves("Pound","Growl"),
            13: _moves("Sing"),
            18: _moves("Double Slap"),
            24: _moves("Minimize"),
            31: _moves("Metronome"),
            39: _moves("Defense Curl"),
            48: _moves("Light Screen"),
            58: _moves("Tri Attack"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Metronome","Fire Blast",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash","Strength")
    ),

    # 036 Clefable
    "Clefable": S(71, "Clefable", ("Normal",),
        95, 70, 73, 85, 90, 60, 25.0,
        moves_lvl={ 1: _moves("Pound","Growl","Sing","Double Slap") },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Metronome","Fire Blast",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash","Strength")
    ),

    # 037 Vulpix
    "Vulpix": S(73, "Vulpix", ("Fire",),
        38, 41, 40, 50, 65, 65, 190.0,
        evolves_to="Ninetales",
        moves_lvl={
            1:  _moves("Ember","Tail Whip"),
            9:  _moves("Quick Attack"),
            16: _moves("Roar"),
            24: _moves("Confuse Ray"),
            31: _moves("Flamethrower"),
            37: _moves("Fire Spin"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 038 Ninetales
    "Ninetales": S(75, "Ninetales", ("Fire",),
        73, 76, 75, 81, 100, 100, 75.0,
        moves_lvl={ 1: _moves("Ember","Quick Attack","Roar","Confuse Ray") },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 039 Jigglypuff
    "Jigglypuff": S(77, "Jigglypuff", ("Normal",),
        115, 45, 20, 45, 25, 20, 170.0,
        evolves_to="Wigglytuff",
        moves_lvl={
            1:  _moves("Sing","Pound"),
            9:  _moves("Disable"),
            14: _moves("Defense Curl"),
            24: _moves("Double Slap"),
            34: _moves("Body Slam"),
            39: _moves("Rest"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Fire Blast","Skull Bash",
                        "Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength","Flash")
    ),

    # 040 Wigglytuff
    "Wigglytuff": S(79, "Wigglytuff", ("Normal",),
        140, 70, 45, 75, 50, 45, 50.0,
        moves_lvl={ 1: _moves("Sing","Pound","Disable","Defense Curl") },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Fire Blast","Skull Bash",
                        "Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength","Flash")
    ),

    # 041 Zubat
    "Zubat": S(81, "Zubat", ("Poison","Flying"),
        40, 45, 35, 30, 40, 55, 255.0,
        evolves_at=22, evolves_to="Golbat",
        moves_lvl={
            1:  _moves("Leech Life","Supersonic"),
            10: _moves("Bite"),
            21: _moves("Wing Attack"),
            32: _moves("Haze"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Rest","Substitute")
    ),

    # 042 Golbat
    "Golbat": S(83, "Golbat", ("Poison","Flying"),
        75, 80, 70, 65, 75, 90, 90.0,
        moves_lvl={
            1:  _moves("Leech Life","Supersonic","Bite"),
            21: _moves("Wing Attack"),
            32: _moves("Haze"),
            43: _moves("Confuse Ray"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Rest","Substitute")
    ),

    # 043 Oddish
    "Oddish": S(85, "Oddish", ("Grass","Poison"),
        45, 50, 55, 75, 65, 30, 255.0,
        evolves_at=21, evolves_to="Gloom",
        moves_lvl={
            1:  _moves("Absorb"),
            15: _moves("Poison Powder"),
            17: _moves("Stun Spore"),
            19: _moves("Sleep Powder"),
            28: _moves("Acid"),
            38: _moves("Petal Dance"),
        },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute")
    ),

    # 044 Gloom
    "Gloom": S(87, "Gloom", ("Grass","Poison"),
        60, 65, 70, 85, 75, 40, 120.0,
        evolves_to="Vileplume",
        moves_lvl={
            1:  _moves("Absorb","Poison Powder"),
            17: _moves("Stun Spore"),
            19: _moves("Sleep Powder"),
            28: _moves("Acid"),
            44: _moves("Petal Dance"),
        },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute")
    ),

    # 045 Vileplume
    "Vileplume": S(89, "Vileplume", ("Grass","Poison"),
        75, 80, 85, 110, 90, 50, 45.0,
        moves_lvl={ 1: _moves("Absorb","Poison Powder","Stun Spore","Sleep Powder") },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute")
    ),

    # 046 Paras
    "Paras": S(91, "Paras", ("Bug","Grass"),
        35, 70, 55, 45, 55, 25, 190.0,
        evolves_at=24, evolves_to="Parasect",
        moves_lvl={
            1:  _moves("Scratch"),
            13: _moves("Stun Spore"),
            20: _moves("Leech Life"),
            27: _moves("Spore"),
            34: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam",
                        "Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 047 Parasect
    "Parasect": S(93, "Parasect", ("Bug","Grass"),
        60, 95, 80, 60, 80, 30, 75.0,
        moves_lvl={
            1:  _moves("Scratch","Stun Spore","Leech Life"),
            27: _moves("Spore"),
            38: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam",
                        "Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 048 Venonat
    "Venonat": S(95, "Venonat", ("Bug","Poison"),
        60, 55, 50, 40, 55, 45, 190.0,
        evolves_at=31, evolves_to="Venomoth",
        moves_lvl={
            1:  _moves("Tackle","Disable"),
            11: _moves("Supersonic"),
            17: _moves("Confusion"),
            24: _moves("Poison Powder"),
            30: _moves("Stun Spore"),
            38: _moves("Sleep Powder"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 049 Venomoth
    "Venomoth": S(97, "Venomoth", ("Bug","Poison"),
        70, 65, 60, 90, 75, 90, 75.0,
        moves_lvl={
            1:  _moves("Tackle","Disable","Supersonic","Confusion"),
            24: _moves("Poison Powder"),
            30: _moves("Stun Spore"),
            38: _moves("Sleep Powder"),
            43: _moves("Psybeam"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 050 Diglett
    "Diglett": S(99, "Diglett", ("Ground",),
        10, 55, 25, 35, 45, 95, 255.0,
        evolves_at=26, evolves_to="Dugtrio",
        moves_lvl={
            1:  _moves("Scratch"),
            10: _moves("Growl"),
            19: _moves("Dig"),
            24: _moves("Sand Attack"),
            31: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Rest","Substitute")
    ),

    # 051 Dugtrio
    "Dugtrio": S(101, "Dugtrio", ("Ground",),
        35, 100, 50, 50, 70, 120, 50.0,
        moves_lvl={
            1:  _moves("Scratch","Growl","Dig"),
            24: _moves("Sand Attack"),
            40: _moves("Slash"),
            50: _moves("Earthquake"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Rest","Substitute")
    ),
}
# =========================
# POKEDEX (#052 – #101)
# =========================
POKEDEX.update({
    # 052 Meowth
    "Meowth": S(103, "Meowth", ("Normal",),
        40, 45, 35, 40, 40, 90, 255.0,
        evolves_at=28, evolves_to="Persian",
        moves_lvl={
            1:  _moves("Scratch","Growl"),
            12: _moves("Bite"),
            20: _moves("Pay Day"),
            29: _moves("Screech"),
            38: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Thunderbolt",
                        "Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 053 Persian
    "Persian": S(105, "Persian", ("Normal",),
        65, 70, 60, 65, 65, 115, 90.0,
        moves_lvl={
            1:  _moves("Scratch","Growl","Bite","Pay Day"),
            29: _moves("Screech"),
            48: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Thunderbolt",
                        "Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 054 Psyduck
    "Psyduck": S(107, "Psyduck", ("Water",),
        50, 52, 48, 65, 50, 55, 190.0,
        evolves_at=33, evolves_to="Golduck",
        moves_lvl={
            1:  _moves("Scratch","Tail Whip"),
            10: _moves("Water Gun"),
            16: _moves("Confusion"),
            28: _moves("Fury Swipes"),
            36: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam",
                        "Water Gun","Ice Beam","Blizzard","Psybeam","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 055 Golduck
    "Golduck": S(109, "Golduck", ("Water",),
        80, 82, 78, 95, 80, 85, 75.0,
        moves_lvl={
            1:  _moves("Scratch","Tail Whip","Water Gun","Confusion"),
            28: _moves("Fury Swipes"),
            42: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam",
                        "Water Gun","Ice Beam","Blizzard","Psybeam","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 056 Mankey
    "Mankey": S(111, "Mankey", ("Fighting",),
        40, 80, 35, 35, 45, 70, 190.0,
        evolves_at=28, evolves_to="Primeape",
        moves_lvl={
            1:  _moves("Scratch","Leer"),
            9:  _moves("Karate Chop"),
            15: _moves("Fury Swipes"),
            24: _moves("Focus Energy"),
            33: _moves("Seismic Toss"),
            43: _moves("Thrash"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Dig","Mimic",
                        "Double Team","Bide","Metronome","Swift","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 057 Primeape
    "Primeape": S(113, "Primeape", ("Fighting",),
        65, 105, 60, 60, 70, 95, 75.0,
        moves_lvl={
            1:  _moves("Scratch","Leer","Karate Chop"),
            15: _moves("Fury Swipes"),
            24: _moves("Focus Energy"),
            37: _moves("Seismic Toss"),
            46: _moves("Thrash"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Dig","Mimic",
                        "Double Team","Bide","Metronome","Swift","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 058 Growlithe
    "Growlithe": S(115, "Growlithe", ("Fire",),
        55, 70, 45, 70, 50, 60, 190.0,
        evolves_to="Arcanine",
        moves_lvl={
            1:  _moves("Bite","Roar"),
            18: _moves("Ember"),
            23: _moves("Leer"),
            30: _moves("Take Down"),
            39: _moves("Flamethrower"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 059 Arcanine
    "Arcanine": S(117, "Arcanine", ("Fire",),
        90, 110, 80, 100, 80, 95, 75.0,
        moves_lvl={ 1: _moves("Bite","Roar","Ember","Take Down") },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 060 Poliwag
    "Poliwag": S(119, "Poliwag", ("Water",),
        40, 50, 40, 40, 40, 90, 255.0,
        evolves_at=25, evolves_to="Poliwhirl",
        moves_lvl={
            1:  _moves("Bubble"),
            7:  _moves("Hypnosis"),
            16: _moves("Water Gun"),
            25: _moves("Double Slap"),
            34: _moves("Body Slam"),
            43: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Psywave","Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 061 Poliwhirl
    "Poliwhirl": S(121, "Poliwhirl", ("Water",),
        65, 65, 65, 50, 50, 90, 120.0,
        evolves_to="Poliwrath",
        moves_lvl={
            1:  _moves("Bubble","Hypnosis","Water Gun"),
            26: _moves("Double Slap"),
            38: _moves("Body Slam"),
            49: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Metronome","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 062 Poliwrath
    "Poliwrath": S(123, "Poliwrath", ("Water","Fighting"),
        90, 95, 95, 70, 90, 70, 45.0,
        moves_lvl={
            1: _moves("Bubble","Hypnosis","Water Gun","Double Slap"),
            35: _moves("Submission"),
            52: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Metronome","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 063 Abra
    "Abra": S(125, "Abra", ("Psychic",),
        25, 20, 15, 105, 55, 90, 200.0,
        evolves_at=16, evolves_to="Kadabra",
        moves_lvl={ 1: _moves("Teleport") },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Dig","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 064 Kadabra
    "Kadabra": S(127, "Kadabra", ("Psychic",),
        40, 35, 30, 120, 70, 105, 100.0,
        evolves_to="Alakazam",
        moves_lvl={
            1:  _moves("Teleport"),
            16: _moves("Confusion"),
            20: _moves("Recover"),
            27: _moves("Psybeam"),
            31: _moves("Reflect"),
            38: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Dig","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 065 Alakazam
    "Alakazam": S(129, "Alakazam", ("Psychic",),
        55, 50, 45, 135, 95, 120, 50.0,
        moves_lvl={
            1:  _moves("Teleport","Confusion"),
            20: _moves("Recover"),
            27: _moves("Psybeam"),
            31: _moves("Reflect"),
            38: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Dig","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 066 Machop
    "Machop": S(131, "Machop", ("Fighting",),
        70, 80, 50, 35, 35, 35, 180.0,
        evolves_at=28, evolves_to="Machoke",
        moves_lvl={
            1:  _moves("Karate Chop"),
            9:  _moves("Low Kick") if (m:=_m("Low Kick")) else _moves("Submission"),
            15: _moves("Seismic Toss"),
            22: _moves("Focus Energy"),
            29: _moves("Leer"),
            36: _moves("Submission"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 067 Machoke
    "Machoke": S(133, "Machoke", ("Fighting",),
        80, 100, 70, 50, 60, 45, 90.0,
        moves_lvl={
            1:  _moves("Karate Chop","Seismic Toss"),
            22: _moves("Focus Energy"),
            29: _moves("Leer"),
            44: _moves("Submission"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 068 Machamp
    "Machamp": S(135, "Machamp", ("Fighting",),
        90, 130, 80, 65, 85, 55, 45.0,
        moves_lvl={
            1:  _moves("Karate Chop","Seismic Toss"),
            22: _moves("Focus Energy"),
            29: _moves("Leer"),
            44: _moves("Submission"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 069 Bellsprout
    "Bellsprout": S(137, "Bellsprout", ("Grass","Poison"),
        50, 75, 35, 70, 30, 40, 255.0,
        evolves_at=21, evolves_to="Weepinbell",
        moves_lvl={
            1:  _moves("Vine Whip"),
            13: _moves("Growth"),
            15: _moves("Wrap"),
            18: _moves("Poison Powder"),
            26: _moves("Sleep Powder"),
            33: _moves("Razor Leaf"),
            42: _moves("Slam"),
        },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 070 Weepinbell
    "Weepinbell": S(139, "Weepinbell", ("Grass","Poison"),
        65, 90, 50, 85, 45, 55, 120.0,
        evolves_to="Victreebel",
        moves_lvl={
            1:  _moves("Vine Whip","Growth","Wrap"),
            18: _moves("Poison Powder"),
            26: _moves("Sleep Powder"),
            38: _moves("Razor Leaf"),
            49: _moves("Slam"),
        },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 071 Victreebel
    "Victreebel": S(141, "Victreebel", ("Grass","Poison"),
        80, 105, 65, 100, 70, 70, 45.0,
        moves_lvl={ 1: _moves("Vine Whip","Growth","Wrap","Sleep Powder") },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Flash")
    ),

    # 072 Tentacool
    "Tentacool": S(143, "Tentacool", ("Water","Poison"),
        40, 40, 35, 50, 100, 70, 190.0,
        evolves_at=30, evolves_to="Tentacruel",
        moves_lvl={
            1:  _moves("Acid"),
            7:  _moves("Supersonic"),
            13: _moves("Wrap"),
            19: _moves("Water Gun"),
            25: _moves("Barrier"),
            31: _moves("BubbleBeam"),
            38: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Flash")
    ),

    # 073 Tentacruel
    "Tentacruel": S(145, "Tentacruel", ("Water","Poison"),
        80, 70, 65, 80, 120, 100, 60.0,
        moves_lvl={
            1:  _moves("Acid","Supersonic","Wrap","Water Gun"),
            25: _moves("Barrier"),
            31: _moves("BubbleBeam"),
            43: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Flash")
    ),

    # 074 Geodude
    "Geodude": S(147, "Geodude", ("Rock","Ground"),
        40, 80, 100, 30, 30, 20, 255.0,
        evolves_at=25, evolves_to="Graveler",
        moves_lvl={
            1:  _moves("Tackle"),
            11: _moves("Defense Curl"),
            16: _moves("Rock Throw"),
            21: _moves("Self-Destruct"),
            36: _moves("Earthquake"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
                        "Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct","Explosion",
                        "Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 075 Graveler
    "Graveler": S(149, "Graveler", ("Rock","Ground"),
        55, 95, 115, 45, 45, 35, 120.0,
        moves_lvl={
            1:  _moves("Tackle","Defense Curl","Rock Throw"),
            21: _moves("Self-Destruct"),
            43: _moves("Earthquake"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
                        "Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct","Explosion",
                        "Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 076 Golem
    "Golem": S(151, "Golem", ("Rock","Ground"),
        80, 120, 130, 55, 65, 45, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Defense Curl","Rock Throw"),
            21: _moves("Self-Destruct"),
            43: _moves("Earthquake"),
            50: _moves("Explosion"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
                        "Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct","Explosion",
                        "Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 077 Ponyta
    "Ponyta": S(153, "Ponyta", ("Fire",),
        50, 85, 55, 65, 65, 90, 190.0,
        evolves_at=40, evolves_to="Rapidash",
        moves_lvl={
            1:  _moves("Ember","Tail Whip"),
            15: _moves("Stomp"),
            21: _moves("Growl"),
            28: _moves("Fire Spin"),
            35: _moves("Take Down"),
            43: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect","Bide",
                        "Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 078 Rapidash
    "Rapidash": S(155, "Rapidash", ("Fire",),
        65, 100, 70, 80, 80, 105, 60.0,
        moves_lvl={
            1:  _moves("Ember","Stomp","Growl","Fire Spin"),
            35: _moves("Take Down"),
            47: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect","Bide",
                        "Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 079 Slowpoke
    "Slowpoke": S(157, "Slowpoke", ("Water","Psychic"),
        90, 65, 65, 40, 40, 15, 190.0,
        evolves_at=37, evolves_to="Slowbro",
        moves_lvl={
            1:  _moves("Confusion","Growl"),
            18: _moves("Water Gun"),
            22: _moves("Disable"),
            29: _moves("Headbutt"),
            40: _moves("Amnesia"),
            45: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Thunder Wave","Mimic","Double Team","Reflect","Bide",
                        "Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 080 Slowbro
    "Slowbro": S(159, "Slowbro", ("Water","Psychic"),
        95, 75, 110, 100, 80, 30, 75.0,
        moves_lvl={
            1:  _moves("Confusion","Growl","Water Gun","Headbutt"),
            37: _moves("Amnesia"),
            44: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Thunder Wave","Mimic","Double Team","Reflect","Bide",
                        "Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Flash")
    ),

    # 081 Magnemite
    "Magnemite": S(161, "Magnemite", ("Electric",),
        25, 35, 70, 95, 55, 45, 190.0,
        evolves_at=30, evolves_to="Magneton",
        moves_lvl={
            1:  _moves("Tackle"),
            21: _moves("Sonic Boom"),
            25: _moves("Thunder Shock"),
            29: _moves("Thunder Wave"),
            38: _moves("Swift"),
            45: _moves("Thunder"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder",
                        "Mimic","Double Team","Reflect","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 082 Magneton
    "Magneton": S(163, "Magneton", ("Electric",),
        50, 60, 95, 120, 70, 70, 60.0,
        moves_lvl={
            1:  _moves("Tackle","Sonic Boom","Thunder Shock"),
            29: _moves("Thunder Wave"),
            38: _moves("Swift"),
            54: _moves("Thunder"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder",
                        "Mimic","Double Team","Reflect","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 083 Farfetch’d
    "Farfetch’d": S(165, "Farfetch’d", ("Normal","Flying"),
        52, 65, 55, 58, 62, 60, 45.0,
        moves_lvl={
            1:  _moves("Peck","Sand Attack"),
            7:  _moves("Leer"),
            15: _moves("Fury Attack"),
            23: _moves("Swords Dance"),
            31: _moves("Agility"),
            39: _moves("Slash"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Cut","Fly")
    ),

    # 084 Doduo
    "Doduo": S(167, "Doduo", ("Normal","Flying"),
        35, 85, 45, 35, 35, 75, 190.0,
        evolves_at=31, evolves_to="Dodrio",
        moves_lvl={
            1:  _moves("Peck"),
            20: _moves("Growl"),
            24: _moves("Fury Attack"),
            30: _moves("Drill Peck"),
            36: _moves("Agility"),
            40: _moves("Rage"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 085 Dodrio
    "Dodrio": S(169, "Dodrio", ("Normal","Flying"),
        60, 110, 70, 60, 60, 100, 45.0,
        moves_lvl={
            1:  _moves("Peck","Growl","Fury Attack"),
            30: _moves("Drill Peck"),
            36: _moves("Agility"),
            44: _moves("Rage"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 086 Seel
    "Seel": S(171, "Seel", ("Water",),
        65, 45, 55, 45, 70, 45, 190.0,
        evolves_at=34, evolves_to="Dewgong",
        moves_lvl={
            1:  _moves("Headbutt"),
            16: _moves("Growl"),
            24: _moves("Aurora Beam"),
            30: _moves("Rest"),
            40: _moves("Take Down"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 087 Dewgong
    "Dewgong": S(173, "Dewgong", ("Water","Ice"),
        90, 70, 80, 70, 95, 70, 75.0,
        moves_lvl={
            1:  _moves("Headbutt","Growl","Aurora Beam"),
            30: _moves("Rest"),
            44: _moves("Take Down"),
            56: _moves("Ice Beam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 088 Grimer
    "Grimer": S(175, "Grimer", ("Poison",),
        80, 80, 50, 40, 50, 25, 190.0,
        evolves_at=38, evolves_to="Muk",
        moves_lvl={
            1:  _moves("Pound","Poison Gas"),
            12: _moves("Disable"),
            20: _moves("Smog"),
            29: _moves("Sludge"),
            37: _moves("Screech"),
            45: _moves("Acid Armor"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Bide","Self-Destruct","Explosion",
                        "Rest","Substitute")
    ),

    # 089 Muk
    "Muk": S(177, "Muk", ("Poison",),
        105, 105, 75, 65, 100, 50, 75.0,
        moves_lvl={
            1:  _moves("Pound","Poison Gas","Disable","Smog"),
            29: _moves("Sludge"),
            45: _moves("Screech"),
            53: _moves("Acid Armor"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Seismic Toss","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Bide","Self-Destruct","Explosion",
                        "Rest","Substitute")
    ),

    # 090 Shellder
    "Shellder": S(179, "Shellder", ("Water",),
        30, 65, 100, 45, 25, 40, 190.0,
        evolves_to="Cloyster",
        moves_lvl={
            1:  _moves("Tackle","Withdraw"),
            18: _moves("Supersonic"),
            23: _moves("Clamp"),
            30: _moves("Aurora Beam"),
            39: _moves("Self-Destruct") if (m:=_m("Self-Destruct")) else _moves("Spike Cannon"),
            46: _moves("Ice Beam"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 091 Cloyster
    "Cloyster": S(181, "Cloyster", ("Water","Ice"),
        50, 95, 180, 85, 45, 70, 60.0,
        moves_lvl={ 1: _moves("Clamp","Aurora Beam","Withdraw","Spike Cannon") },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 092 Gastly
    "Gastly": S(183, "Gastly", ("Ghost","Poison"),
        30, 35, 30, 100, 35, 80, 190.0,
        evolves_at=25, evolves_to="Haunter",
        moves_lvl={
            1:  _moves("Lick","Confuse Ray"),
            8:  _moves("Hypnosis"),
            16: _moves("Night Shade"),
            24: _moves("Dream Eater"),
        },
        moves_tm=_moves("Toxic","Rage","Thunderbolt","Thunder","Psychic","Mimic","Double Team","Reflect","Bide",
                        "Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 093 Haunter
    "Haunter": S(185, "Haunter", ("Ghost","Poison"),
        45, 50, 45, 115, 55, 95, 90.0,
        moves_lvl={
            1:  _moves("Lick","Confuse Ray","Hypnosis"),
            16: _moves("Night Shade"),
            29: _moves("Dream Eater"),
        },
        moves_tm=_moves("Toxic","Rage","Thunderbolt","Thunder","Psychic","Mimic","Double Team","Reflect","Bide",
                        "Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 094 Gengar
    "Gengar": S(187, "Gengar", ("Ghost","Poison"),
        60, 65, 60, 130, 75, 110, 45.0,
        moves_lvl={
            1:  _moves("Lick","Confuse Ray","Hypnosis","Night Shade"),
            29: _moves("Dream Eater"),
        },
        moves_tm=_moves("Toxic","Rage","Thunderbolt","Thunder","Psychic","Mimic","Double Team","Reflect","Bide",
                        "Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 095 Onix
    "Onix": S(189, "Onix", ("Rock","Ground"),
        35, 45, 160, 30, 45, 70, 45.0,
        evolves_at=None, evolves_to=None,
        moves_lvl={
            1:  _moves("Tackle","Screech"),
            15: _moves("Bind"),
            19: _moves("Rock Throw"),
            25: _moves("Dig"),
            33: _moves("Rage"),
            43: _moves("Earthquake"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Self-Destruct","Explosion","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 096 Drowzee
    "Drowzee": S(191, "Drowzee", ("Psychic",),
        60, 48, 45, 43, 90, 42, 190.0,
        evolves_at=26, evolves_to="Hypno",
        moves_lvl={
            1:  _moves("Pound","Hypnosis"),
            12: _moves("Disable"),
            17: _moves("Confusion"),
            24: _moves("Headbutt"),
            29: _moves("Poison Gas"),
            32: _moves("Meditate"),
            37: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 097 Hypno
    "Hypno": S(193, "Hypno", ("Psychic",),
        85, 73, 70, 73, 115, 67, 75.0,
        moves_lvl={
            1:  _moves("Pound","Hypnosis","Disable","Confusion"),
            24: _moves("Headbutt"),
            32: _moves("Meditate"),
            43: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 098 Krabby
    "Krabby": S(195, "Krabby", ("Water",),
        30, 105, 90, 25, 25, 50, 225.0,
        evolves_at=28, evolves_to="Kingler",
        moves_lvl={
            1:  _moves("Bubble"),
            5:  _moves("Leer"),
            12: _moves("Vice Grip"),
            20: _moves("Guillotine"),
            25: _moves("Stomp"),
            34: _moves("Crabhammer"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf","Cut","Strength")
    ),

    # 099 Kingler
    "Kingler": S(197, "Kingler", ("Water",),
        55, 130, 115, 50, 50, 75, 60.0,
        moves_lvl={
            1:  _moves("Bubble","Leer","Vice Grip"),
            20: _moves("Guillotine"),
            25: _moves("Stomp"),
            42: _moves("Crabhammer"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf","Cut","Strength")
    ),

    # 100 Voltorb
    "Voltorb": S(199, "Voltorb", ("Electric",),
        40, 30, 50, 55, 55, 100, 190.0,
        evolves_at=30, evolves_to="Electrode",
        moves_lvl={
            1:  _moves("Tackle"),
            9:  _moves("Screech"),
            17: _moves("Sonic Boom"),
            24: _moves("Self-Destruct"),
            36: _moves("Swift"),
            43: _moves("Explosion"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic","Double Team",
                        "Reflect","Bide","Swift","Self-Destruct","Explosion","Rest","Substitute")
    ),

    # 101 Electrode
    "Electrode": S(201, "Electrode", ("Electric",),
        60, 50, 70, 80, 80, 140, 60.0,
        moves_lvl={
            1:  _moves("Tackle","Screech","Sonic Boom"),
            24: _moves("Self-Destruct"),
            40: _moves("Swift"),
            50: _moves("Explosion"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic","Double Team",
                        "Reflect","Bide","Swift","Self-Destruct","Explosion","Rest","Substitute")
    ),
})
# =========================
# POKEDEX (#102 – #151)
# =========================
POKEDEX.update({
    # 102 Exeggcute
    "Exeggcute": S(203, "Exeggcute", ("Grass","Psychic"),
        60, 40, 80, 60, 45, 40, 90.0,
        evolves_to="Exeggutor",
        moves_lvl={
            1:  _moves("Barrage","Hypnosis"),
            7:  _moves("Reflect"),
            13: _moves("Leech Seed"),
            19: _moves("Confusion"),
            25: _moves("Stun Spore"),
            31: _moves("Poison Powder"),
            37: _moves("Sleep Powder"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam",
                        "Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Self-Destruct",
                        "Egg Bomb","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 103 Exeggutor
    "Exeggutor": S(205, "Exeggutor", ("Grass","Psychic"),
        95, 95, 85, 125, 75, 55, 45.0,
        moves_lvl={ 1: _moves("Barrage","Hypnosis","Confusion") },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","Rage","Mega Drain","SolarBeam",
                        "Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Self-Destruct",
                        "Egg Bomb","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 104 Cubone
    "Cubone": S(207, "Cubone", ("Ground",),
        50, 50, 95, 40, 50, 35, 190.0,
        evolves_at=28, evolves_to="Marowak",
        moves_lvl={
            1:  _moves("Bone Club","Growl"),
            13: _moves("Leer"),
            18: _moves("Focus Energy"),
            25: _moves("Bonemerang"),
            31: _moves("Rage"),
            38: _moves("Thrash"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Submission","Seismic Toss","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 105 Marowak
    "Marowak": S(209, "Marowak", ("Ground",),
        60, 80, 110, 50, 80, 45, 75.0,
        moves_lvl={
            1:  _moves("Bone Club","Growl","Leer"),
            25: _moves("Bonemerang"),
            33: _moves("Rage"),
            41: _moves("Thrash"),
            48: _moves("Earthquake"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Submission","Seismic Toss","Rage","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 106 Hitmonlee
    "Hitmonlee": S(211, "Hitmonlee", ("Fighting",),
        50, 120, 53, 35, 110, 87, 45.0,
        moves_lvl={
            1:  _moves("Double Kick"),
            8:  _moves("Meditate"),
            20: _moves("Jump Kick"),
            27: _moves("Rolling Kick"),
            38: _moves("Focus Energy"),
            44: _moves("High Jump Kick") if (m:=_m("High Jump Kick")) else _moves("Submission"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Mimic","Double Team","Bide","Metronome","Swift","Skull Bash",
                        "Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 107 Hitmonchan
    "Hitmonchan": S(213, "Hitmonchan", ("Fighting",),
        50, 105, 79, 35, 110, 76, 45.0,
        moves_lvl={
            1:  _moves("Comet Punch"),
            7:  _moves("Agility"),
            15: _moves("Fire Punch"),
            22: _moves("Ice Punch"),
            30: _moves("Thunder Punch"),
            38: _moves("Seismic Toss"),
            46: _moves("Submission"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Mimic","Double Team","Bide","Metronome","Swift","Skull Bash",
                        "Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 108 Lickitung
    "Lickitung": S(215, "Lickitung", ("Normal",),
        90, 55, 75, 60, 75, 30, 45.0,
        moves_lvl={
            1:  _moves("Wrap","Supersonic"),
            7:  _moves("Stomp"),
            15: _moves("Disable"),
            23: _moves("Defense Curl"),
            31: _moves("Slam"),
            39: _moves("Screech"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 109 Koffing
    "Koffing": S(217, "Koffing", ("Poison",),
        40, 65, 95, 60, 45, 35, 190.0,
        evolves_at=35, evolves_to="Weezing",
        moves_lvl={
            1:  _moves("Tackle","Smog"),
            10: _moves("Smokescreen"),
            17: _moves("Sludge"),
            24: _moves("Self-Destruct"),
            32: _moves("Haze"),
            40: _moves("Explosion"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Self-Destruct","Explosion","Rest","Substitute")
    ),

    # 110 Weezing
    "Weezing": S(219, "Weezing", ("Poison",),
        65, 90, 120, 85, 70, 60, 60.0,
        moves_lvl={
            1:  _moves("Tackle","Smog","Smokescreen","Sludge"),
            24: _moves("Self-Destruct"),
            39: _moves("Haze"),
            48: _moves("Explosion"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Bide","Self-Destruct","Explosion","Rest","Substitute")
    ),

    # 111 Rhyhorn
    "Rhyhorn": S(221, "Rhyhorn", ("Ground","Rock"),
        80, 85, 95, 30, 30, 25, 120.0,
        evolves_at=42, evolves_to="Rhydon",
        moves_lvl={
            1:  _moves("Horn Attack","Tail Whip"),
            12: _moves("Stomp"),
            19: _moves("Rock Throw"),
            26: _moves("Fury Attack"),
            34: _moves("Earthquake"),
            41: _moves("Horn Drill"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage",
                        "Thunderbolt","Thunder","Earthquake","Fissure","Dig",
                        "Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 112 Rhydon
    "Rhydon": S(223, "Rhydon", ("Ground","Rock"),
        105, 130, 120, 45, 45, 40, 60.0,
        moves_lvl={
            1:  _moves("Horn Attack","Tail Whip","Stomp","Rock Throw"),
            34: _moves("Earthquake"),
            41: _moves("Horn Drill"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","Rage",
                        "Thunderbolt","Thunder","Earthquake","Fissure","Dig","Mimic","Double Team","Bide",
                        "Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 113 Chansey
    "Chansey": S(225, "Chansey", ("Normal",),
        250, 5, 5, 35, 105, 50, 30.0,
        moves_lvl={
            1:  _moves("Pound","Growl"),
            12: _moves("Double Slap"),
            24: _moves("Sing"),
            30: _moves("Minimize"),
            38: _moves("Defense Curl"),
            44: _moves("Light Screen"),
            54: _moves("Egg Bomb"),
            64: _moves("Soft-Boiled"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
                        "Mimic","Double Team","Reflect","Bide","Metronome","Fire Blast","Skull Bash","Rest",
                        "Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength","Flash")
    ),

    # 114 Tangela
    "Tangela": S(227, "Tangela", ("Grass",),
        65, 55, 115, 100, 40, 60, 45.0,
        moves_lvl={
            1:  _moves("Constrict"),
            13: _moves("Absorb"),
            29: _moves("Poison Powder"),
            32: _moves("Stun Spore"),
            36: _moves("Sleep Powder"),
            45: _moves("Growth"),
            49: _moves("Slam"),
        },
        moves_tm=_moves("Toxic","Rage","Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute")
    ),

    # 115 Kangaskhan
    "Kangaskhan": S(229, "Kangaskhan", ("Normal",),
        105, 95, 80, 40, 80, 90, 45.0,
        moves_lvl={
            1:  _moves("Comet Punch","Rage"),
            7:  _moves("Bite"),
            13: _moves("Tail Whip"),
            19: _moves("Mega Punch"),
            25: _moves("Dizzy Punch") if (m:=_m("Dizzy Punch")) else _moves("Headbutt"),
            31: _moves("Leer"),
            37: _moves("Thrash"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 116 Horsea
    "Horsea": S(231, "Horsea", ("Water",),
        30, 40, 70, 70, 25, 60, 225.0,
        evolves_at=32, evolves_to="Seadra",
        moves_lvl={
            1:  _moves("Bubble","Smokescreen"),
            19: _moves("Leer"),
            24: _moves("Water Gun"),
            30: _moves("Agility"),
            37: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 117 Seadra
    "Seadra": S(233, "Seadra", ("Water",),
        55, 65, 95, 95, 45, 85, 75.0,
        moves_lvl={
            1:  _moves("Bubble","Smokescreen","Leer"),
            24: _moves("Water Gun"),
            30: _moves("Agility"),
            41: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 118 Goldeen
    "Goldeen": S(235, "Goldeen", ("Water",),
        45, 67, 60, 35, 50, 63, 225.0,
        evolves_at=33, evolves_to="Seaking",
        moves_lvl={
            1:  _moves("Peck","Tail Whip"),
            10: _moves("Supersonic"),
            19: _moves("Horn Attack"),
            28: _moves("Fury Attack"),
            37: _moves("Waterfall"),
            45: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 119 Seaking
    "Seaking": S(237, "Seaking", ("Water",),
        80, 92, 65, 65, 80, 68, 60.0,
        moves_lvl={
            1:  _moves("Peck","Tail Whip","Supersonic","Horn Attack"),
            28: _moves("Fury Attack"),
            39: _moves("Waterfall"),
            48: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Swift","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 120 Staryu
    "Staryu": S(239, "Staryu", ("Water",),
        30, 45, 55, 70, 55, 85, 225.0,
        evolves_to="Starmie",
        moves_lvl={
            1:  _moves("Tackle","Harden"),
            17: _moves("Water Gun"),
            22: _moves("Recover"),
            27: _moves("Swift"),
            32: _moves("Minimize"),
            37: _moves("Light Screen"),
            42: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Thunderbolt","Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash",
                        "Rest","Substitute"),
        moves_hm=_moves("Surf","Flash")
    ),

    # 121 Starmie
    "Starmie": S(241, "Starmie", ("Water","Psychic"),
        60, 75, 85, 100, 85, 115, 60.0,
        moves_lvl={ 1: _moves("Tackle","Harden","Water Gun","Recover","Swift") },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Thunderbolt","Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash",
                        "Rest","Substitute"),
        moves_hm=_moves("Surf","Flash")
    ),

    # 122 Mr. Mime
    "Mr. Mime": S(243, "Mr. Mime", ("Psychic",),
        40, 45, 65, 100, 120, 90, 45.0,
        moves_lvl={
            1:  _moves("Confusion","Barrier"),
            15: _moves("Light Screen"),
            23: _moves("Double Slap"),
            31: _moves("Meditate"),
            39: _moves("Substitute"),
            47: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunder Wave","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 123 Scyther
    "Scyther": S(245, "Scyther", ("Bug","Flying"),
        70, 110, 80, 55, 80, 105, 45.0,
        moves_lvl={
            1:  _moves("Quick Attack","Leer"),
            17: _moves("Focus Energy"),
            25: _moves("Double Team"),
            33: _moves("Slash"),
            41: _moves("Swords Dance"),
            49: _moves("Agility"),
        },
        moves_tm=_moves("Toxic","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute")
    ),

    # 124 Jynx
    "Jynx": S(247, "Jynx", ("Ice","Psychic"),
        65, 50, 35, 115, 95, 95, 45.0,
        moves_lvl={
            1:  _moves("Pound","Lovely Kiss"),
            15: _moves("Ice Punch"),
            23: _moves("Double Slap"),
            31: _moves("Body Slam"),
            39: _moves("Blizzard"),
            47: _moves("Psychic"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Mimic","Double Team",
                        "Reflect","Bide","Metronome","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 125 Electabuzz
    "Electabuzz": S(249, "Electabuzz", ("Electric",),
        65, 83, 57, 95, 85, 105, 45.0,
        moves_lvl={
            1:  _moves("Quick Attack","Leer"),
            19: _moves("Thunder Shock"),
            25: _moves("Thunder Wave"),
            34: _moves("Thunder Punch"),
            43: _moves("Thunderbolt"),
            52: _moves("Thunder"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Metronome",
                        "Swift","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength","Flash")
    ),

    # 126 Magmar
    "Magmar": S(251, "Magmar", ("Fire",),
        65, 95, 57, 100, 85, 93, 45.0,
        moves_lvl={
            1:  _moves("Ember","Smokescreen"),
            19: _moves("Leer"),
            25: _moves("Confuse Ray"),
            33: _moves("Fire Punch"),
            41: _moves("Flamethrower"),
            49: _moves("Fire Blast"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter",
                        "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide","Fire Blast",
                        "Swift","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 127 Pinsir
    "Pinsir": S(253, "Pinsir", ("Bug",),
        65, 125, 100, 55, 70, 85, 45.0,
        moves_lvl={
            1:  _moves("Vice Grip"),
            12: _moves("Seismic Toss"),
            21: _moves("Guillotine"),
            30: _moves("Focus Energy"),
            38: _moves("Slash"),
            47: _moves("Bind"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Submission","Seismic Toss","Rage",
                        "Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Cut","Strength")
    ),

    # 128 Tauros
    "Tauros": S(255, "Tauros", ("Normal",),
        75, 100, 95, 40, 70, 110, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            21: _moves("Stomp"),
            28: _moves("Leer"),
            35: _moves("Rage"),
            44: _moves("Take Down"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Ice Beam","Blizzard","Thunderbolt","Thunder",
                        "Rage","Earthquake","Fissure","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength")
    ),

    # 129 Magikarp
    "Magikarp": S(257, "Magikarp", ("Water",),
        20, 10, 55, 15, 20, 80, 255.0,
        evolves_at=20, evolves_to="Gyarados",
        moves_lvl={
            1:  _moves("Splash"),
            15: _moves("Tackle"),
        }
    ),

    # 130 Gyarados
    "Gyarados": S(259, "Gyarados", ("Water","Flying"),
        95, 125, 79, 60, 100, 81, 45.0,
        moves_lvl={
            1:  _moves("Bite","Dragon Rage"),
            20: _moves("Leer"),
            25: _moves("Hydro Pump"),
            38: _moves("Hyper Beam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect",
                        "Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 131 Lapras
    "Lapras": S(261, "Lapras", ("Water","Ice"),
        130, 85, 80, 85, 95, 60, 45.0,
        moves_lvl={
            1:  _moves("Water Gun","Growl"),
            16: _moves("Sing"),
            20: _moves("Mist"),
            25: _moves("Body Slam"),
            31: _moves("Confuse Ray"),
            38: _moves("Ice Beam"),
            46: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect",
                        "Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength")
    ),

    # 132 Ditto
    "Ditto": S(263, "Ditto", ("Normal",),
        48, 48, 48, 48, 48, 48, 35.0,
        moves_lvl={ 1: _moves("Transform") }
    ),

    # 133 Eevee
    "Eevee": S(265, "Eevee", ("Normal",),
        55, 55, 50, 45, 65, 55, 45.0,
        evolves_to=None,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            8:  _moves("Sand Attack"),
            16: _moves("Quick Attack"),
            23: _moves("Bite"),
            30: _moves("Focus Energy"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect",
                        "Bide","Swift","Skull Bash","Rest","Substitute")
    ),

    # 134 Vaporeon
    "Vaporeon": S(267, "Vaporeon", ("Water",),
        130, 65, 60, 110, 95, 65, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Sand Attack","Quick Attack"),
            20: _moves("Water Gun"),
            30: _moves("Acid Armor"),
            42: _moves("Haze") if (m:=_m("Haze")) else _moves("Mist"),
            52: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 135 Jolteon
    "Jolteon": S(269, "Jolteon", ("Electric",),
        65, 65, 60, 110, 95, 130, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Sand Attack","Quick Attack"),
            20: _moves("Thunder Shock"),
            30: _moves("Thunder Wave"),
            42: _moves("Pin Missile"),
            52: _moves("Thunder"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
                        "Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 136 Flareon
    "Flareon": S(271, "Flareon", ("Fire",),
        65, 130, 60, 95, 110, 65, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Sand Attack","Quick Attack"),
            20: _moves("Ember"),
            30: _moves("Smog"),
            42: _moves("Fire Spin"),
            52: _moves("Flamethrower"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team","Reflect",
                        "Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute")
    ),

    # 137 Porygon
    "Porygon": S(273, "Porygon", ("Normal",),
        65, 60, 70, 85, 75, 40, 45.0,
        moves_lvl={
            1:  _moves("Tackle","Sharpen"),
            9:  _moves("Conversion"),
            23: _moves("Psybeam"),
            28: _moves("Recover"),
            35: _moves("Agility"),
            42: _moves("Tri Attack"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Flash")
    ),

    # 138 Omanyte
    "Omanyte": S(275, "Omanyte", ("Rock","Water"),
        35, 40, 100, 90, 55, 35, 45.0,
        evolves_at=40, evolves_to="Omastar",
        moves_lvl={
            1:  _moves("Water Gun","Withdraw"),
            13: _moves("Horn Attack") if (m:=_m("Horn Attack")) else _moves("Rock Throw"),
            22: _moves("BubbleBeam"),
            31: _moves("Leer"),
            40: _moves("Spike Cannon"),
            49: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 139 Omastar
    "Omastar": S(277, "Omastar", ("Rock","Water"),
        70, 60, 125, 115, 70, 55, 45.0,
        moves_lvl={
            1:  _moves("Water Gun","Withdraw","Rock Throw"),
            31: _moves("Leer"),
            40: _moves("Spike Cannon"),
            56: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 140 Kabuto
    "Kabuto": S(279, "Kabuto", ("Rock","Water"),
        30, 80, 90, 55, 45, 55, 45.0,
        evolves_at=40, evolves_to="Kabutops",
        moves_lvl={
            1:  _moves("Scratch","Harden"),
            13: _moves("Absorb"),
            22: _moves("BubbleBeam"),
            31: _moves("Slash"),
            40: _moves("Leer"),
            49: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 141 Kabutops
    "Kabutops": S(281, "Kabutops", ("Rock","Water"),
        60, 115, 105, 65, 70, 80, 45.0,
        moves_lvl={
            1:  _moves("Scratch","Harden","Absorb"),
            31: _moves("Slash"),
            40: _moves("Leer"),
            51: _moves("Hydro Pump"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
                        "Mimic","Double Team","Bide","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 142 Aerodactyl
    "Aerodactyl": S(283, "Aerodactyl", ("Rock","Flying"),
        80, 105, 65, 60, 75, 130, 45.0,
        moves_lvl={
            1:  _moves("Wing Attack","Agility"),
            33: _moves("Supersonic"),
            38: _moves("Bite"),
            45: _moves("Take Down"),
            54: _moves("Hyper Beam"),
            60: _moves("Sky Attack"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","Rage","Mimic","Double Team","Reflect",
                        "Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 143 Snorlax
    "Snorlax": S(285, "Snorlax", ("Normal",),
        160, 110, 65, 65, 110, 30, 25.0,
        moves_lvl={
            1:  _moves("Headbutt"),
            8:  _moves("Amnesia"),
            15: _moves("Rest"),
            22: _moves("Body Slam"),
            29: _moves("Harden") if (m:=_m("Harden")) else _moves("Defense Curl"),
            36: _moves("Hyper Beam"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
                        "Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Strength","Surf")
    ),

    # 144 Articuno
    "Articuno": S(287, "Articuno", ("Ice","Flying"),
        90, 85, 100, 95, 125, 85, 3.0,
        moves_lvl={
            1:  _moves("Gust","Mist"),
            25: _moves("Ice Beam"),
            51: _moves("Agility"),
            60: _moves("Blizzard"),
            70: _moves("Sky Attack"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","Rage","Mimic","Double Team","Reflect",
                        "Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 145 Zapdos
    "Zapdos": S(289, "Zapdos", ("Electric","Flying"),
        90, 90, 85, 125, 90, 100, 3.0,
        moves_lvl={
            1:  _moves("Peck","Thunder Shock"),
            25: _moves("Thunder Wave"),
            51: _moves("Agility"),
            60: _moves("Thunder"),
            70: _moves("Drill Peck"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","Rage","Thunderbolt","Thunder","Mimic",
                        "Double Team","Reflect","Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly","Flash")
    ),

    # 146 Moltres
    "Moltres": S(291, "Moltres", ("Fire","Flying"),
        90, 100, 90, 125, 85, 90, 3.0,
        moves_lvl={
            1:  _moves("Peck","Fire Spin"),
            25: _moves("Leer"),
            51: _moves("Agility"),
            60: _moves("Fire Blast"),
            70: _moves("Sky Attack"),
        },
        moves_tm=_moves("Toxic","Take Down","Double-Edge","Hyper Beam","Rage","Mimic","Double Team","Reflect",
                        "Bide","Swift","Sky Attack","Rest","Substitute"),
        moves_hm=_moves("Fly")
    ),

    # 147 Dratini
    "Dratini": S(293, "Dratini", ("Dragon",),
        41, 64, 45, 50, 50, 50, 45.0,
        evolves_at=30, evolves_to="Dragonair",
        moves_lvl={
            1:  _moves("Wrap","Leer"),
            10: _moves("Thunder Wave"),
            20: _moves("Agility"),
            30: _moves("Slam"),
            40: _moves("Dragon Rage"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 148 Dragonair
    "Dragonair": S(295, "Dragonair", ("Dragon",),
        61, 84, 65, 70, 70, 70, 45.0,
        evolves_at=55, evolves_to="Dragonite",
        moves_lvl={
            1:  _moves("Wrap","Leer","Thunder Wave"),
            20: _moves("Agility"),
            30: _moves("Slam"),
            50: _moves("Dragon Rage"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf")
    ),

    # 149 Dragonite
    "Dragonite": S(297, "Dragonite", ("Dragon","Flying"),
        91, 134, 95, 100, 100, 80, 45.0,
        moves_lvl={
            1:  _moves("Wrap","Leer","Thunder Wave","Agility"),
            30: _moves("Slam"),
            50: _moves("Dragon Rage"),
            60: _moves("Hyper Beam"),
        },
        moves_tm=_moves("Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","BubbleBeam","Water Gun","Ice Beam","Blizzard",
                        "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Earthquake","Fissure","Mimic",
                        "Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        moves_hm=_moves("Surf","Strength","Fly")
    ),

    # 150 Mewtwo
    "Mewtwo": S(299, "Mewtwo", ("Psychic",),
        106, 110, 90, 154, 90, 130, 3.0,
        moves_lvl={
            1:  _moves("Confusion","Disable"),
            15: _moves("Swift"),
            30: _moves("Barrier"),
            45: _moves("Recover"),
            60: _moves("Psychic"),
            75: _moves("Amnesia"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam",
                        "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Mimic","Double Team",
                        "Reflect","Bide","Metronome","Skull Bash","Rest","Thunder Punch","Ice Punch","Fire Punch",
                        "Substitute"),
        moves_hm=_moves("Flash","Strength")
    ),

    # 151 Mew
    "Mew": S(301, "Mew", ("Psychic",),
        100, 100, 100, 100, 100, 100, 45.0,
        moves_lvl={
            1:  _moves("Pound","Transform"),
            10: _moves("Mega Punch"),
            20: _moves("Metronome"),
            30: _moves("Psychic"),
            40: _moves("Barrier"),
            50: _moves("Recover"),
        },
        moves_tm=_moves("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","Hyper Beam","BubbleBeam",
                        "Water Gun","Ice Beam","Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
                        "Earthquake","Fissure","Mimic","Double Team","Reflect","Bide","Metronome","Skull Bash","Rest",
                        "Thunder Punch","Ice Punch","Fire Punch","Substitute"),
        moves_hm=_moves("Surf","Strength","Fly","Flash")
    ),
})

