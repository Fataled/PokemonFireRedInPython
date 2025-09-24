from __future__ import annotations
import random
from itertools import chain
from math import floor
from typing import Sequence, get_origin, Iterable, Iterator, List

import pkmnItems
# ---- external registries you already have ----
from pokeDex import *
from pokemonMoves import *

# When u add IVs and EVs here are the formulas

#self.stats["HP"] = floor(((2 * Base + IV + floor(EV/4)) * lv) / 100) + lv + 10
#Stat = floor(((2 * Base + IV + floor(EV/4)) * L) / 100) + 5
#Stat = floor(Stat * NatureModifier)

# --- type chart + constants ---
type_chart = {
    "Normal":  {"Rock": 0.5, "Ghost": 0.0, "Steel": 0.5},
    "Fire":    {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 2.0, "Bug": 2.0, "Rock": 0.5, "Dragon": 0.5, "Steel": 2.0},
    "Water":   {"Fire": 2.0, "Water": 0.5, "Grass": 0.5, "Ground": 2.0, "Rock": 2.0, "Dragon": 0.5},
    "Electric":{"Water": 2.0, "Electric": 0.5, "Grass": 0.5, "Ground": 0.0, "Flying": 2.0, "Dragon": 0.5},
    "Grass":   {"Fire": 0.5, "Water": 2.0, "Grass": 0.5, "Poison": 0.5, "Ground": 2.0, "Flying": 0.5,
                "Bug": 0.5, "Rock": 2.0, "Dragon": 0.5, "Steel": 0.5},
    "Ice":     {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 0.5, "Ground": 2.0, "Flying": 2.0,
                "Dragon": 2.0, "Steel": 0.5},
    "Fighting":{"Normal": 2.0, "Ice": 2.0, "Poison": 0.5, "Flying": 0.5, "Psychic": 0.5,
                "Bug": 0.5, "Rock": 2.0, "Ghost": 0.0, "Dark": 2.0, "Steel": 2.0, "Fairy": 0.5},
    "Poison":  {"Grass": 2.0, "Poison": 0.5, "Ground": 0.5, "Rock": 0.5, "Ghost": 0.5, "Steel": 0.0, "Fairy": 2.0},
    "Ground":  {"Fire": 2.0, "Electric": 2.0, "Grass": 0.5, "Poison": 2.0, "Flying": 0.0, "Bug": 0.5, "Rock": 2.0, "Steel": 2.0},
    "Flying":  {"Electric": 0.5, "Grass": 2.0, "Fighting": 2.0, "Bug": 2.0, "Rock": 0.5, "Steel": 0.5},
    "Psychic": {"Fighting": 2.0, "Poison": 2.0, "Psychic": 0.5, "Dark": 0.0, "Steel": 0.5},
    "Bug":     {"Fire": 0.5, "Fighting": 0.5, "Poison": 0.5, "Flying": 0.5, "Psychic": 2.0,
                "Ghost": 0.5, "Dark": 2.0, "Steel": 0.5, "Fairy": 0.5, "Grass": 2.0},
    "Rock":    {"Fire": 2.0, "Ice": 2.0, "Fighting": 0.5, "Ground": 0.5, "Flying": 2.0, "Bug": 2.0, "Steel": 0.5},
    "Ghost":   {"Normal": 0.0, "Psychic": 2.0, "Ghost": 2.0, "Dark": 0.5},
    "Dragon":  {"Dragon": 2.0, "Steel": 0.5, "Fairy": 0.0},
    "Dark":    {"Fighting": 0.5, "Psychic": 2.0, "Ghost": 2.0, "Dark": 0.5, "Fairy": 0.5},
    "Steel":   {"Fire": 0.5, "Water": 0.5, "Electric": 0.5, "Ice": 2.0, "Rock": 2.0, "Steel": 0.5, "Fairy": 2.0},
    "Fairy":   {"Fire": 0.5, "Fighting": 2.0, "Poison": 0.5, "Dragon": 2.0, "Dark": 2.0, "Steel": 0.5},
}

NATURES = {
    "Hardy":   {"increase": None,      "decrease": None,      "mult": {"up": 1.0, "down": 1.0}},
    "Lonely":  {"increase": "Atk",  "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Brave":   {"increase": "Atk",  "decrease": "Speed",   "mult": {"up": 1.1, "down": 0.9}},
    "Adamant": {"increase": "Atk",  "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Naughty": {"increase": "Atk",  "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Bold":    {"increase": "Def", "decrease": "Atk",  "mult": {"up": 1.1, "down": 0.9}},
    "Docile":  {"increase": None,      "decrease": None,      "mult": {"up": 1.0, "down": 1.0}},
    "Relaxed": {"increase": "Def", "decrease": "Speed",   "mult": {"up": 1.1, "down": 0.9}},
    "Impish":  {"increase": "Def", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Lax":     {"increase": "Def", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Timid":   {"increase": "Speed",   "decrease": "Atk",  "mult": {"up": 1.1, "down": 0.9}},
    "Hasty":   {"increase": "Speed",   "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Serious": {"increase": None,      "decrease": None,      "mult": {"up": 1.0, "down": 1.0}},
    "Jolly":   {"increase": "Speed",   "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Naive":   {"increase": "Speed",   "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Modest":  {"increase": "SpA", "decrease": "Atk",  "mult": {"up": 1.1, "down": 0.9}},
    "Mild":    {"increase": "SpA", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Quiet":   {"increase": "SpA", "decrease": "Speed",   "mult": {"up": 1.1, "down": 0.9}},
    "Bashful": {"increase": None,      "decrease": None,      "mult": {"up": 1.0, "down": 1.0}},
    "Rash":    {"increase": "SpA", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Calm":    {"increase": "SpD", "decrease": "Atk",  "mult": {"up": 1.1, "down": 0.9}},
    "Gentle":  {"increase": "SpD", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Sassy":   {"increase": "SpD", "decrease": "Speed",   "mult": {"up": 1.1, "down": 0.9}},
    "Careful": {"increase": "SpD", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Quirky":  {"increase": None,      "decrease": None,      "mult": {"up": 1.0, "down": 1.0}},
}
DEFAULT_IVS = {"HP": 0, "Atk": 0, "Def": 0, "SpA": 0, "SpD": 0, "Spe": 0}
StatChanges = {"Atk": 0, "Def": 0, "SpA": 0, "SpD": 0, "Spe": 0}

STAT_KEY = {
    "Attack": "Atk",
    "Defense": "Def",
    "Sp. Atk": "SpA",
    "Sp. Def": "SpD",
    "Speed": "Spe",
    "Accuracy": "Acc",
    "Evasion": "Eva",
}
Status_Conditions = {"Burn": False, "Sleep": 0, "Paralyze": 0, "Poison": False, "Frozen": 0, "Flinch": 0, "Confusion": 0}
# e.g. "Lowers target Attack by 1 stage."
EFFECT_RE = re.compile(
    r'^(Raises|Lowers)\s+(user|target)\s+([A-Za-z. ]+)\s+by\s+(\d+)\s+stage',
    re.IGNORECASE
)

STAT_KEYS = ("HP", "Atk", "SpA", "Def", "SpD", "Spe")
levelCap = 100

#--- math ---
def clamp(value, min_value, max_value):
    return max(min(value, max_value), min_value)

def _floor(x: float) -> int:
    return int(x // 1)

def calc_hp(base: int, L: int, IV: int = 0) -> int:
    # HP = floor(((2B + IV + floor(EV/4)) * L) / 100) + L + 10
    return _floor(((2 * base + IV) * L) / 100) + L + 10

def calc_stat(base: int, L: int, IV: int = 0) -> int:
    # Stat = floor( (floor(((2B + IV + floor(EV/4)) * L) / 100) + 5) * nature )
    core = _floor(((2 * base + IV) * L) / 100) + 5
    return _floor(core)

# --- stat recompute uses xp->level ---
def recompute_stats(p) -> None:
    base = getattr(p, "base_stats", {})
    ivs  = getattr(p, "ivs", DEFAULT_IVS)
    L    = p.level_from_xp()  # <-- use your XP-based level

    old_max = getattr(p, "max_hp", None)
    old_hp  = p.stats.get("HP", None) if hasattr(p, "stats") else None

    new_max = calc_hp(base["HP"], L, ivs.get("HP", 0))
    atk = calc_stat(base["Atk"], L, ivs.get("Atk", 0))
    dfn = calc_stat(base["Def"], L, ivs.get("Def", 0))
    spa = calc_stat(base["SpA"], L, ivs.get("SpA", 0))
    spd = calc_stat(base["SpD"], L, ivs.get("SpD", 0))
    spe = calc_stat(base["Spe"], L, ivs.get("Spe", 0))

    if not hasattr(p, "stats") or p.stats is None:
        p.stats = {}

    p.max_hp = new_max
    p.stats.update({"HP": new_max if old_hp is None else old_hp,
                    "Atk": atk, "Def": dfn, "SpA": spa, "SpD": spd, "Spe": spe})

    if old_max and old_hp is not None:
        # noinspection PyTypeChecker
        ratio = max(0.0, min(1.0, old_hp / float(old_max)))
        p.stats["HP"] = max(0, int(round(new_max * ratio)))
    else:
        p.stats["HP"] = new_max

    # optional attribute aliases
   # p.Atk, p.Def, p.SpA, p.SpD, p.Spe = atk, dfn, spa, spd, spe

def level_up(p, gain: int = 1) -> None:
    p.level += gain
    recompute_stats(p)

# ---------- MoveSet ----------
class MoveSet:
    __slots__ = ("_data",)
    MAX = 4

    def __init__(self, moves: Iterable["PokemonMove"] = ()):
        self._data = list(moves)
        if len(self._data) > self.MAX:
            raise ValueError(f"Up to {self.MAX} moves allowed (got {len(self._data)}).")

    def __iter__(self) -> Iterator["PokemonMove"]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __getitem__(self, i: int) -> "PokemonMove":
        return self._data[i]

    def __contains__(self, move: "PokemonMove") -> bool:
        return move in self._data

    def add(self, move: "PokemonMove") -> None:
        if len(self._data) >= self.MAX:
            raise ValueError("Move limit reached. Forget or replace a move first.")
        self._data.append(move)

    def remove(self, index: int) -> "PokemonMove":
        return self._data.pop(index)

    def replace(self, index: int, move: "PokemonMove") -> None:
        self._data[index] = move

    def to_list(self) -> list["PokemonMove"]:
        return list(self._data)

    def to_names(self) -> list[str]:
        return [m.name for m in self._data]

    @classmethod
    def from_names(cls, names: Iterable[str], registry: dict[str, "PokemonMove"]) -> "MoveSet":
        return cls([registry[n] for n in names])


def default_stats() -> dict[str, int]:
    return {}

# ---------- Pokemon ----------
@dataclass(slots=True)
class Pokemon:
    species: "Species"
    xp: int
    frontImg: pygame.Surface
    backImg: pygame.Surface
    shiny: bool = False
    max_hp: int = 0# <-- default so ctor works
    moves: "MoveSet" = field(default_factory=MoveSet)
    base_stats: dict[str, int] = field(default_factory=default_stats)
    stats: dict[str, float] = field(default_factory=default_stats)
    ivs: dict[str, int] = field(default_factory=lambda: DEFAULT_IVS.copy())
    statusConditions: dict[str, bool|int] = field(default_factory=lambda: Status_Conditions.copy())# <-- add ivs
    ability: Optional[str] = None
    nickname: Optional[str] = None
    nature: Optional[str] = None
    effStats: dict[str, float] = field(default_factory=default_stats)
    statChanges: dict[str, int] = field(default_factory=lambda: StatChanges.copy())


    def __post_init__(self):
        if not self.base_stats:
            self.base_stats = dict(self.species.stats())

        normalized: dict[str, int] = {}
        for k, v in self.base_stats.items():
            if k not in STAT_KEYS:
                raise KeyError(f"Unknown stat '{k}'. Use one of {STAT_KEYS}.")
            if not isinstance(v, int) or v < 0:
                raise TypeError(f"Stat '{k}' must be a non-negative int")
            normalized[k] = v
        for k in STAT_KEYS:
            normalized.setdefault(k, 0)
        self.base_stats = normalized

        if self.ability is None and getattr(self.species, "ability", None):
            self.ability = self.species.ability

    @property
    def name(self):
        return self.species.name

    def level_from_xp(self) -> int:
        return min(levelCap, self.xp // 100 + 1)

    def add_xp(self, amount: int) -> None:
        self.xp = max(0, self.xp + amount)

    def xp_to_next_level(self) -> int:
        lvl = self.level_from_xp()
        return 0 if lvl >= levelCap else (lvl * 100) - self.xp

    # noinspection PyTypeChecker
    def apply_nature(self) -> None:  # <-- renamed & mutates
        if not self.nature or self.nature not in NATURES:
            return
        data = NATURES[self.nature]
        up, down = data["increase"], data["decrease"]
        mult_up, mult_down = data["mult"]["up"], data["mult"]["down"]
        # copy then write back to keep consistency
        s = self.stats.copy()
        if up in s:
            s[up] = _floor(s[up] * mult_up)
        if down in s:
            s[down] = _floor(s[down] * mult_down)
        self.stats.update(s)

    def applyStatStages(self, stat: str, stage: int, target: Optional[Pokemon] = None):
        stage = max(-6, min(6, stage))
        num, den = ((2 + stage, 2) if stage >= 0 else (2, 2 - stage))
        if target is None:
            self.effStats[stat] = (self.stats[stat] * num) // den
        target.effStats[stat] = (target.stats[stat] * num) // den

    def tick_status_start_of_turn(self) -> bool:
        """
        Handle start-of-turn effects (e.g., Sleep).
        Returns True if this Pokémon loses its action due to status (e.g., still asleep).
        """

        sleep_left = int(self.statusConditions.get('Sleep', 0) or 0)
        frozen_left = int(self.statusConditions.get('Frozen', 0) or 0)

        if sleep_left > 0:
            sleep_left -= 1
            self.statusConditions['Sleep'] = sleep_left
            print(self.statusConditions['Sleep'])
            # If it just hit 0, it wakes up next turn (this turn is lost)
            return True  # still loses the action this turn

        if frozen_left > 0:
            return True


        return False

    def check_paralysis(self):
        # Apply the full paralysis chance
        if self.statusConditions.get('Paralyze'):
            if random.random() < 0.25:
                print(f"{self.name} is fully paralyzed! It can’t move!")
                return True  # blocked this turn
        return False

    def tick_status_end_of_turn(self) -> None:
        """
        Handle end-of-turn DOT like Burn/Poison and clamp HP to 0+.
        """
        # NOTE: 0.0125 is 1.25% (probably a typo). Many gens use 1/8 (0.125) or 1/16 (0.0625).
        # Keep your value if you want; otherwise pick 0.0625 or 0.125.
        dot = 0.0125
        if self.statusConditions.get('Burn'):
            self.stats['HP'] = int(self.stats['HP'] - dot * self.max_hp)
        if self.statusConditions.get('Poison'):
            self.stats['HP'] = int(self.stats['HP'] - dot * self.max_hp)

        if self.stats['HP'] < 0:
            self.stats['HP'] = 0



# --- creation helper ---
def ranomizeIvs():
    randomIvs = DEFAULT_IVS.copy()
    for i in randomIvs:
        Iv = random.randint(0, 31)
        randomIvs[i] = Iv

    return randomIvs

def createPokemon(name: str, moveset: list[PokemonMove] | MoveSet,
                  nickname: Optional[str] = None, nature: Optional[str] = None, shiny = False) -> Pokemon:
    sp = POKEDEX[name]
    if nature is None:
        nature = random.choice(list(NATURES.keys()))
    ms = moveset if isinstance(moveset, MoveSet) else MoveSet(moveset)

    if not shiny:
        if random.randint(1, 8192) == 1:
            shiny = True

    front = sp.shinyFront if shiny else sp.frontImg
    back = sp.shinyBack if shiny else sp.backImg

    Ivs = ranomizeIvs()

    pkmn = Pokemon(
        species=sp, xp=0, shiny=shiny, frontImg=front, backImg=back, moves=ms,
        nickname=nickname, nature=nature, ivs=Ivs

    )

    recompute_stats(pkmn)     # sets max_hp & stats based on xp->level
    pkmn.apply_nature()
    pkmn.effStats = pkmn.stats # apply nature AFTER base calc
    return pkmn

#--- create wild pokemon ---
def clamp_stage(x: int) -> int:
    return max(-6, min(6, x))

def apply_effect_structured(effect, attacker, target):
    if not isinstance(effect, StageEffect):
        return False
    who = attacker if effect.target == "user" else target
    who.statChanges[effect.stat] = clamp_stage(who.statChanges.get(effect.stat, 0) + effect.delta)
    Pokemon.applyStatStages(attacker, effect.stat, who.statChanges[effect.stat], who)
    return True

def levelup_pool(species, level: int) -> List[Pm.PokemonMove]:
    """All unique level-up moves the species could know at <= level."""
    # collect all moves at levels <= current
    pool = list(chain.from_iterable(
        moves for lvl, moves in species.moves_lvl.items() if lvl <= level
    ))
    # dedupe by move name (PokemonMove isn’t hashable by default)
    seen = set()
    unique: List[Pm.PokemonMove] = []
    for mv in pool:
        if mv.name not in seen:
            unique.append(mv)
            seen.add(mv.name)
    return unique

def pick_random_levelup_moves(species, level: int, k: int = 2, rng: random.Random | None = None) -> List[Pm.PokemonMove]:
    """Pick up to k random moves from the species' level-up learnset available at <= level."""
    pool = levelup_pool(species, level)
    if not pool:
        return []
    r = rng or random
    k = min(k, len(pool))
    return r.sample(pool, k)


def createWildPokemon(name: str, LzZone: int, shiny = False) -> Pokemon:
    sp = POKEDEX[name]
    nature = random.choice(list(NATURES.keys()))



    if not shiny:
        if random.randint(1, 8192) == 1:
            shiny = True

    front = sp.shinyFront if shiny else sp.frontImg
    back = sp.shinyBack if shiny else sp.backImg

    Ivs = ranomizeIvs()

    pkmn = Pokemon(
        species=sp, xp=0,
        shiny=shiny,
        nature=nature,
        frontImg=front, backImg=back,
        ivs=Ivs
    )

    min_xp = LzZone * 100
    max_xp = (LzZone + 10) * 100
    pkmn.add_xp(random.randint(min_xp, max_xp))

    moveset = pick_random_levelup_moves(sp, pkmn.level_from_xp())
    ms = moveset if isinstance(moveset, MoveSet) else MoveSet(moveset)
    pkmn.moves = ms
    for i in range(2):
        ms = random.choice(sp.moves_tm)
        pkmn.moves.add(ms)
    recompute_stats(pkmn)
    pkmn.apply_nature()
    pkmn.effStats = pkmn.stats
    return pkmn

# ---------- Damage helpers ----------
def protect(dmg: float, target: Pokemon):
    target.stats['HP'] += dmg

def recoil(dmg:float, percentage: float) -> float:
    recoilTaken = dmg * percentage
    return recoilTaken

def burnPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Burn'] = True

def paralyzePkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.effStats['Spe'] = int(target.stats['Spe'] * 0.25)

def sleepPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Sleep'] = random.randint(2,5)


def freezePkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Frozen'] = 1

def poisonPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Poison'] = True

def stab_power(move: PokemonMove, attacker: Pokemon) -> float:
    if move.type in attacker.species.types:
        return 2.0 if getattr(attacker, "ability", "") == "Adaptability" else 1.5
    return 1.0


def effectiveness(move: PokemonMove, target: Pokemon,
                  chart=None) -> float:
    if chart is None:
        chart = type_chart
    if not isinstance(target, Pokemon):
        raise TypeError(f"target must be Pokemon, got {type(target).__name__}")
    row = chart.get(move.type, {})
    mult = 1.0
    for def_type in target.species.types:
        mult *= row.get(def_type, 1.0)
    return mult


def damageCalcs(level: int, power: int, A: float, D: float) -> int:
    s1 = floor((2 * level) / 5) + 2
    s2 = floor(s1 * power * A / D)
    s3 = floor(s2 / 50)
    return s3 + 2


def finalDamage(attacker: Pokemon, target: Pokemon, move: PokemonMove) -> int:
    if not isinstance(attacker.moves, MoveSet) or not attacker.moves:
        raise ValueError("attacker.moves must be a non-empty list/tuple of PokemonMove")

    is_physical = (getattr(move, "category", "") == "Physical")
    A = attacker.effStats["Atk"] if is_physical else attacker.effStats["SpA"]
    D = target.effStats["Def"]   if is_physical else target.effStats["SpD"]

    if is_physical and attacker.statusConditions["Burn"] is False and getattr(attacker, "ability", None) != "Guts":
        A = max(1.0, A // 2.0)

    level = attacker.level_from_xp()
    power = getattr(move, "base_power", getattr(move, "power", 0))
    dmg = damageCalcs(level, power, A, D)

    rand = random.randint(85, 100) / 100.0
    stab = stab_power(move, attacker)
    type_mult = effectiveness(move, target)
    crit = random.choices([1.0, 1.5], weights=[0.66, 0.33], k=1)[0]

    modifier = rand * stab * type_mult * crit
    move.power_points  -=1
    if target.statusConditions["Frozen"] and move.type == 'Fire':
        target.statusConditions['Frozen'] = 0

    if not apply_effect_structured(move.effect, attacker, target):
        if isinstance(move.effect, str):
            if "Recoil" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                recoilDmg = recoil(dmg, value)
                attacker.stats['HP'] -= recoilDmg
                attacker.stats['HP'] = int(attacker.stats['HP'])

            elif "Burn" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                burnPkMn(target, value)

            elif "Poison" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                poisonPkMn(target, value)

            elif "Paralyze" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                paralyzePkMn(target, value)

            elif "Sleep" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                sleepPkMn(target, value)

            elif "Freeze" in move.effect:
                s = move.effect
                word, value = s.split(" ")
                word, value = word, float(value)
                freezePkMn(target, value)
        pass

    return max(1, floor(dmg * modifier))


# ---------- Trainer ----------
class Trainer:
    def __init__(self, name: str, party: Sequence[Pokemon], box: Optional[list[Pokemon]] = None, battled: Optional[bool] = False,  battleImg: Optional[pygame.Surface] = None, bag: Optional[dict[pkmnItems.Items, int]] = None) -> None:
        self.name = name
        self.party = party
        self.box = box or []
        self.battled = battled
        self.battleImg = battleImg
        self.bag = bag

    @property
    def party(self) -> list[Pokemon]:
        return self._party

    @party.setter
    def party(self, value: Sequence[Pokemon]) -> None:
        if get_origin(value) is not None:
            raise TypeError("Pass a real sequence of Pokemon instances, not a typing alias.")
        if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
            raise TypeError("party must be a sequence of Pokemon instances")
        seq = list(value)
        for i, p in enumerate(seq):
            if not hasattr(p, "name"):
                raise TypeError(f"party[{i}] missing required Pokemon attributes")
        self._party = seq

    def partySize(self):
        return len(self._party)

    def swap_pokemon(self, idx: int | None = None, interactive: bool = True) -> bool | None:
        if idx is not None:
            if not (0 <= idx < len(self.party)):
                return False
            if self.party[idx].stats["HP"] <= 0:
                return False
            if idx != 0:
                self.party[0], self.party[idx] = self.party[idx], self.party[0]
            return True

        if not interactive:
            for i, p in enumerate(self.party):
                if p.stats["HP"] > 0:
                    if i != 0:
                        self.party[0], self.party[i] = self.party[i], self.party[0]
                    return True
            return False

        # (CLI) interactive fallback
        alive = [(i, p) for i, p in enumerate(self.party) if p.stats["HP"] > 0]
        if not alive:
            print("No Pokémon available!")
            return False

        while True:
            print("\nPick a starting Pokémon:")
            print("0. Cancel")
            for j, (_i, p) in enumerate(alive, start=1):
                print(f"{j}. {p.name} (HP: {p.stats['HP']})")
            raw = input(f"Enter a number 1-{len(alive)} (or q to cancel): ").strip().lower()
            if raw in {"q", "quit"}:
                return False
            try:
                choice = int(raw) - 1
            except ValueError:
                print("Please enter a number.")
                continue
            if not (0 <= choice < len(alive)):
                print("Out of range.")
                continue
            idx = alive[choice][0]
            if idx != 0:
                self.party[0], self.party[idx] = self.party[idx], self.party[0]
            return True

    def add_pokemon(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        self.party.append(pokemon)

    def remove_pokemon(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        self.party.remove(pokemon)

    def move_to_box(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        if pokemon not in self.party:
            raise IndexError(f"pokemon[{pokemon}] not in your party")
        self.box.append(pokemon)
        self.party.remove(pokemon)

    def party_wiped(self) -> bool:
        return not any(p.stats["HP"] > 0 for p in self.party)

    def ai_send_next(self) -> Optional[Pokemon]:
        for i, p in enumerate(self.party):
            if p and p.stats["HP"] > 0:
                self.swap_pokemon(i, False)
                return self.party[0]
        return None

    def evolvePkMn(self):
        """
        Evolve any party mon that meets its level requirement.
        Assumes Species has: evolves_at: Optional[int], evolves_to: Optional[str]
        """
        for p in self.party:
            if isinstance(p.species.evolves_at, int):
                ea = getattr(p.species, "evolves_at", None)
                et = getattr(p.species, "evolves_to", None)
            if isinstance(p.species.evolves_to, str):
                return

            # skip if no level-based evolution
            if ea is None or et is None:
                continue

            if p.level_from_xp() >= ea:
                # preserve current HP ratio
                old_max = p.max_hp if getattr(p, "max_hp", 0) > 0 else None
                old_hp = p.stats.get("HP", None) if getattr(p, "stats", None) else None
                ratio = (old_hp / old_max) if (old_hp is not None and old_max) else 1.0

                # evolve species
                p.species = POKEDEX[et]

                # refresh base_stats if you store them per species
                try:
                    p.base_stats = dict(p.species.stats())
                except Exception:
                    pass

                # recompute stats, then restore HP %
                recompute_stats(p)
                if old_max and old_hp is not None:
                    p.stats["HP"] = max(1, int(round(p.max_hp * max(0.0, min(1.0, ratio)))))

                shiny = p.shiny
                front = POKEDEX[et].shinyFront if shiny else POKEDEX[et].frontImg
                back = POKEDEX[et].shinyBack if shiny else POKEDEX[et].backImg
                p.frontImg = front
                p.backImg = back

    def catchPkMn(self, pokemon: Pokemon, ballChosen: pkmnItems.Items) -> bool | None:
        import gameLogic as Gl
        if Gl.gameState == 'battle':
            return print("You cannot catch another Trainers pokemon... You monster")
        if not ballChosen.itemType == 'pokeball':
            return print(f"not a pokeball, {ballChosen.itemType}")
        catchRate = pokemon.species.catchRate
        pokeball = self.bag.get(ballChosen)
        if pokeball <= 0:
            self.bag[ballChosen] = 0
            return print(f"You have no {ballChosen.name}")
        pokeball -= 1
        self.bag[ballChosen] = pokeball
        rng = catchRate * ballChosen.catchRateModifier
        rng = rng/225.0

        if random.random() < rng:
            if self.partySize() < 6:
                self.add_pokemon(pokemon)
                return True
            else:
                self.move_to_box(pokemon)
                return True
        return False

    def healPkMn(self, potionChosen: pkmnItems.Items, chosenPokemon = 0):
        if not potionChosen.itemType == 'potion':
            return
        if self.bag.get(potionChosen) <= 0:
            self.bag[potionChosen] = 0
            return
        if potionChosen.healPercentage is not None:
            healPercent = potionChosen.healPercentage
            healAmount = (self.party[chosenPokemon].max_hp / healPercent) * 100
            self.party[chosenPokemon].stats["HP"] += healAmount
            self.party[chosenPokemon].stats['HP'] = clamp(self.party[chosenPokemon].stats["HP"], 0, self.party[chosenPokemon].max_hp)
            self.bag[potionChosen] -=1
        healAmount = potionChosen.healValue
        self.party[chosenPokemon].stats["HP"] += healAmount
        self.party[chosenPokemon].stats['HP'] = clamp(self.party[chosenPokemon].stats["HP"], 0, max_value=self.party[chosenPokemon].max_hp)
        self.bag[potionChosen] -= 1

    def revivePkMn(self, reviveChosen: pkmnItems.Items, chosenPokemon: int):
        if not reviveChosen.itemType == 'revive':
            return
        if self.bag.get(reviveChosen) <= 0:
            self.bag[reviveChosen] = 0
            return
        if not self.party[chosenPokemon].stats["HP"] == 0:
            return
        if reviveChosen.name == 'Max Revive':
            self.party[chosenPokemon].stats["HP"] = self.party[chosenPokemon].max_hp
            self.bag[reviveChosen] -= 1
        self.party[chosenPokemon].stats["HP"] = int(self.party[chosenPokemon].max_hp * 0.5)
        self.bag[reviveChosen] -= 1

def check_if_pokemon_ded(pokemon: Pokemon, trainer: Trainer) -> Pokemon:
    if pokemon.stats["HP"] <= 0:
        print(f"{pokemon.name} has no more HP.")
        trainer.swap_pokemon(None, False)
        check_if_pokemon_ded(trainer.party[0], trainer)
    return pokemon


def did_party_die(trainer: Trainer) -> bool:
    party = [p for p in getattr(trainer, "party", []) if p is not None]
    if not party:
        return True
    any_alive = any(p.stats["HP"] > 0 for p in party)
    if not any_alive:
        return True
    if party[0].stats["HP"] <= 0:
        check_if_pokemon_ded(party[0], trainer)
    return False


# ---------- Battle containers (pure logic; no UI calls) ----------
@dataclass(slots=True)
class trainerBattle:
    user: Trainer
    opponent: Trainer

    def __post_init__(self):
        if not isinstance(self.user, Trainer):
            raise TypeError(f"{self.user} must be a Trainer")
        if not isinstance(self.opponent, Trainer):
            raise TypeError(f"{self.opponent} must be a Trainer")
        if len(self.user.party) <= 0:
            raise ValueError("User must have at least 1 Pokémon")

    def pick_starters(self) -> tuple[Pokemon, Pokemon]:
        current = self.user.party[0]
        ai_idx = random.randrange(len(self.opponent.party))
        self.opponent.swap_pokemon(ai_idx, interactive=False)
        enemy = self.opponent.party[0]
        return current, enemy


@dataclass(slots=True)
class pokemonBattle:
    user: Trainer
    opponent: Pokemon

    def __post_init__(self):
        if not isinstance(self.user, Trainer):
            raise TypeError(f"{self.user} must be a Trainer")
        if not isinstance(self.opponent, Pokemon):
            raise TypeError(f"{self.opponent} must be a Pokemon")
        if len(self.user.party) <= 0:
            raise ValueError("User must have at least 1 Pokémon")
