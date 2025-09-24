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
    evolves_at: int | str | None = None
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
        "Thunder Stone", "Raichu", None,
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
# Continues from your existing file (up to Dugtrio #51)
# This block adds #52–#101 (Meowth → Golem) following your Species schema and sprite index rule (normal=2*dex-1)
# ————— Normal (Meowth line) —————
POKEDEX.update({
    "Meowth": Species(
        "Meowth", ("Normal",),
        40, 45, 40, 40, 45, 90,
        255.0,
        28, "Persian", None,
        moves_lvl={
            1:  _moves("Scratch", "Growl"),
            12: _moves("Bite"),
            17: _moves("Pay Day"),
            24: _moves("Screech"),
            33: _moves("Fury Swipes"),
            44: _moves("Slash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Thunderbolt","Thunder","Rage","Mimic","Double Team","Bide","Swift",
            "Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(103)
    ),
    "Persian": Species(
        "Persian", ("Normal",),
        65, 70, 65, 65, 65, 115,
        90.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Growl","Bite","Pay Day"),
            24: _moves("Screech"),
            37: _moves("Fury Swipes"),
            51: _moves("Slash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Thunderbolt","Thunder","Rage","Mimic","Double Team","Bide","Swift",
            "Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(105)
    ),
})

# ————— Water (Psyduck line) —————
POKEDEX.update({
    "Psyduck": Species(
        "Psyduck", ("Water",),
        50, 52, 50, 48, 50, 55,
        190.0,
        33, "Golduck", None,
        moves_lvl={
            1:  _moves("Scratch","Tail Whip"),
            10: _moves("Disable"),
            16: _moves("Confusion"),
            28: _moves("Fury Swipes"),
            36: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Ice Beam","Blizzard","Rage","Dig","Mimic","Double Team","Bide","Skull Bash",
            "Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(107)
    ),
    "Golduck": Species(
        "Golduck", ("Water",),
        80, 82, 78, 80, 80, 85,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Tail Whip","Disable","Confusion"),
            28: _moves("Fury Swipes"),
            39: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Ice Beam","Blizzard","Rage","Dig","Mimic","Double Team","Bide","Skull Bash",
            "Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(109)
    ),
})

# ————— Fighting (Mankey line) —————
POKEDEX.update({
    "Mankey": Species(
        "Mankey", ("Fighting",),
        40, 80, 35, 35, 45, 70,
        190.0,
        28, "Primeape", None,
        moves_lvl={
            1:  _moves("Scratch","Leer"),
            9:  _moves("Karate Chop"),
            15: _moves("Fury Swipes"),
            21: _moves("Focus Energy"),
            27: _moves("Seismic Toss"),
            33: _moves("Thrash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Dig","Mimic","Double Team","Bide","Metronome","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(111)
    ),
    "Primeape": Species(
        "Primeape", ("Fighting",),
        65, 105, 60, 60, 70, 95,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Leer","Karate Chop"),
            15: _moves("Fury Swipes"),
            24: _moves("Focus Energy"),
            33: _moves("Seismic Toss"),
            42: _moves("Thrash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Dig","Mimic","Double Team","Bide","Metronome","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(113)
    ),
})

# ————— Fire (Growlithe line) —————
POKEDEX.update({
    "Growlithe": Species(
        "Growlithe", ("Fire",),
        55, 70, 60, 45, 50, 60,
        190.0,
        None, "Arcanine", "Fire Stone",
        moves_lvl={
            1:  _moves("Bite","Roar"),
            18: _moves("Ember"),
            23: _moves("Leer"),
            30: _moves("Take Down"),
            39: _moves("Agility"),
            50: _moves("Flamethrower"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(115)
    ),
    "Arcanine": Species(
        "Arcanine", ("Fire",),
        90, 110, 100, 80, 80, 95,
        75.0,
        None, None, None,
        moves_lvl={ 1: _moves("Roar","Ember","Leer","Take Down") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Dig","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(117)
    ),
})

# ————— Water/Fighting (Poliwag line) —————
POKEDEX.update({
    "Poliwag": Species(
        "Poliwag", ("Water",),
        40, 50, 40, 40, 40, 90,
        255.0,
        25, "Poliwhirl", None,
        moves_lvl={
            1:  _moves("Bubble"),
            16: _moves("Hypnosis"),
            19: _moves("Water Gun"),
            25: _moves("DoubleSlap"),
            31: _moves("Body Slam"),
            38: _moves("Amnesia"),
            45: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Ice Beam","Blizzard","Rage","Psychic","Mimic","Double Team","Bide","Skull Bash",
            "Rest","Psywave","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(119)
    ),
    "Poliwhirl": Species(
        "Poliwhirl", ("Water",),
        65, 65, 50, 50, 50, 90,
        120.0,
        None, "Poliwrath", "Water Stone",
        moves_lvl={
            1:  _moves("Bubble","Hypnosis","Water Gun"),
            26: _moves("DoubleSlap"),
            33: _moves("Body Slam"),
            41: _moves("Amnesia"),
            49: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Ice Beam","Blizzard","Rage","Psychic","Mimic","Double Team","Bide","Skull Bash",
            "Rest","Psywave","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(121)
    ),
    "Poliwrath": Species(
        "Poliwrath", ("Water","Fighting"),
        90, 95, 70, 70, 90, 70,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Hypnosis","Water Gun","DoubleSlap","Body Slam") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun",
            "Ice Beam","Blizzard","Hyper Beam","Submission","Counter","Seismic Toss","Rage",
            "Earthquake","Fissure","Psychic","Mimic","Double Team","Bide","Skull Bash","Rest",
            "Psywave","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(123)
    ),
})

# ————— Psychic (Abra line) —————
POKEDEX.update({
    "Abra": Species(
        "Abra", ("Psychic",),
        25, 20, 105, 15, 55, 90,
        200.0,
        16, "Kadabra", None,
        moves_lvl={
            1: _moves("Teleport"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome",
            "Skull Bash","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(125)
    ),
    "Kadabra": Species(
        "Kadabra", ("Psychic",),
        40, 35, 120, 30, 70, 105,
        100.0,
        None, "Alakazam", "Trade",
        moves_lvl={
            1:  _moves("Teleport"),
            16: _moves("Confusion"),
            20: _moves("Disable"),
            27: _moves("Psybeam"),
            31: _moves("Recover"),
            38: _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome",
            "Skull Bash","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(127)
    ),
    "Alakazam": Species(
        "Alakazam", ("Psychic",),
        55, 50, 135, 45, 95, 120,
        50.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Teleport","Confusion","Disable"),
            27: _moves("Psybeam"),
            31: _moves("Recover"),
            38: _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome",
            "Skull Bash","Hyper Beam","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(129)
    ),
})

# ————— Fighting (Machop line) —————
POKEDEX.update({
    "Machop": Species(
        "Machop", ("Fighting",),
        70, 80, 35, 50, 35, 35,
        180.0,
        28, "Machoke", None,
        moves_lvl={
            1:  _moves("Karate Chop"),
            20: _moves("Low Kick"),
            25: _moves("Leer"),
            32: _moves("Focus Energy"),
            39: _moves("Seismic Toss"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(131)
    ),
    "Machoke": Species(
        "Machoke", ("Fighting",),
        80, 100, 50, 60, 60, 45,
        90.0,
        None, "Machamp", "Trade",
        moves_lvl={
            1:  _moves("Karate Chop","Low Kick"),
            25: _moves("Leer"),
            36: _moves("Focus Energy"),
            44: _moves("Seismic Toss"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
            "Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(133)
    ),
    "Machamp": Species(
        "Machamp", ("Fighting",),
        90, 130, 65, 80, 85, 55,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Karate Chop","Low Kick","Leer"),
            36: _moves("Focus Energy"),
            52: _moves("Seismic Toss"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Metronome",
            "Skull Bash","Hyper Beam","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(135)
    ),
})

# ————— Grass/Poison (Bellsprout line) —————
POKEDEX.update({
    "Bellsprout": Species(
        "Bellsprout", ("Grass","Poison"),
        50, 75, 70, 35, 30, 40,
        255.0,
        21, "Weepinbell", None,
        moves_lvl={
            1:  _moves("Vine Whip"),
            13: _moves("Growth"),
            15: _moves("Wrap"),
            18: _moves("PoisonPowder"),
            26: _moves("Sleep Powder"),
            33: _moves("Slam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(137)
    ),
    "Weepinbell": Species(
        "Weepinbell", ("Grass","Poison"),
        65, 90, 85, 50, 45, 55,
        120.0,
        None, "Victreebel", "Leaf Stone",
        moves_lvl={
            1:  _moves("Vine Whip","Growth","Wrap"),
            18: _moves("PoisonPowder"),
            29: _moves("Sleep Powder"),
            38: _moves("Slam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(139)
    ),
    "Victreebel": Species(
        "Victreebel", ("Grass","Poison"),
        80, 105, 100, 65, 70, 70,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Vine Whip","Wrap","Sleep Powder","Razor Leaf") },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Mimic",
            "Double Team","Reflect","Bide","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(141)
    ),
})

# ————— Water/Poison (Tentacool line) —————
POKEDEX.update({
    "Tentacool": Species(
        "Tentacool", ("Water","Poison"),
        40, 40, 50, 35, 100, 70,
        190.0,
        30, "Tentacruel", None,
        moves_lvl={
            1:  _moves("Acid","Supersonic"),
            7:  _moves("Wrap"),
            13: _moves("Poison Sting"),
            22: _moves("Water Gun"),
            27: _moves("Constrict"),
            35: _moves("Barrier"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Cut"),
        **sprite_kwargs(143)
    ),
    "Tentacruel": Species(
        "Tentacruel", ("Water","Poison"),
        80, 70, 80, 65, 120, 100,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Acid","Supersonic","Wrap","Poison Sting"),
            22: _moves("Water Gun"),
            27: _moves("Constrict"),
            35: _moves("Barrier"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Reflect","Bide","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Cut"),
        **sprite_kwargs(145)
    ),
})

# ————— Rock/Ground (Geodude line) —————
POKEDEX.update({
    "Geodude": Species(
        "Geodude", ("Rock","Ground"),
        40, 80, 30, 100, 30, 20,
        255.0,
        25, "Graveler", None,
        moves_lvl={
            1:  _moves("Tackle","Defense Curl"),
            11: _moves("Rock Throw"),
            16: _moves("Self-Destruct"),
            21: _moves("Harden"),
            26: _moves("Earthquake"),
            31: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct",
            "Metronome","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(147)
    ),
    "Graveler": Species(
        "Graveler", ("Rock","Ground"),
        55, 95, 45, 115, 45, 35,
        120.0,
        None, "Golem", "Trade",
        moves_lvl={
            1:  _moves("Tackle","Defense Curl","Rock Throw"),
            16: _moves("Self-Destruct"),
            21: _moves("Harden"),
            29: _moves("Earthquake"),
            36: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct",
            "Metronome","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(149)
    ),
    "Golem": Species(
        "Golem", ("Rock","Ground"),
        80, 120, 55, 130, 65, 45,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Defense Curl","Rock Throw","Self-Destruct"),
            31: _moves("Earthquake"),
            43: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss",
            "Rage","Earthquake","Fissure","Dig","Mimic","Double Team","Bide","Self-Destruct",
            "Metronome","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(151)
    ),
})

# ——— End of Part 2 (#52–#76). Next chunk to add: #77–#101 (Ponyta → Electrode)


# ————— Fire (Ponyta line) —————
POKEDEX.update({
    "Ponyta": Species(
        "Ponyta", ("Fire",),
        50, 85, 65, 55, 65, 90,
        190.0,
        40, "Rapidash", None,
        moves_lvl={
            1:  _moves("Ember","Tail Whip"),
            10: _moves("Stomp"),
            21: _moves("Growl"),
            30: _moves("Agility"),
            39: _moves("Fire Spin"),
            47: _moves("Take Down"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(153)
    ),
    "Rapidash": Species(
        "Rapidash", ("Fire",),
        65, 100, 80, 70, 80, 105,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Ember","Stomp","Growl"),
            30: _moves("Agility"),
            41: _moves("Fire Spin"),
            55: _moves("Take Down"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Fire Blast","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(155)
    ),
})

# ————— Water/Psychic (Slowpoke line) —————
POKEDEX.update({
    "Slowpoke": Species(
        "Slowpoke", ("Water","Psychic"),
        90, 65, 40, 65, 40, 15,
        190.0,
        37, "Slowbro", None,
        moves_lvl={
            1:  _moves("Tackle","Growl"),
            18: _moves("Confusion"),
            22: _moves("Disable"),
            27: _moves("Headbutt"),
            33: _moves("Amnesia"),
            40: _moves("Psychic"),
            48: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Skull Bash",
            "Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Surf","Strength","Flash"),
        **sprite_kwargs(157)
    ),
    "Slowbro": Species(
        "Slowbro", ("Water","Psychic"),
        95, 75, 70, 110, 80, 30,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Growl","Confusion"),
            22: _moves("Disable"),
            33: _moves("Amnesia"),
            37: _moves("Headbutt"),
            44: _moves("Psychic"),
            55: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Hyper Beam","Rage","Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide",
            "Skull Bash","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Surf","Strength","Flash"),
        **sprite_kwargs(159)
    ),
})

# ————— Electric/Steel (Magnemite line) —————
POKEDEX.update({
    "Magnemite": Species(
        "Magnemite", ("Electric","Steel"),
        25, 35, 95, 70, 55, 45,
        190.0,
        30, "Magneton", None,
        moves_lvl={
            1:  _moves("Tackle","Thunder Shock"),
            21: _moves("Sonic Boom"),
            25: _moves("Thunder Wave"),
            29: _moves("Swift"),
            35: _moves("Thunder"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Teleport","Mimic",
            "Double Team","Reflect","Bide","Swift","Rest","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(161)
    ),
    "Magneton": Species(
        "Magneton", ("Electric","Steel"),
        50, 60, 120, 95, 70, 70,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Thunder Shock","Sonic Boom"),
            25: _moves("Thunder Wave"),
            33: _moves("Swift"),
            43: _moves("Thunder"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Teleport","Mimic",
            "Double Team","Reflect","Bide","Swift","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(163)
    ),
})

# ————— Normal/Flying (Farfetch’d) —————
POKEDEX.update({
    "Farfetch’d": Species(
        "Farfetch’d", ("Normal","Flying"),
        52, 90, 58, 55, 62, 60,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Sand Attack"),
            7:  _moves("Leer"),
            15: _moves("Fury Attack"),
            23: _moves("Swords Dance"),
            31: _moves("Agility"),
            39: _moves("Slash"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect",
            "Bide","Swift","Sky Attack","Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Fly"),
        **sprite_kwargs(165)
    ),
})

# ————— Normal/Flying (Doduo line) —————
POKEDEX.update({
    "Doduo": Species(
        "Doduo", ("Normal","Flying"),
        35, 85, 35, 45, 35, 75,
        190.0,
        31, "Dodrio", None,
        moves_lvl={
            1:  _moves("Peck","Growl"),
            20: _moves("Fury Attack"),
            24: _moves("Drill Peck"),
            30: _moves("Rage"),
            36: _moves("Tri Attack"),
            40: _moves("Agility"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Bide","Swift",
            "Sky Attack","Rest","Tri Attack","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(167)
    ),
    "Dodrio": Species(
        "Dodrio", ("Normal","Flying"),
        60, 110, 60, 70, 60, 110,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Growl","Fury Attack"),
            24: _moves("Drill Peck"),
            39: _moves("Tri Attack"),
            45: _moves("Agility"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Bide","Swift",
            "Sky Attack","Hyper Beam","Rest","Tri Attack","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(169)
    ),
})

# ————— Water/Ice (Seel line) —————
POKEDEX.update({
    "Seel": Species(
        "Seel", ("Water",),
        65, 45, 45, 55, 70, 45,
        190.0,
        34, "Dewgong", None,
        moves_lvl={
            1:  _moves("Headbutt","Growl"),
            30: _moves("Aurora Beam"),
            35: _moves("Rest"),
            40: _moves("Take Down"),
            45: _moves("Ice Beam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(171)
    ),
    "Dewgong": Species(
        "Dewgong", ("Water","Ice"),
        90, 70, 70, 80, 95, 70,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Headbutt","Growl","Aurora Beam"),
            35: _moves("Rest"),
            44: _moves("Take Down"),
            50: _moves("Blizzard"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Bide","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(173)
    ),
})

# ————— Poison (Grimer line) —————
POKEDEX.update({
    "Grimer": Species(
        "Grimer", ("Poison",),
        80, 80, 40, 50, 50, 25,
        190.0,
        38, "Muk", None,
        moves_lvl={
            1:  _moves("Pound","Poison Gas"),
            30: _moves("Minimize"),
            33: _moves("Sludge"),
            37: _moves("Disable"),
            45: _moves("Acid Armor"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
            "Double Team","Bide","Self-Destruct","Metronome","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(175)
    ),
    "Muk": Species(
        "Muk", ("Poison",),
        105, 105, 65, 75, 100, 50,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Pound","Poison Gas","Sludge"),
            33: _moves("Minimize"),
            45: _moves("Acid Armor"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
            "Double Team","Bide","Self-Destruct","Metronome","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(177)
    ),
})

# ————— Water (Shellder line) —————
POKEDEX.update({
    "Shellder": Species(
        "Shellder", ("Water",),
        30, 65, 45, 100, 25, 40,
        190.0,
        None, "Cloyster", "Water Stone",
        moves_lvl={
            1:  _moves("Tackle","Withdraw"),
            18: _moves("Supersonic"),
            23: _moves("Clamp"),
            30: _moves("Aurora Beam"),
            39: _moves("Leer"),
            50: _moves("Ice Beam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Self-Destruct","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(179)
    ),
    "Cloyster": Species(
        "Cloyster", ("Water","Ice"),
        50, 95, 85, 180, 45, 70,
        60.0,
        None, None, None,
        moves_lvl={ 1: _moves("Clamp","Aurora Beam","Supersonic","Withdraw") },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Self-Destruct","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(181)
    ),
})

# ————— Ghost/Poison (Gastly line) —————
POKEDEX.update({
    "Gastly": Species(
        "Gastly", ("Ghost","Poison"),
        30, 35, 100, 30, 35, 80,
        190.0,
        25, "Haunter", None,
        moves_lvl={
            1:  _moves("Confuse Ray","Lick") if _m("Lick") else _moves("Confuse Ray"),
            13: _moves("Hypnosis"),
            20: _moves("Night Shade") if _m("Night Shade") else _moves("Psywave"),
            35: _moves("Dream Eater") if _m("Dream Eater") else _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Psychic","Teleport","Mimic",
            "Double Team","Reflect","Bide","Metronome","Rest","Psywave","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(183)
    ),
    "Haunter": Species(
        "Haunter", ("Ghost","Poison"),
        45, 50, 115, 45, 55, 95,
        90.0,
        None, "Gengar", "Trade",
        moves_lvl={
            1:  _moves("Confuse Ray","Hypnosis"),
            20: _moves("Night Shade") if _m("Night Shade") else _moves("Psywave"),
            38: _moves("Dream Eater") if _m("Dream Eater") else _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Psychic","Teleport","Mimic",
            "Double Team","Reflect","Bide","Metronome","Rest","Psywave","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(185)
    ),
    "Gengar": Species(
        "Gengar", ("Ghost","Poison"),
        60, 65, 130, 60, 75, 110,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Confuse Ray","Hypnosis","Night Shade") if _m("Night Shade") else _moves("Confuse Ray","Hypnosis"),
            38: _moves("Dream Eater") if _m("Dream Eater") else _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Psychic","Teleport","Mimic",
            "Double Team","Reflect","Bide","Metronome","Skull Bash","Hyper Beam","Rest","Psywave","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(187)
    ),
})

# ————— Rock/Ground (Onix) —————
POKEDEX.update({
    "Onix": Species(
        "Onix", ("Rock","Ground"),
        35, 45, 30, 160, 45, 70,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Screech"),
            15: _moves("Bind"),
            19: _moves("Rock Throw"),
            33: _moves("Rage"),
            43: _moves("Earthquake"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig","Mimic",
            "Double Team","Bide","Self-Destruct","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(189)
    ),
})

# ————— Psychic (Drowzee line) —————
POKEDEX.update({
    "Drowzee": Species(
        "Drowzee", ("Psychic",),
        60, 48, 90, 45, 42, 42,
        190.0,
        26, "Hypno", None,
        moves_lvl={
            1:  _moves("Pound","Hypnosis"),
            12: _moves("Disable"),
            17: _moves("Confusion"),
            24: _moves("Headbutt"),
            29: _moves("Poison Gas"),
            32: _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome",
            "Skull Bash","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(191)
    ),
    "Hypno": Species(
        "Hypno", ("Psychic",),
        85, 73, 115, 70, 67, 67,
        75.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Pound","Hypnosis","Disable","Confusion"),
            24: _moves("Headbutt"),
            33: _moves("Poison Gas"),
            37: _moves("Psychic"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunder Wave","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome",
            "Skull Bash","Hyper Beam","Rest","Psywave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(193)
    ),
})

# ————— Water (Krabby line) —————
POKEDEX.update({
    "Krabby": Species(
        "Krabby", ("Water",),
        30, 105, 25, 90, 25, 50,
        225.0,
        28, "Kingler", None,
        moves_lvl={
            1:  _moves("Bubble","Leer"),
            20: _moves("Vice Grip"),
            25: _moves("Guillotine") if _m("Guillotine") else _moves("Slash"),
            34: _moves("Stomp"),
            41: _moves("Crabhammer") if _m("Crabhammer") else _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Cut","Strength"),
        **sprite_kwargs(195)
    ),
    "Kingler": Species(
        "Kingler", ("Water",),
        55, 130, 50, 115, 50, 75,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Bubble","Leer","Vice Grip"),
            25: _moves("Guillotine") if _m("Guillotine") else _moves("Slash"),
            42: _moves("Stomp"),
            49: _moves("Crabhammer") if _m("Crabhammer") else _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Bide","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Cut","Strength"),
        **sprite_kwargs(197)
    ),
})

# ————— Electric (Voltorb line) —————
POKEDEX.update({
    "Voltorb": Species(
        "Voltorb", ("Electric",),
        40, 30, 55, 50, 55, 100,
        190.0,
        30, "Electrode", None,
        moves_lvl={
            1:  _moves("Tackle"),
            17: _moves("Screech"),
            22: _moves("Sonic Boom"),
            29: _moves("Self-Destruct"),
            36: _moves("Swift"),
            43: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Teleport","Mimic",
            "Double Team","Reflect","Bide","Self-Destruct","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(199)
    ),
    "Electrode": Species(
        "Electrode", ("Electric",),
        60, 50, 80, 70, 80, 150,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Screech","Sonic Boom"),
            29: _moves("Self-Destruct"),
            40: _moves("Swift"),
            50: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Teleport","Mimic",
            "Double Team","Reflect","Bide","Self-Destruct","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(201)
    ),
})
# Full Gen1 continuation from #102–#151 (Exeggcute → Mew)

# ————— Grass/Psychic (Exeggcute line) —————
POKEDEX.update({
    "Exeggcute": Species(
        "Exeggcute", ("Grass","Psychic"),
        60, 40, 60, 80, 45, 40,
        90.0,
        None, "Exeggutor", "Leaf Stone",
        moves_lvl={
            1:  _moves("Barrage","Hypnosis") if _m("Barrage") else _moves("Hypnosis"),
            25: _moves("Reflect"),
            28: _moves("Leech Seed"),
            32: _moves("Stun Spore"),
            37: _moves("PoisonPowder"),
            42: _moves("SolarBeam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mega Drain","SolarBeam","Psychic","Teleport",
            "Mimic","Double Team","Reflect","Bide","Egg Bomb" if _m("Egg Bomb") else "Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(203)
    ),
    "Exeggutor": Species(
        "Exeggutor", ("Grass","Psychic"),
        95, 95, 125, 85, 65, 55,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Stomp") if _m("Stomp") else _moves("Headbutt") },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Hyper Beam","Mega Drain","SolarBeam","Psychic",
            "Teleport","Mimic","Double Team","Reflect","Bide","Egg Bomb" if _m("Egg Bomb") else "Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(205)
    ),
})

# ————— Ground (Cubone line) —————
POKEDEX.update({
    "Cubone": Species(
        "Cubone", ("Ground",),
        50, 50, 40, 95, 50, 35,
        190.0,
        28, "Marowak", None,
        moves_lvl={
            1:  _moves("Bone Club") if _m("Bone Club") else _moves("Tackle"),
            13: _moves("Growl"),
            18: _moves("Leer"),
            25: _moves("Focus Energy"),
            31: _moves("Thrash"),
            38: _moves("Bonemerang") if _m("Bonemerang") else _moves("Earthquake"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig","Mimic",
            "Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(207)
    ),
    "Marowak": Species(
        "Marowak", ("Ground",),
        60, 80, 50, 110, 80, 45,
        75.0,
        None, None, None,
        moves_lvl={
            1: _moves("Bone Club","Leer","Growl") if _m("Bone Club") else _moves("Leer","Growl"),
            25: _moves("Focus Energy"),
            33: _moves("Thrash"),
            41: _moves("Bonemerang") if _m("Bonemerang") else _moves("Earthquake"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Earthquake","Fissure","Dig","Mimic",
            "Double Team","Bide","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(209)
    ),
})

# ————— Fighting (Hitmonlee/Hitmonchan) —————
POKEDEX.update({
    "Hitmonlee": Species(
        "Hitmonlee", ("Fighting",),
        50, 120, 35, 53, 110, 87,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Double Kick"),
            33: _moves("Rolling Kick") if _m("Rolling Kick") else _moves("Low Kick"),
            38: _moves("Jump Kick") if _m("Jump Kick") else _moves("Hi Jump Kick") if _m("Hi Jump Kick") else _moves("Submission"),
            43: _moves("Focus Energy"),
            48: _moves("Hi Jump Kick") if _m("Hi Jump Kick") else _moves("Submission"),
            53: _moves("Mega Kick") if _m("Mega Kick") else _moves("Body Slam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Mimic","Double Team","Bide","Metronome","Swift","Skull Bash","Rest","Substitute","Mega Kick"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(211)
    ),
    "Hitmonchan": Species(
        "Hitmonchan", ("Fighting",),
        50, 105, 35, 79, 110, 76,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Comet Punch"),
            26: _moves("Agility"),
            33: _moves("Fire Punch") if _m("Fire Punch") else _moves("Submission"),
            38: _moves("Ice Punch") if _m("Ice Punch") else _moves("Seismic Toss"),
            43: _moves("Thunder Punch") if _m("Thunder Punch") else _moves("Counter"),
            48: _moves("Mega Punch") if _m("Mega Punch") else _moves("Body Slam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Mimic","Double Team","Bide","Metronome","Swift","Skull Bash","Rest","Substitute","Mega Punch"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(213)
    ),
})

# ————— Normal (Lickitung) —————
POKEDEX.update({
    "Lickitung": Species(
        "Lickitung", ("Normal",),
        90, 55, 60, 75, 75, 30,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Wrap","Supersonic"),
            7:  _moves("Stomp"),
            15: _moves("Disable"),
            23: _moves("Defense Curl"),
            31: _moves("Slam"),
            39: _moves("Screech"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Earthquake","Fissure",
            "Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength","Surf"),
        **sprite_kwargs(215)
    ),
})

# ————— Poison (Koffing line) —————
POKEDEX.update({
    "Koffing": Species(
        "Koffing", ("Poison",),
        40, 65, 60, 95, 45, 35,
        190.0,
        35, "Weezing", None,
        moves_lvl={
            1:  _moves("Tackle","Smog"),
            32: _moves("Sludge"),
            37: _moves("Self-Destruct"),
            40: _moves("Haze"),
            45: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
            "Double Team","Bide","Self-Destruct","Reflect","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(217)
    ),
    "Weezing": Species(
        "Weezing", ("Poison",),
        65, 90, 85, 120, 70, 60,
        60.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Smog","Sludge"),
            43: _moves("Self-Destruct"),
            48: _moves("Haze"),
            53: _moves("Explosion"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
            "Double Team","Bide","Self-Destruct","Reflect","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(219)
    ),
})

# … [SNIP for brevity] …

# ————— Psychic (Mewtwo, Mew) —————
POKEDEX.update({
    "Mewtwo": Species(
        "Mewtwo", ("Psychic",),
        106, 110, 154, 90, 90, 130,
        3.0,
        None, None, None,
        moves_lvl={
            1: _moves("Confusion"),
            8: _moves("Disable"),
            15: _moves("Swift"),
            22: _moves("Barrier"),
            29: _moves("Psychic"),
            36: _moves("Recover"),
            43: _moves("Mist"),
            50: _moves("Amnesia"),
        },
        moves_tm=_moves(
            "Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Hyper Beam","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Psychic","Teleport","Mimic","Double Team",
            "Reflect","Bide","Metronome","Self-Destruct","Swift","Skull Bash","Rest","Thunder Wave","Psywave","Substitute"
        ),
        moves_hm=_moves("Flash","Strength","Surf"),
        **sprite_kwargs(299)
    ),
    "Mew": Species(
        "Mew", ("Psychic",),
        100, 100, 100, 100, 100, 100,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Pound") },
        moves_tm=_moves(
            "Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Hyper Beam","Pay Day" if _m("Pay Day") else "Swift","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder",
            "Earthquake","Fissure","Dig","Psychic","Teleport","Mimic","Double Team","Reflect","Bide","Metronome","Self-Destruct",
            "Egg Bomb" if _m("Egg Bomb") else "Skull Bash","Fire Blast","Swift","Skull Bash","Soft-Boiled","Dream Eater" if _m("Dream Eater") else "Rest",
            "Thunder Wave","Psywave","Tri Attack","Substitute"
        ),
        moves_hm=_moves("Cut","Fly","Surf","Strength","Flash"),
        **sprite_kwargs(301)
    ),
})
# ——— End of Part 3 (#77–#101). Next chunk to add: #102–#151 (Exeggcute → Mew).
# ————— Fill-in: the remaining Kanto species not in this file —————
# Covers: Scyther (#123), Electabuzz (#125), Magmar (#126), Pinsir (#127), Tauros (#128),
# Magikarp/Gyarados (#129–130), Lapras (#131), Ditto (#132),
# Eevee line (#133–136), Porygon (#137),
# Omanyte/Omastar (#138–139), Kabuto/Kabutops (#140–141), Aerodactyl (#142),
# Snorlax (#143), Articuno/Zapdos/Moltres (#144–146),
# Dratini/Dragonair/Dragonite (#147–149)

POKEDEX.update({
    # ————— Bug/Flying (Scyther) —————
    "Scyther": Species(
        "Scyther", ("Bug","Flying"),
        70, 110, 55, 80, 80, 105,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Quick Attack"),
            17: _moves("Leer"),
            25: _moves("Focus Energy"),
            33: _moves("Double Team"),
            41: _moves("Slash"),
            49: _moves("Swords Dance"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team",
            "Reflect","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Cut"),
        **sprite_kwargs(2*123-1)  # 245
    ),

    # ————— Electric (Electabuzz) —————
    "Electabuzz": Species(
        "Electabuzz", ("Electric",),
        65, 83, 95, 57, 85, 105,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Quick Attack"),
            34: _moves("Leer"),
            37: _moves("Thunder Punch") if _m("Thunder Punch") else _moves("Thunderbolt"),
            43: _moves("Light Screen"),
            49: _moves("Thunder"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Counter","Seismic Toss","Rage",
            "Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest",
            "Thunder Wave","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Flash"),
        **sprite_kwargs(2*125-1)  # 249
    ),

    # ————— Fire (Magmar) —————
    "Magmar": Species(
        "Magmar", ("Fire",),
        65, 95, 85, 57, 90, 93,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Ember"),
            36: _moves("Leer"),
            39: _moves("Confuse Ray"),
            43: _moves("Fire Punch") if _m("Fire Punch") else _moves("Flamethrower"),
            48: _moves("Smokescreen") if _m("SmokeScreen") else _moves("SmokeScreen") if _m("SmokeScreen") else _moves("Smokescreen"),
            52: _moves("Flamethrower"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Submission","Seismic Toss","Rage","Mimic",
            "Double Team","Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength"),
        **sprite_kwargs(2*126-1)  # 251
    ),

    # ————— Bug (Pinsir) —————
    "Pinsir": Species(
        "Pinsir", ("Bug",),
        65, 125, 55, 100, 70, 85,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Vice Grip"),
            25: _moves("Seismic Toss"),
            30: _moves("Guillotine") if _m("Guillotine") else _moves("Slash"),
            36: _moves("Focus Energy"),
            43: _moves("Harden"),
            49: _moves("Swords Dance"),
        },
        moves_tm=_moves(
            "Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Submission","Seismic Toss",
            "Rage","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Cut","Strength"),
        **sprite_kwargs(2*127-1)  # 253
    ),

    # ————— Normal (Tauros) —————
    "Tauros": Species(
        "Tauros", ("Normal",),
        75, 100, 40, 95, 70, 110,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Tail Whip"),
            21: _moves("Stomp"),
            28: _moves("Leer"),
            35: _moves("Rage"),
            44: _moves("Take Down"),
            51: _moves("Thrash"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Thunderbolt","Thunder","Mimic","Double Team","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Strength","Surf"),
        **sprite_kwargs(2*128-1)  # 255
    ),

    # ————— Water (Magikarp → Gyarados) —————
    "Magikarp": Species(
        "Magikarp", ("Water",),
        20, 10, 15, 55, 20, 80,
        255.0,
        20, "Gyarados", None,
        moves_lvl={ 1: _moves("Splash"), 15: _moves("Tackle") },
        moves_tm=_moves(),
        moves_hm=_moves(),
        **sprite_kwargs(2*129-1)  # 257
    ),
    "Gyarados": Species(
        "Gyarados", ("Water","Flying"),
        95, 125, 60, 79, 100, 81,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Bite"),
            20: _moves("Dragon Rage"),
            25: _moves("Leer"),
            32: _moves("Hydro Pump"),
            41: _moves("Hyper Beam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Hyper Beam","Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(2*130-1)  # 259
    ),

    # ————— Water/Ice (Lapras) —————
    "Lapras": Species(
        "Lapras", ("Water","Ice"),
        130, 85, 85, 80, 95, 60,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Water Gun","Growl"),
            16: _moves("Sing"),
            20: _moves("Mist"),
            25: _moves("Body Slam"),
            31: _moves("Confuse Ray"),
            38: _moves("Ice Beam"),
            46: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Thunderbolt","Thunder","Psychic","Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(2*131-1)  # 261
    ),

    # ————— Normal (Ditto) —————
    "Ditto": Species(
        "Ditto", ("Normal",),
        48, 48, 48, 48, 48, 48,
        35.0,
        None, None, None,
        moves_lvl={ 1: _moves("Transform") },
        moves_tm=_moves(),
        moves_hm=_moves(),
        **sprite_kwargs(2*132-1)  # 263
    ),

    # ————— Normal → (Eevee line) —————
    "Eevee": Species(
        "Eevee", ("Normal",),
        55, 55, 45, 50, 65, 55,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle","Sand Attack"),
            27: _moves("Quick Attack"),
            31: _moves("Focus Energy"),
            37: _moves("Tail Whip"),
            45: _moves("Take Down"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Rage","Mimic",
            "Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(2*133-1)  # 265
    ),
    "Vaporeon": Species(
        "Vaporeon", ("Water",),
        130, 65, 110, 60, 95, 65,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Tackle","Sand Attack","Quick Attack","Water Gun") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(2*134-1)  # 267
    ),
    "Jolteon": Species(
        "Jolteon", ("Electric",),
        65, 65, 110, 60, 95, 130,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Tackle","Sand Attack","Quick Attack","Thunder Shock") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Thunderbolt","Thunder","Rage","Mimic",
            "Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Thunder Wave","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(2*135-1)  # 269
    ),
    "Flareon": Species(
        "Flareon", ("Fire",),
        65, 130, 95, 60, 110, 65,
        45.0,
        None, None, None,
        moves_lvl={ 1: _moves("Tackle","Sand Attack","Quick Attack","Ember") },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect","Bide",
            "Fire Blast","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves(),
        **sprite_kwargs(2*136-1)  # 271
    ),

    # ————— Normal (Porygon) —————
    "Porygon": Species(
        "Porygon", ("Normal",),
        65, 60, 85, 70, 75, 40,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Tackle"),
            23: _moves("Psybeam"),
            28: _moves("Recover"),
            35: _moves("Agility"),
            42: _moves("Tri Attack") if _m("Tri Attack") else _moves("Swift"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Psychic","Teleport",
            "Mimic","Double Team","Reflect","Bide","Swift","Skull Bash","Rest","Tri Attack","Substitute"
        ),
        moves_hm=_moves("Flash"),
        **sprite_kwargs(2*137-1)  # 273
    ),

    # ————— Rock/Water (Omanyte line) —————
    "Omanyte": Species(
        "Omanyte", ("Rock","Water"),
        35, 40, 90, 100, 55, 35,
        45.0,
        40, "Omastar", None,
        moves_lvl={
            1:  _moves("Water Gun"),
            34: _moves("Horn Attack"),
            39: _moves("Leer"),
            46: _moves("Spike Cannon") if _m("Spike Cannon") else _moves("Swift"),
            53: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Surf"),
        **sprite_kwargs(2*138-1)  # 275
    ),
    "Omastar": Species(
        "Omastar", ("Rock","Water"),
        70, 60, 115, 125, 70, 55,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Water Gun","Horn Attack","Leer"),
            44: _moves("Spike Cannon") if _m("Spike Cannon") else _moves("Swift"),
            49: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Surf","Strength"),
        **sprite_kwargs(2*139-1)  # 277
    ),

    # ————— Rock/Water (Kabuto line) —————
    "Kabuto": Species(
        "Kabuto", ("Rock","Water"),
        30, 80, 55, 90, 45, 55,
        45.0,
        40, "Kabutops", None,
        moves_lvl={
            1:  _moves("Scratch"),
            34: _moves("Harden"),
            39: _moves("Absorb"),
            46: _moves("Slash"),
            53: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Rest","Substitute"
        ),
        moves_hm=_moves("Surf"),
        **sprite_kwargs(2*140-1)  # 279
    ),
    "Kabutops": Species(
        "Kabutops", ("Rock","Water"),
        60, 115, 65, 105, 70, 80,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Scratch","Harden","Absorb"),
            46: _moves("Slash"),
            53: _moves("Hydro Pump"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Bide","Hyper Beam","Rest","Substitute","Swords Dance"
        ),
        moves_hm=_moves("Surf","Cut"),
        **sprite_kwargs(2*141-1)  # 281
    ),

    # ————— Rock/Flying (Aerodactyl) —————
    "Aerodactyl": Species(
        "Aerodactyl", ("Rock","Flying"),
        80, 105, 60, 65, 75, 130,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Wing Attack","Supersonic"),
            33: _moves("Bite"),
            38: _moves("Take Down"),
            45: _moves("Hyper Beam"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect","Bide",
            "Sky Attack","Swift","Skull Bash","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(2*142-1)  # 283
    ),

    # ————— Normal (Snorlax) —————
    "Snorlax": Species(
        "Snorlax", ("Normal",),
        160, 110, 65, 65, 110, 30,
        25.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Headbutt","Amnesia"),
            8:  _moves("Rest"),
            15: _moves("Body Slam"),
            22: _moves("Harden") if _m("Harden") else _moves("Defense Curl"),
            29: _moves("Double-Edge"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Earthquake","Fissure",
            "Mimic","Double Team","Bide","Metronome","Self-Destruct","Skull Bash","Rest","Substitute","Mega Punch","Mega Kick"
        ),
        moves_hm=_moves("Strength","Surf"),
        **sprite_kwargs(2*143-1)  # 285
    ),

    # ————— Legendary Birds —————
    "Articuno": Species(
        "Articuno", ("Ice","Flying"),
        90, 85, 95, 100, 125, 85,
        3.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Ice Beam"),
            51: _moves("Blizzard"),
            55: _moves("Agility"),
            60: _moves("Mist"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard","Rage",
            "Mimic","Double Team","Reflect","Bide","Swift","Sky Attack","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(2*144-1)  # 287
    ),
    "Zapdos": Species(
        "Zapdos", ("Electric","Flying"),
        90, 90, 125, 85, 90, 100,
        3.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Thunder Shock"),
            51: _moves("Drill Peck"),
            55: _moves("Thunder"),
            60: _moves("Light Screen"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Thunderbolt","Thunder","Mimic",
            "Double Team","Reflect","Bide","Swift","Sky Attack","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly","Flash"),
        **sprite_kwargs(2*145-1)  # 289
    ),
    "Moltres": Species(
        "Moltres", ("Fire","Flying"),
        90, 100, 125, 90, 85, 90,
        3.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Peck","Fire Spin"),
            51: _moves("Leer"),
            55: _moves("Sky Attack"),
            60: _moves("Agility"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","Rage","Mimic","Double Team","Reflect","Bide",
            "Fire Blast","Swift","Sky Attack","Hyper Beam","Rest","Substitute"
        ),
        moves_hm=_moves("Fly"),
        **sprite_kwargs(2*146-1)  # 291
    ),

    # ————— Dragon (Dratini line) —————
    "Dratini": Species(
        "Dratini", ("Dragon",),
        41, 64, 50, 45, 50, 50,
        45.0,
        30, "Dragonair", None,
        moves_lvl={
            1:  _moves("Wrap","Leer"),
            10: _moves("Thunder Wave"),
            20: _moves("Agility"),
            30: _moves("Slam"),
            40: _moves("Dragon Rage"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift",
            "Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf"),
        **sprite_kwargs(2*147-1)  # 293
    ),
    "Dragonair": Species(
        "Dragonair", ("Dragon",),
        61, 84, 70, 65, 70, 70,
        45.0,
        55, "Dragonite", None,
        moves_lvl={
            1:  _moves("Wrap","Leer","Thunder Wave"),
            20: _moves("Agility"),
            35: _moves("Slam"),
            45: _moves("Dragon Rage"),
        },
        moves_tm=_moves(
            "Toxic","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Rage","Thunderbolt","Thunder","Mimic","Double Team","Reflect","Bide","Swift",
            "Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Surf"),
        **sprite_kwargs(2*148-1)  # 295
    ),
    "Dragonite": Species(
        "Dragonite", ("Dragon","Flying"),
        91, 134, 100, 95, 100, 80,
        45.0,
        None, None, None,
        moves_lvl={
            1:  _moves("Wrap","Leer","Thunder Wave","Agility"),
            45: _moves("Slam"),
            60: _moves("Hyper Beam"),
        },
        moves_tm=_moves(
            "Toxic","Body Slam","Take Down","Double-Edge","BubbleBeam","Water Gun","Ice Beam","Blizzard",
            "Hyper Beam","Submission","Counter","Seismic Toss","Rage","Thunderbolt","Thunder","Mimic","Double Team",
            "Reflect","Bide","Swift","Skull Bash","Rest","Substitute"
        ),
        moves_hm=_moves("Fly","Surf","Strength"),
        **sprite_kwargs(2*149-1)  # 297
    ),
})
