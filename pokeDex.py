# ---- imports / helpers ----
import pygame
import pokemonMoves as Pm
from dataclasses import dataclass, field
from typing import Tuple, Dict, Optional
from spriteSheet import PkMnFrontByDex, PkMnBackByDex

def _m(name: str) -> Optional[Pm.PokemonMove]:
    return Pm.MOVES.get(name)

def _moves(*names: str):
    return tuple(m for n in names if (m := Pm.MOVES.get(n)) is not None)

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

    moves_lvl: Dict[int, Tuple[Pm.PokemonMove, ...]] = field(default_factory=dict)
    moves_tm: Tuple[Pm.PokemonMove, ...] = ()
    moves_hm: Tuple[Pm.PokemonMove, ...] = ()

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

# ---- POKEDEX (Bulbasaur/Charmander/Squirtle lines) ----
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
        **sprite_kwargs(1)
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
        **sprite_kwargs(3)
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
        **sprite_kwargs(5)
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
        **sprite_kwargs(7)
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
        **sprite_kwargs(9)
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
        **sprite_kwargs(11)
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
        **sprite_kwargs(13)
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
        **sprite_kwargs(15)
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
        **sprite_kwargs(17)
    ),
}
# ————— Bug lines (Caterpie & Weedle) —————
POKEDEX.update({

    "Caterpie": Species(
        "Caterpie", ("Bug",),
        45, 30, 20, 35, 20, 45,
        255.0,
        7, "Metapod", None,
        moves_lvl={
            1: _moves("Tackle", "String Shot"),
        },
        moves_tm=_moves(  # Caterpie learns no TMs/HMs in Gen 1
        ),
        moves_hm=_moves(),
        **sprite_kwargs(19)   # Dex #10 → 2*10-1 = 19
    ),

    "Metapod": Species(
        "Metapod", ("Bug",),
        50, 20, 25, 55, 25, 30,
        120.0,
        10, "Butterfree", None,
        moves_lvl={
            1: _moves("Harden"),
        },
        moves_tm=_moves(  # Metapod learns no TMs/HMs in Gen 1
        ),
        moves_hm=_moves(),
        **sprite_kwargs(21)   # Dex #11
    ),

    "Butterfree": Species(
        "Butterfree", ("Bug","Flying"),
        60, 45, 80, 50, 80, 70,
        45.0,
        None, None, None,
        moves_lvl={
            10: _moves("Confusion"),
            13: _moves("PoisonPowder"),
            14: _moves("Stun Spore"),
            15: _moves("Sleep Powder"),
            18: _moves("Supersonic"),
            23: _moves("Whirlwind"),
            28: _moves("Psybeam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam",
            "Mimic","Double Team","Reflect","Bide","Swift","Rest","Psywave",
            "Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(23)   # Dex #12
    ),

    "Weedle": Species(
        "Weedle", ("Bug","Poison"),
        40, 35, 20, 30, 20, 50,
        255.0,
        7, "Kakuna", None,
        moves_lvl={
            1: _moves("Poison Sting", "String Shot"),
        },
        moves_tm=_moves(  # Weedle learns no TMs/HMs in Gen 1
        ),
        moves_hm=_moves(),
        **sprite_kwargs(25)   # Dex #13
    ),

    "Kakuna": Species(
        "Kakuna", ("Bug","Poison"),
        45, 25, 25, 50, 25, 35,
        120.0,
        10, "Beedrill", None,
        moves_lvl={
            1: _moves("Harden"),
        },
        moves_tm=_moves(  # Kakuna learns no TMs/HMs in Gen 1
        ),
        moves_hm=_moves(),
        **sprite_kwargs(27)   # Dex #14
    ),

    "Beedrill": Species(
        "Beedrill", ("Bug","Poison"),
        65, 80, 45, 40, 80, 75,
        45.0,
        None, None, None,
        moves_lvl={
            10: _moves("Fury Attack"),
            15: _moves("Focus Energy"),
            20: _moves("Twineedle"),
            25: _moves("Rage"),
            30: _moves("Pin Missile"),
            35: _moves("Agility"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Take Down","Double-Edge","Rage","Mega Drain",
            "Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest",
            "Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(29)   # Dex #15 → normal=29, shiny=30 ✅
    ),
})
# ————— Flying (Pidgey line) —————
POKEDEX.update({
    "Pidgey": Species(
        "Pidgey", ("Normal","Flying"),
        40, 45, 35, 40, 35, 56,
        255.0,
        18, "Pidgeotto", None,
        moves_lvl={
            1:  _moves("Gust"),
            5:  _moves("Sand Attack"),
            12: _moves("Quick Attack"),
            19: _moves("Whirlwind"),
            28: _moves("Wing Attack"),
            36: _moves("Agility"),
            44: _moves("Mirror Move"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Sky Attack","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(31)
    ),
    "Pidgeotto": Species(
        "Pidgeotto", ("Normal","Flying"),
        63, 60, 50, 55, 50, 71,
        120.0,
        36, "Pidgeot", None,
        moves_lvl={
            1:  _moves("Gust","Sand Attack"),
            12: _moves("Quick Attack"),
            21: _moves("Whirlwind"),
            31: _moves("Wing Attack"),
            40: _moves("Agility"),
            49: _moves("Mirror Move"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Sky Attack","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(33)
    ),
    "Pidgeot": Species(
        "Pidgeot", ("Normal","Flying"),
        83, 80, 70, 75, 70, 101,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Gust","Sand Attack","Quick Attack"),
            21: _moves("Whirlwind"),
            31: _moves("Wing Attack"),
            44: _moves("Agility"),
            54: _moves("Mirror Move"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Sky Attack","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(35)
    ),
})

# ————— Normal (Rattata line) —————
POKEDEX.update({
    "Rattata": Species(
        "Rattata", ("Normal",),
        30, 56, 25, 35, 35, 72,
        255.0,
        20, "Raticate", None,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            7:  _moves("Quick Attack"),
            14: _moves("Hyper Fang"),
            23: _moves("Focus Energy"),
            34: _moves("Super Fang"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Blizzard","Ice Beam","Thunderbolt","Thunder","Rage","Dig","Mimic",
            "Double Team","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Surf","Strength"),
        **sprite_kwargs(37)
    ),
    "Raticate": Species(
        "Raticate", ("Normal",),
        55, 81, 50, 60, 70, 97,
        127.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip","Quick Attack","Hyper Fang"),
            27: _moves("Focus Energy"),
            40: _moves("Super Fang"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Blizzard","Ice Beam","Thunderbolt","Thunder","Rage","Dig","Mimic",
            "Double Team","Bide","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Surf","Strength"),
        **sprite_kwargs(39)
    ),
})

# ————— Flying (Spearow line) —————
POKEDEX.update({
    "Spearow": Species(
        "Spearow", ("Normal","Flying"),
        40, 60, 31, 30, 31, 70,
        255.0,
        20, "Fearow", None,
        moves_lvl={
            1:  _moves("Peck","Growl"),
            9:  _moves("Leer"),
            15: _moves("Fury Attack"),
            22: _moves("Mirror Move"),
            29: _moves("Drill Peck"),
            36: _moves("Agility"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Sky Attack","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(41)
    ),
    "Fearow": Species(
        "Fearow", ("Normal","Flying"),
        65, 90, 61, 65, 61, 100,
        90.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Growl","Leer","Fury Attack"),
            25: _moves("Mirror Move"),
            34: _moves("Drill Peck"),
            43: _moves("Agility"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Sky Attack","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(43)
    ),
})

# ————— Poison (Ekans line) —————
POKEDEX.update({
    "Ekans": Species(
        "Ekans", ("Poison",),
        35, 60, 40, 44, 54, 55,
        255.0,
        22, "Arbok", None,
        moves_lvl={
            1:  _moves("Wrap","Leer"),
            10: _moves("Poison Sting"),
            17: _moves("Bite"),
            24: _moves("Glare"),
            31: _moves("Screech"),
            38: _moves("Acid"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Dig","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(45)
    ),
    "Arbok": Species(
        "Arbok", ("Poison",),
        60, 95, 65, 69, 79, 80,
        90.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Wrap","Leer","Poison Sting","Bite"),
            28: _moves("Glare"),
            36: _moves("Screech"),
            47: _moves("Acid"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Dig","Mimic","Double Team","Bide","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(47)
    ),
})

# ————— Electric (Pikachu line) —————
POKEDEX.update({
    "Pikachu": Species(
        "Pikachu", ("Electric",),
        35, 55, 50, 40, 50, 90,
        190.0,
        None, "Raichu", "Thunder Stone",
        moves_lvl={
            1:  _moves("Thunder Shock","Growl"),
            9:  _moves("Thunder Wave"),
            16: _moves("Quick Attack"),
            26: _moves("Swift"),
            33: _moves("Agility"),
            43: _moves("Thunder"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Seismic Toss","Thunderbolt",
            "Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash",
            "Rest","Thunder Wave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash","Strength"),
        **sprite_kwargs(49)
    ),
    "Raichu": Species(
        "Raichu", ("Electric",),
        60, 90, 90, 55, 80, 110,
        75.0,
        None, None, None,
        moves_lvl={
            1: _moves("Thunder Shock","Growl","Thunder Wave","Quick Attack"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Seismic Toss","Thunderbolt",
            "Thunder","Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash",
            "Hyper Beam","Rest","Thunder Wave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash","Strength"),
        **sprite_kwargs(51)
    ),
})

# ————— Ground (Sandshrew line) —————
POKEDEX.update({
    "Sandshrew": Species(
        "Sandshrew", ("Ground",),
        50, 75, 20, 85, 30, 40,
        255.0,
        22, "Sandslash", None,
        moves_lvl={
            1:  _moves("Scratch"),
            10: _moves("Sand Attack"),
            17: _moves("Slash"),
            24: _moves("Poison Sting"),
            31: _moves("Swift"),
            38: _moves("Fury Swipes"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Dig","Mimic","Double Team","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Strength"),
        **sprite_kwargs(53)
    ),
    "Sandslash": Species(
        "Sandslash", ("Ground",),
        75, 100, 45, 110, 55, 65,
        90.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Sand Attack","Slash"),
            27: _moves("Poison Sting"),
            36: _moves("Swift"),
            47: _moves("Fury Swipes"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Dig","Mimic","Double Team","Bide","Swift","Skull Bash","Hyper Beam",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Strength"),
        **sprite_kwargs(55)
    ),
})

# ————— Poison (Nidoran♀ line) —————
POKEDEX.update({
    "Nidoran♀": Species(
        "Nidoran♀", ("Poison",),
        55, 47, 40, 52, 40, 41,
        235.0,
        16, "Nidorina", None,
        moves_lvl={
            1:  _moves("Growl","Tackle"),
            8:  _moves("Scratch"),
            14: _moves("Poison Sting"),
            21: _moves("Tail Whip"),
            29: _moves("Bite"),
            36: _moves("Fury Swipes"),
            43: _moves("Double Kick"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Ice Beam","Thunderbolt",
            "Thunder","Rage","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(57)
    ),
    "Nidorina": Species(
        "Nidorina", ("Poison",),
        70, 62, 55, 67, 55, 56,
        120.0,
        None, "Nidoqueen", "Moon Stone",
        moves_lvl={
            1:  _moves("Growl","Tackle","Scratch","Poison Sting"),
            23: _moves("Tail Whip"),
            32: _moves("Bite"),
            41: _moves("Fury Swipes"),
            50: _moves("Double Kick"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Ice Beam","Thunderbolt",
            "Thunder","Rage","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(59)
    ),
    "Nidoqueen": Species(
        "Nidoqueen", ("Poison","Ground"),
        90, 92, 75, 87, 85, 76,
        45.0,
        None, None, None,
        moves_lvl={
            1: _moves("Tackle","Scratch","Tail Whip","Poison Sting"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam",
            "Blizzard","Hyper Beam","Submission","Counter","Seismic Toss","Rage","Thunderbolt",
            "Thunder","Earthquake","Fissure","Dig","Mimic","Double Team","Reflect","Bide",
            "Fire Blast","Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Surf"),
        **sprite_kwargs(61)
    ),
})

# ————— Poison (Nidoran♂ line) —————
POKEDEX.update({
    "Nidoran♂": Species(
        "Nidoran♂", ("Poison",),
        46, 57, 40, 40, 40, 50,
        235.0,
        16, "Nidorino", None,
        moves_lvl={
            1:  _moves("Leer","Tackle"),
            8:  _moves("Horn Attack"),
            14: _moves("Poison Sting"),
            21: _moves("Focus Energy"),
            29: _moves("Fury Attack"),
            36: _moves("Horn Drill"),
            43: _moves("Double Kick"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Ice Beam","Thunderbolt",
            "Thunder","Rage","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(63)
    ),
    "Nidorino": Species(
        "Nidorino", ("Poison",),
        61, 72, 55, 57, 55, 65,
        120.0,
        None, "Nidoking", "Moon Stone",
        moves_lvl={
            1:  _moves("Leer","Tackle","Horn Attack"),
            23: _moves("Poison Sting"),
            32: _moves("Focus Energy"),
            41: _moves("Fury Attack"),
            50: _moves("Horn Drill"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Blizzard","Ice Beam","Thunderbolt",
            "Thunder","Rage","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(65)
    ),
    "Nidoking": Species(
        "Nidoking", ("Poison","Ground"),
        81, 102, 85, 77, 75, 85,
        45.0,
        None, None, None,
        moves_lvl={
            1: _moves("Tackle","Horn Attack","Poison Sting","Thrash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam",
            "Blizzard","Hyper Beam","Submission","Counter","Seismic Toss","Rage","Thunderbolt",
            "Thunder","Earthquake","Fissure","Dig","Mimic","Double Team","Reflect","Bide",
            "Fire Blast","Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Surf"),
        **sprite_kwargs(67)
    ),
})

# ————— Fairy/Fire/Normal (Clefairy, Vulpix, Jigglypuff) —————
POKEDEX.update({
    "Clefairy": Species(
        "Clefairy", ("Fairy",),
        70, 45, 60, 48, 65, 35,
        150.0,
        None, "Clefable", "Moon Stone",
        moves_lvl={
            1:  _moves("Pound","Growl"),
            13: _moves("Sing"),
            18: _moves("DoubleSlap"),
            24: _moves("Minimize"),
            31: _moves("Metronome"),
            39: _moves("Defense Curl"),
            48: _moves("Light Screen"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam",
            "Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
            "Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome","Fire Blast",
            "Skull Bash","Soft-Boiled","Rest","Thunder Wave","Tri Attack","Substitute",
            "Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash","Strength"),
        **sprite_kwargs(69)
    ),
    "Clefable": Species(
        "Clefable", ("Fairy",),
        95, 70, 95, 73, 90, 60,
        25.0,
        None, None, None,
        moves_lvl={ 1: _moves("Sing","DoubleSlap","Minimize","Metronome") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam",
            "Blizzard","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
            "Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome","Fire Blast",
            "Skull Bash","Soft-Boiled","Rest","Thunder Wave","Tri Attack","Hyper Beam","Substitute",
            "Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash","Strength"),
        **sprite_kwargs(71)
    ),
    "Vulpix": Species(
        "Vulpix", ("Fire",),
        38, 41, 50, 40, 65, 65,
        190.0,
        None, "Ninetales", "Fire Stone",
        moves_lvl={
            1:  _moves("Ember","Tail Whip"),
            16: _moves("Quick Attack"),
            21: _moves("Roar"),
            28: _moves("Confuse Ray"),
            35: _moves("Flamethrower"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(73)
    ),
    "Ninetales": Species(
        "Ninetales", ("Fire",),
        73, 76, 81, 75, 100, 100,
        75.0,
        None, None, None,
        moves_lvl={ 1: _moves("Ember","Quick Attack","Roar","Confuse Ray") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(75)
    ),
    "Jigglypuff": Species(
        "Jigglypuff", ("Normal","Fairy"),
        115, 45, 45, 20, 25, 20,
        170.0,
        None, "Wigglytuff", "Moon Stone",
        moves_lvl={
            1:  _moves("Sing"),
            9:  _moves("Pound"),
            14: _moves("Disable"),
            19: _moves("Defense Curl"),
            24: _moves("DoubleSlap"),
            29: _moves("Rest"),
            34: _moves("Body Slam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Blizzard",
            "Ice Beam","Seismic Toss","Rage","Thunderbolt","Thunder","Psychic","Teleport",
            "Mimic","Double Team","Reflect","Bide","Metronome","Skull Bash","Rest","Thunder Wave",
            "Tri Attack","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Flash"),
        **sprite_kwargs(77)
    ),
    "Wigglytuff": Species(
        "Wigglytuff", ("Normal","Fairy"),
        140, 70, 85, 45, 50, 45,
        50.0,
        None, None, None,
        moves_lvl={ 1: _moves("Sing","Disable","Defense Curl","DoubleSlap") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Blizzard",
            "Ice Beam","Seismic Toss","Rage","Thunderbolt","Thunder","Psychic","Teleport",
            "Mimic","Double Team","Reflect","Bide","Metronome","Skull Bash","Hyper Beam","Rest",
            "Thunder Wave","Tri Attack","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Flash"),
        **sprite_kwargs(79)
    ),
})

# ————— Poison/Flying (Zubat line) —————
POKEDEX.update({
    "Zubat": Species(
        "Zubat", ("Poison","Flying"),
        40, 45, 30, 35, 40, 55,
        255.0,
        22, "Golbat", None,
        moves_lvl={
            1:  _moves("Leech Life"),
            10: _moves("Supersonic"),
            15: _moves("Bite"),
            21: _moves("Confuse Ray"),
            28: _moves("Wing Attack"),
            36: _moves("Haze"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect",
            "Bide","Swift","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(81)
    ),
    "Golbat": Species(
        "Golbat", ("Poison","Flying"),
        75, 80, 65, 70, 75, 90,
        90.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Leech Life","Supersonic","Bite"),
            21: _moves("Confuse Ray"),
            32: _moves("Wing Attack"),
            43: _moves("Haze"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect",
            "Bide","Swift","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(83)
    ),
})

# ————— Grass/Poison (Oddish line) —————
POKEDEX.update({
    "Oddish": Species(
        "Oddish", ("Grass","Poison"),
        45, 50, 75, 55, 65, 30,
        255.0,
        21, "Gloom", None,
        moves_lvl={
            1:  _moves("Absorb"),
            15: _moves("PoisonPowder"),
            17: _moves("Stun Spore"),
            19: _moves("Sleep Powder"),
            24: _moves("Acid"),
            33: _moves("Petal Dance"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(85)
    ),
    "Gloom": Species(
        "Gloom", ("Grass","Poison"),
        60, 65, 85, 70, 75, 40,
        120.0,
        None, "Vileplume", "Leaf Stone",
        moves_lvl={
            1:  _moves("Absorb","PoisonPowder"),
            18: _moves("Stun Spore"),
            23: _moves("Sleep Powder"),
            28: _moves("Acid"),
            38: _moves("Petal Dance"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(87)
    ),
    "Vileplume": Species(
        "Vileplume", ("Grass","Poison"),
        75, 80, 110, 85, 90, 50,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Acid","Stun Spore","Sleep Powder","Petal Dance") },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(89)
    ),
})

# ————— Bug/Grass (Paras line) —————
POKEDEX.update({
    "Paras": Species(
        "Paras", ("Bug","Grass"),
        35, 70, 45, 55, 55, 25,
        190.0,
        24, "Parasect", None,
        moves_lvl={
            1:  _moves("Scratch"),
            13: _moves("Stun Spore"),
            20: _moves("Leech Life"),
            27: _moves("Spore"),
            34: _moves("Slash"),
            41: _moves("Growth"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain",
            "SolarBeam","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest",
            "Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(91)
    ),
    "Parasect": Species(
        "Parasect", ("Bug","Grass"),
        60, 95, 60, 80, 80, 30,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Stun Spore","Leech Life"),
            28: _moves("Spore"),
            39: _moves("Slash"),
            48: _moves("Growth"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage","Mega Drain",
            "SolarBeam","Dig","Mimic","Double Team","Reflect","Bide","Skull Bash","Hyper Beam",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(93)
    ),
})

# ————— Bug/Poison (Venonat line) —————
POKEDEX.update({
    "Venonat": Species(
        "Venonat", ("Bug","Poison"),
        60, 55, 40, 50, 55, 45,
        190.0,
        31, "Venomoth", None,
        moves_lvl={
            1:  _moves("Tackle","Disable"),
            24: _moves("PoisonPowder"),
            27: _moves("Leech Life"),
            30: _moves("Stun Spore"),
            35: _moves("Psybeam"),
            38: _moves("Sleep Powder"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Psychic","Teleport","Mimic",
            "Double Team","Reflect","Bide","Swift","Rest","Psywave","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(95)
    ),
    "Venomoth": Species(
        "Venomoth", ("Bug","Poison"),
        70, 65, 90, 60, 75, 90,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Disable","PoisonPowder"),
            28: _moves("Leech Life"),
            32: _moves("Stun Spore"),
            38: _moves("Psybeam"),
            43: _moves("Sleep Powder"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Psychic","Teleport","Mimic",
            "Double Team","Reflect","Bide","Swift","Hyper Beam","Rest","Psywave","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(97)
    ),
})

# ————— Ground (Diglett line) —————
POKEDEX.update({
    "Diglett": Species(
        "Diglett", ("Ground",),
        10, 55, 35, 25, 45, 95,
        255.0,
        26, "Dugtrio", None,
        moves_lvl={
            1:  _moves("Scratch"),
            15: _moves("Growl"),
            19: _moves("Dig"),
            24: _moves("Sand Attack"),
            31: _moves("Slash"),
            40: _moves("Earthquake"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Mimic","Double Team","Bide","Swift","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(99)
    ),
    "Dugtrio": Species(
        "Dugtrio", ("Ground",),
        35, 100, 50, 50, 70, 120,
        50.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Growl","Dig"),
            24: _moves("Sand Attack"),
            35: _moves("Slash"),
            47: _moves("Earthquake"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure",
            "Mimic","Double Team","Bide","Swift","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(101)
    ),
})
