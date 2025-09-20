from __future__ import annotations

import random
from dataclasses import dataclass, field
from math import floor
from typing import Sequence, get_origin, Iterable, Iterator, Optional, Dict

# ---- external registries you already have ----
from pokeDex import *
from pokemonMoves import *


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

STAT_KEYS = ("HP", "Atk", "SpA", "Def", "SpD", "Speed")
levelCap = 100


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
    species: Species
    max_hp: int
    xp: int
    burned: bool
    moves: MoveSet = field(default_factory=MoveSet)
    stats: dict[str, int] = field(default_factory=default_stats)
    ability: Optional[str] = None
    nickname: Optional[str] = None
    nature: Optional[str] = None

    def __post_init__(self):
        if not self.stats:
            self.stats = dict(self.species.stats())

        normalized: dict[str, int] = {}
        for k, v in self.stats.items():
            if k not in STAT_KEYS:
                raise KeyError(f"Unknown stat '{k}'. Use one of {STAT_KEYS}.")
            if not isinstance(v, int) or v < 0:
                raise TypeError(f"Stat '{k}' must be a non-negative int")
            normalized[k] = v
        for k in STAT_KEYS:
            normalized.setdefault(k, 0)
        self.stats = normalized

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
        lvl = Pokemon.level_from_xp(self)
        if lvl >= levelCap:
            return 0
        return (lvl * 100) - self.xp

    def apply_nature(self) -> dict[str, int]:
        if not self.nature or self.nature not in NATURES:
            return self.stats.copy()
        data = NATURES[self.nature]
        up, down = data["increase"], data["decrease"]
        mult_up, mult_down = data["mult"]["up"], data["mult"]["down"]
        out = self.stats.copy()
        if up and up in out:
            out[up] = floor(out[up] * mult_up)
        if down and down in out:
            out[down] = floor(out[down] * mult_down)
        return out


def createPokemon(name: str, moveset: list[PokemonMove] | MoveSet,
                  nickname: Optional[str] = None, nature: Optional[str] = None) -> Pokemon:
    sp = POKEDEX[name]
    if nature is None:
        nature = random.choice(list(NATURES.keys()))
    ms = moveset if isinstance(moveset, MoveSet) else MoveSet(moveset)
    return Pokemon(species=sp, max_hp=sp.base_hp, xp=0, burned=False,
                   moves=ms, nickname=nickname, nature=nature)


def createWildPokemon(name: str) -> Pokemon:
    sp = POKEDEX[name]
    nature = random.choice(list(NATURES.keys()))
    moveset = random.sample(sp.moves_level, 4)
    ms = moveset if isinstance(moveset, MoveSet) else MoveSet(moveset)
    xp = random.randint(0, 700)
    return Pokemon(species=sp, max_hp=sp.base_hp, xp=xp, burned=False, moves=ms, nature=nature)


# ---------- Damage helpers ----------
def stab_power(move: PokemonMove, attacker: Pokemon) -> float:
    if move.type in attacker.species.types:
        return 2.0 if getattr(attacker, "ability", "") == "Adaptability" else 1.5
    return 1.0


def effectiveness(move: PokemonMove, target: Pokemon,
                  chart: Dict[str, Dict[str, float]] = type_chart) -> float:
    if not isinstance(target, Pokemon):
        raise TypeError(f"target must be Pokemon, got {type(target).__name__}")
    row = chart.get(move.type, {})
    mult = 1.0
    for def_type in target.species.types:
        mult *= row.get(def_type, 1.0)
    return mult


def damageCalcs(level: int, power: int, A: int, D: int) -> int:
    s1 = floor((2 * level) / 5) + 2
    s2 = floor(s1 * power * A / D)
    s3 = floor(s2 / 50)
    return s3 + 2


def finalDamage(attacker: Pokemon, target: Pokemon, move: PokemonMove) -> int:
    if not isinstance(attacker.moves, MoveSet) or not attacker.moves:
        raise ValueError("attacker.moves must be a non-empty list/tuple of PokemonMove")

    is_physical = (getattr(move, "category", "") == "Physical")
    A = attacker.stats["Atk"] if is_physical else attacker.stats["SpA"]
    D = target.stats["Def"]   if is_physical else target.stats["SpD"]

    if is_physical and getattr(attacker, "burned", False) and getattr(attacker, "ability", None) != "Guts":
        A = max(1, A // 2)

    level = attacker.level_from_xp()
    power = getattr(move, "base_power", getattr(move, "power", 0))
    dmg = damageCalcs(level, power, A, D)

    rand = random.randint(85, 100) / 100.0
    stab = stab_power(move, attacker)
    type_mult = effectiveness(move, target)
    crit = random.choices([1.0, 1.5], weights=[0.66, 0.33], k=1)[0]

    modifier = rand * stab * type_mult * crit
    move.power_points  -=1
    return max(1, floor(dmg * modifier))


# ---------- Trainer ----------
class Trainer:
    def __init__(self, name: str, party: Sequence[Pokemon], box: Optional[list[Pokemon]] = None, battled: Optional[bool] = False):
        self.name = name
        self.party = party
        self.box = box or []
        self.battled = battled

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
