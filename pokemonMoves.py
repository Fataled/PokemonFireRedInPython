from __future__ import annotations


from collections.abc import Callable
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class StageEffect:
    target: str
    stat: str
    delta: int
    chance = 100.0
    complexEffect: Optional[Callable[...]] = None

SelfAtkLower = StageEffect('self', 'Atk', -1)
OpponentAtkLower = StageEffect('target', 'Atk', -1)
SelfDefLower = StageEffect('self', 'Def', -1)
OpponentDefLower = StageEffect('target', 'Def', -1)
SelfSpALower = StageEffect('self', 'SpA', -1)
OpponentSpALower = StageEffect('target', 'SpA', -1)
SelfSpDLower = StageEffect('self', 'SpD', -1)
OpponentSpDLower = StageEffect('target', 'SpD', -1)

SelfAtkRaise = StageEffect('self', 'Atk', +1)
OpponentAtkRaise = StageEffect('target', 'Atk', +1)
SelfDefRaise = StageEffect('self', 'Def', +1)
OpponentDefRaise = StageEffect('target', 'Def', +1)
SelfSpARaise = StageEffect('self', 'SpA', +1)
OpponentSpARaise = StageEffect('target', 'SpA', +1)
SelfSpDRaise = StageEffect('self', 'SpD', +1)
OpponentSpDRaise = StageEffect('target', 'SpD', +1)

SharpSelfAtkLower = StageEffect('self', 'Atk', -2)
SharpOpponentAtkLower = StageEffect('target', 'Atk', -2)
SharpSelfDefLower = StageEffect('self', 'Def', -2)
SharpOpponentDefLower = StageEffect('target', 'Def', -2)
SharpSelfSpALower = StageEffect('self', 'SpA', -2)
SharpOpponentSpALower = StageEffect('target', 'SpA', -2)
SharpSelfSpDLower = StageEffect('self', 'SpD', -2)
SharpOpponentSpDLower = StageEffect('target', 'SpD', -2)

SharpSelfAtkRaise = StageEffect('self', 'Atk', +2)
SharpOpponentAtkRaise = StageEffect('target', 'Atk', +2)
SharpSelfDefRaise = StageEffect('self', 'Def', +2)
SharpOpponentDefRaise = StageEffect('target', 'Def', +2)
SharpSelfSpARaise = StageEffect('self', 'SpA', +2)
SharpOpponentSpARaise = StageEffect('target', 'SpA', +2)
SharpSelfSpDRaise = StageEffect('self', 'SpD', +2)
SharpOpponentSpDRaise = StageEffect('target', 'SpD', +2)




@dataclass(slots=True)
class PokemonMove:
    name: str
    type: str                     # single type
    category: str                 # "Physical" | "Special" | "Status"
    base_power: int               # 0 for "Status" moves
    accuracy: int                 # percent (0–100)
    power_points: int
    max_pp: int
    effect: Optional[str| StageEffect] = None

    def __post_init__(self):
        self.type = self.type.capitalize()
        for stat in ("base_power", "accuracy", "power_points"):
            value = getattr(self, stat)
            if not isinstance(value, int):
                raise TypeError(f"{stat} must be int, got {type(value).__name__}")
            if value < 0:
                raise ValueError(f"{stat} must be non-negative")

    # Optional: a small helper if you like shorter lines
def M(name, typ, cat, bp, acc, pp, maxpp, eff=None):
    return PokemonMove(name, typ, cat, bp, acc, pp, maxpp, eff, )

MOVES = {
    # --- Normal-type (and a few status) ---
    "Tackle":        M("Tackle", "Normal", "Physical", 40, 100, 35, 35),
    "Growl":         M("Growl", "Normal", "Status",    0, 100, 40, 40, OpponentAtkLower),
    "Tail Whip":     M("Tail Whip", "Normal", "Status",0, 100, 30, 30, OpponentAtkLower),
    "Leer":          M("Leer", "Normal", "Status",     0, 100, 30, 30, OpponentAtkLower),
    "Rage":          M("Rage", "Normal", "Physical",  20, 100, 20, 20, "Locks move; boosts user's Attack on hit when damaged."),
    "Body Slam":     M("Body Slam", "Normal", "Physical", 85, 100, 15, 15, "30% chance to paralyze."),
    "Take Down":     M("Take Down", "Normal", "Physical", 90,  85, 20, 20, "Recoil 0.25"),
    "Double-Edge":   M("Double-Edge", "Normal", "Physical", 120, 100, 15, 15, "Recoil 0.33"),
    "Mimic":         M("Mimic", "Normal", "Status",    0, 100, 10, 10, "Copies the target's last move."),
    "Double Team":   M("Double Team", "Normal", "Status", 0, 100, 15, 15, "Raises user's evasion by 1 stage."),
    "Bide":          M("Bide", "Normal", "Physical",   0, 100, 10, 10, "Stores damage 2 turns, then releases double."),
    "Rest":          M("Rest", "Psychic", "Status",    0, 100, 10, 10, "User sleeps 2 turns; fully heals."),
    "Substitute":    M("Substitute", "Normal", "Status", 0, 100, 10, 10, "Creates a decoy at 25% max HP."),
    "Skull Bash":    M("Skull Bash", "Normal", "Physical", 130, 100, 10, 10, "Charges turn 1; hits turn 2; raises Defense on charge."),
    "Hyper Beam":    M("Hyper Beam", "Normal", "Physical", 150,  90, 5,  5,  "Recharge next turn."),
    "Swift":         M("Swift", "Normal", "Special",   60, 100, 20, 20, "Never misses."),
    "Swords Dance":  M("Swords Dance", "Normal", "Status", 0, 100, 20, 20, SharpSelfAtkRaise),
    "Counter":       M("Counter", "Fighting", "Physical", 0, 100, 20, 20, "Returns double the damage of the last Normal/Fighting hit."),
    "Seismic Toss":  M("Seismic Toss", "Fighting", "Physical", 0, 100, 20, 20, "Deals damage equal to user's level."),

    # --- Grass ---
    "Leech Seed":    M("Leech Seed", "Grass", "Status", 0,  90, 10, 10, "Seeds target; drains 1/8 HP each turn."),
    "Vine Whip":     M("Vine Whip", "Grass", "Physical", 45, 100, 25, 25),
    "PoisonPowder":  M("PoisonPowder", "Poison", "Status", 0, 75, 35, 35, "Poisons target."),
    "Razor Leaf":    M("Razor Leaf", "Grass", "Physical", 55, 95, 25, 25, "High critical-hit ratio."),
    "Growth":        M("Growth", "Normal", "Status",    0, 100, 20, 20, SelfSpARaise),
    "Sleep Powder":  M("Sleep Powder", "Grass", "Status", 0, 75, 15, 15, "Puts target to sleep."),
    "SolarBeam":     M("SolarBeam", "Grass", "Special", 120, 100, 10, 10, "Charges turn 1; hits turn 2 (no charge in sun)."),
    "Mega Drain":    M("Mega Drain", "Grass", "Special", 40, 100, 15, 15, "Heals 50% of damage dealt."),

    # --- Fire ---
    "Ember":         M("Ember", "Fire", "Special", 40, 100, 25, 25, "10% chance to burn."),
    "Flamethrower":  M("Flamethrower", "Fire", "Special", 90, 100, 15, 15, "10% chance to burn."),
    "Fire Spin":     M("Fire Spin", "Fire", "Special", 35,  85, 15, 15, "Traps target for 4–5 turns."),
    "Fire Blast":    M("Fire Blast", "Fire", "Special", 110, 85, 5,  5,  "10% chance to burn."),
    "Dragon Rage":   M("Dragon Rage", "Dragon", "Special", 0, 100, 10, 10, "Always deals 40 HP damage."),

    # --- Water/Ice ---
    "Bubble":        M("Bubble", "Water", "Special", 40, 100, 30, 30, "10% chance to lower Speed."),
    "Water Gun":     M("Water Gun", "Water", "Special", 40, 100, 25, 25),
    "BubbleBeam":    M("BubbleBeam", "Water", "Special", 65, 100, 20, 20, "10% chance to lower Speed."),
    "Hydro Pump":    M("Hydro Pump", "Water", "Special", 110, 80, 5,  5),
    "Ice Beam":      M("Ice Beam", "Ice", "Special", 90, 100, 10, 10, "10% chance to freeze."),
    "Blizzard":      M("Blizzard", "Ice", "Special", 110, 70, 5,  5,  "10% chance to freeze."),
    "Surf":          M("Surf", "Water", "Special", 90, 100, 15, 15),

    # --- Ground/Rock/Flying ---
    "Dig":           M("Dig", "Ground", "Physical", 80, 100, 10, 10, "Digs turn 1; hits turn 2."),
    "Earthquake":    M("Earthquake", "Ground", "Physical", 100, 100, 10, 10),
    "Fissure":       M("Fissure", "Ground", "Physical", 0,  30, 5,  5,  "OHKO if it hits."),
    "Fly":           M("Fly", "Flying", "Physical", 90,  95, 15, 15, "Flies turn 1; hits turn 2."),
    "Cut":           M("Cut", "Normal", "Physical", 50,  95, 30, 30),
    "Strength":      M("Strength", "Normal", "Physical", 80, 100, 15, 15),

    # --- Dark/Poison/Fighting, etc. ---
    "Bite":          M("Bite", "Dark", "Physical", 60, 100, 25, 25, "30% chance to make target flinch."),
    "Toxic":         M("Toxic", "Poison", "Status",  0,  90, 10, 10, "Badly poisons target."),
}


