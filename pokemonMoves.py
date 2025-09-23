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
    "Rest":          M("Rest", "Psychic", "Status",    0, 100, 10, 10, "Sleep 2."),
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
    "PoisonPowder":  M("Poison Powder", "Poison", "Status", 0, 75, 35, 35, "Poisons 1"),
    "Razor Leaf":    M("Razor Leaf", "Grass", "Physical", 55, 95, 25, 25, "High critical-hit ratio."),
    "Growth":        M("Growth", "Normal", "Status",    0, 100, 20, 20, SelfSpARaise),
    "Sleep Powder":  M("Sleep Powder", "Grass", "Status", 0, 75, 15, 15, "Sleep 2."),
    "SolarBeam":     M("SolarBeam", "Grass", "Special", 120, 100, 10, 10, "Charges turn 1; hits turn 2 (no charge in sun)."),
    "Mega Drain":    M("Mega Drain", "Grass", "Special", 40, 100, 15, 15, "Heals 50% of damage dealt."),

    # --- Fire ---
    "Ember":         M("Ember", "Fire", "Special", 40, 100, 25, 25, "Burn 1"),
    "Flamethrower":  M("Flamethrower", "Fire", "Special", 90, 100, 15, 15, "10% chance to burn."),
    "Fire Spin":     M("Fire Spin", "Fire", "Special", 35,  85, 15, 15, "Traps target for 4–5 turns."),
    "Fire Blast":    M("Fire Blast", "Fire", "Special", 110, 85, 5,  5,  "10% chance to burn."),
    "Dragon Rage":   M("Dragon Rage", "Dragon", "Special", 0, 100, 10, 10, "Always deals 40 HP damage."),

    # --- Water/Ice ---
    "Bubble":        M("Bubble", "Water", "Special", 40, 100, 30, 30, "10% chance to lower Speed."),
    "Water Gun":     M("Water Gun", "Water", "Special", 40, 100, 25, 25),
    "BubbleBeam":    M("BubbleBeam", "Water", "Special", 65, 100, 20, 20, "10% chance to lower Speed."),
    "Hydro Pump":    M("Hydro Pump", "Water", "Special", 110, 80, 5,  5),
    "Ice Beam":      M("Ice Beam", "Ice", "Special", 90, 100, 10, 10, "Freeze 0.1"),
    "Blizzard":      M("Blizzard", "Ice", "Special", 110, 70, 5,  5,  "Freeze 0.1"),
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
# ------------------------------------------------------------
# MOVES: standardize status strings and add all missing moves
# ------------------------------------------------------------
MOVES.update({
    # --- Core fixes to existing entries (status format) ---
    "Body Slam":     M("Body Slam", "Normal", "Physical", 85, 100, 15, 15, "Paralyze 0.30"),
    "PoisonPowder":  M("Poison Powder", "Poison", "Status", 0, 75, 35, 35, "Poison 1.0"),
    "Sleep Powder":  M("Sleep Powder", "Grass", "Status", 0, 75, 15, 15, "Sleep 1.0"),
    "Ember":         M("Ember", "Fire", "Special", 40, 100, 25, 25, "Burn 0.10"),
    "Flamethrower":  M("Flamethrower", "Fire", "Special", 90, 100, 15, 15, "Burn 0.10"),
    "Fire Blast":    M("Fire Blast", "Fire", "Special", 110, 85, 5, 5, "Burn 0.10"),
    "Ice Beam":      M("Ice Beam", "Ice", "Special", 90, 100, 10, 10, "Freeze 0.10"),
    "Blizzard":      M("Blizzard", "Ice", "Special", 110, 70, 5, 5, "Freeze 0.10"),
    "Rest":          M("Rest", "Psychic", "Status", 0, 100, 10, 10, "Sleep 1.0"),  # self-sleep, you can handle duration elsewhere

    # --- Early-game bug & status kit ---
    "String Shot":   M("String Shot", "Bug", "Status",    0, 95, 40, 40, "Lowers target Speed by 1."),
    "Harden":        M("Harden", "Normal", "Status",      0, 100, 30, 30, SelfDefRaise),
    "Confusion":     M("Confusion", "Psychic", "Special", 50, 100, 25, 25, "Confuse 0.10"),
    "Supersonic":    M("Supersonic", "Normal", "Status",  0, 55, 20, 20, "Confuse 1.0"),
    "Psybeam":       M("Psybeam", "Psychic", "Special",   65, 100, 20, 20, "Confuse 0.10"),
    "Poison Sting":  M("Poison Sting", "Poison", "Physical", 15, 100, 35, 35, "Poison 0.30"),
    "Stun Spore":    M("Stun Spore", "Grass", "Status",   0, 75, 30, 30, "Paralyze 1.0"),
    "Leech Life":    M("Leech Life", "Bug", "Physical",   80, 100, 10, 10, "Heals 0.50"),

    # --- Bird lines (Pidgey / Spearow) ---
    "Gust":          M("Gust", "Flying", "Special",       40, 100, 35, 35),
    "Sand Attack":   M("Sand Attack", "Normal", "Status", 0, 100, 15, 15, "Lowers target Accuracy by 1."),
    "Quick Attack":  M("Quick Attack", "Normal", "Physical", 40, 100, 30, 30, "Priority 1"),
    "Whirlwind":     M("Whirlwind", "Normal", "Status",   0, 100, 20, 20, "Force switch / end wild battle"),
    "Wing Attack":   M("Wing Attack", "Flying", "Physical", 60, 100, 35, 35),
    "Agility":       M("Agility", "Psychic", "Status",    0, 100, 30, 30, "Sharply raises user Speed"),
    "Mirror Move":   M("Mirror Move", "Flying", "Status", 0, 100, 20, 20, "Uses target's last move"),
    "Peck":          M("Peck", "Flying", "Physical",      35, 100, 35, 35),
    "Fury Attack":   M("Fury Attack", "Normal", "Physical", 15, 85, 20, 20, "Hits 2-5 times"),
    "Drill Peck":    M("Drill Peck", "Flying", "Physical", 80, 100, 20, 20),
    "Sky Attack":    M("Sky Attack", "Flying", "Physical", 140, 90, 5, 5, "Flinch 0.30"),

    # --- Rattata line extra moves ---
    "Hyper Fang":    M("Hyper Fang", "Normal", "Physical", 80, 90, 15, 15),
    "Super Fang":    M("Super Fang", "Normal", "Physical", 0, 90, 10, 10, "Halves target current HP"),
    "Focus Energy":  M("Focus Energy", "Normal", "Status", 0, 100, 30, 30, "Raises user crit rate"),

    # --- Ekans / Arbok ---
    "Wrap":          M("Wrap", "Normal", "Physical",      15, 90, 20, 20, "Traps 4-5 turns"),
    "Glare":         M("Glare", "Normal", "Status",       0, 100, 30, 30, "Paralyze 1.0"),
    "Screech":       M("Screech", "Normal", "Status",     0, 85, 40, 40, SharpOpponentDefLower),
    "Acid":          M("Acid", "Poison", "Special",       40, 100, 30, 30, "Lower Defense 0.10"),

    # --- Pikachu / Raichu (Electric) ---
    "Thunder Shock": M("Thunder Shock", "Electric", "Special", 40, 100, 30, 30, "Paralyze 0.10"),
    "Thunder Wave":  M("Thunder Wave", "Electric", "Status",   0, 90, 20, 20, "Paralyze 1.0"),
    "Thunderbolt":   M("Thunderbolt", "Electric", "Special",   90, 100, 15, 15, "Paralyze 0.10"),
    "Thunder":       M("Thunder", "Electric", "Special",       110, 70, 10, 10, "Paralyze 0.10"),

    # --- Sandshrew / Sandslash ---
    "Slash":         M("Slash", "Normal", "Physical",     70, 100, 20, 20, "High crit"),
    "Fury Swipes":   M("Fury Swipes", "Normal", "Physical", 18, 80, 15, 15, "Hits 2-5 times"),

    # --- Nidoran families ---
    "Horn Attack":   M("Horn Attack", "Normal", "Physical", 65, 100, 25, 25),
    "Double Kick":   M("Double Kick", "Fighting", "Physical", 30, 100, 30, 30, "Hits twice"),
    "Horn Drill":    M("Horn Drill", "Normal", "Physical", 0, 30, 5, 5, "OHKO 1.0"),
    "Thrash":        M("Thrash", "Normal", "Physical",    120, 100, 10, 10, "Rampage 2-3 turns; then Confuse 1.0"),

    # --- Clefairy / Wigglytuff kits ---
    "Pound":         M("Pound", "Normal", "Physical",     40, 100, 35, 35),
    "Sing":          M("Sing", "Normal", "Status",        0, 55, 15, 15, "Sleep 1.0"),
    "DoubleSlap":    M("DoubleSlap", "Normal", "Physical", 15, 85, 10, 10, "Hits 2-5 times"),
    "Minimize":      M("Minimize", "Normal", "Status",    0, 100, 10, 10, "Sharply raises Evasion"),
    "Metronome":     M("Metronome", "Normal", "Status",   0, 100, 10, 10, "Uses random move"),
    "Defense Curl":  M("Defense Curl", "Normal", "Status",0, 100, 40, 40, SelfDefRaise),
    "Light Screen":  M("Light Screen", "Psychic", "Status", 0, 100, 30, 30, "Halves special damage 5 turns"),
    "Soft-Boiled":   M("Soft-Boiled", "Normal", "Status", 0, 100, 10, 10, "Heals 0.50"),
    "Tri Attack":    M("Tri Attack", "Normal", "Special", 80, 100, 10, 10),

    # --- Vulpix / Ninetales ---
    "Roar":          M("Roar", "Normal", "Status",        0, 100, 20, 20, "Force switch / end wild battle"),
    "Confuse Ray":   M("Confuse Ray", "Ghost", "Status",  0, 100, 10, 10, "Confuse 1.0"),

    # --- Jigglypuff / Wigglytuff ---
    "Disable":       M("Disable", "Normal", "Status",     0, 55, 20, 20, "Disables a random move"),

    # --- Zubat / Golbat | Venonat / Venomoth | Oddish line ---
    "Haze":          M("Haze", "Ice", "Status",           0, 100, 30, 30, "Clear stat changes and effects"),
    "Absorb":        M("Absorb", "Grass", "Special",      20, 100, 25, 25, "Heals 0.50"),
    "Petal Dance":   M("Petal Dance", "Grass", "Special", 120, 100, 10, 10, "Rampage 2-3 turns; then Confuse 1.0"),
    "Spore":         M("Spore", "Grass", "Status",        0, 100, 15, 15, "Sleep 1.0"),

    # --- Diglett / Dugtrio & commons ---
    "Scratch":       M("Scratch", "Normal", "Physical",   40, 100, 35, 35),

    # --- Beedrill specifics ---  # (alias)
    "Twineedle":     M("Twineedle", "Bug", "Physical",    25, 100, 20, 20, "Hits twice; Poison 0.20"),
    "Pin Missile":   M("Pin Missile", "Bug", "Physical",  25, 95, 20, 20, "Hits 2-5 times"),
})



