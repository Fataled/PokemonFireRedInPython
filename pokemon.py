from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Sequence, get_origin
import math
import random
from pokeDex import *
from pokemonMoves import *

# minimal chart stub — expand as needed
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

levelCap = 100
@dataclass(slots=True)
class Pokemon:
    """
    Wants : name level types Hp Atck SAtck Def SDef Speed Burned maybe ability
    """
    species: Species
    xp: int
    HP: int
    Atk: int
    SpA: int
    Def: int
    SpD: int
    Speed: int
    burned: bool
    moves: list[PokemonMove]
    ability: Optional[str] = None
    nickname: Optional[str] = None


    def __post_init__(self):
        # normalize types (e.g., "fire" -> "Fire") and validate stats
        for stat_name in ("HP", "Atk", "SpA", "Def", "SpD", "Speed"):
            value = getattr(self, stat_name)
            if not isinstance(value, int):
                raise TypeError(f"{stat_name} must be int, got {type(value).__name__}")
            if value < 0:
                raise ValueError(f"{stat_name} must be non-negative")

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

def createPokemon(name:str, moveset: list[PokemonMove], nickname: Optional[str] = None) -> Pokemon:
    sp = POKEDEX[name]
    return Pokemon(species=sp, xp = 0, HP=sp.base_hp, Atk=sp.base_atk, SpA=sp.base_spa, SpD=sp.base_spd, Def=sp.base_def, Speed=sp.base_speed, burned=False, moves=moveset, nickname=nickname)


def stab_power(move: PokemonMove, attacker: Pokemon) -> float:
    if move.type in attacker.species.types:
        return 2.0 if getattr(attacker, "ability", "") == "Adaptability" else 1.5
    return 1.0

# noinspection PyDefaultArgument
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
    s1 = math.floor((2 * level) / 5) + 2
    s2 = math.floor(s1 * power * A / D)
    s3 = math.floor(s2 / 50)
    return s3 + 2


def finalDamage(target: "Pokemon", attacker: "Pokemon") -> int:
    # --- ensure moves is a non-empty sequence ---
    if not isinstance(attacker.moves, Sequence) or not attacker.moves:
        raise ValueError("attacker.moves must be a non-empty list/tuple of PokemonMove")

    # --- show choices and get a valid index (1-based input) ---
    while True:
        try:
            # print numbered menu once per prompt
            print("\nChoose a move:")
            for i, m in enumerate(attacker.moves, 1):
                # adjust attribute names if yours differ
                n = getattr(m, "name", f"Move {i}")
                p = getattr(m, "base_power", getattr(m, "power", "?"))
                c = getattr(m, "category", "?")  # "Physical"/"Special"
                print(f" {i}. {n}  (Pow {p}, {c})")

            choice = int(input("What move do you want to do? ")) - 1
            if 0 <= choice < len(attacker.moves):
                break
            print("Invalid choice. Try again.")
        except ValueError:
            print("Please enter a number.")

    move = attacker.moves[choice]

    # --- category & stats ---
    is_physical = (getattr(move, "category", "") == "Physical")
    A = attacker.Atk if is_physical else attacker.SpA
    D = target.Def   if is_physical else target.SpD

    # optional: burn weakens physical unless Guts
    if is_physical and getattr(attacker, "burned", False) and getattr(attacker, "ability", None) != "Guts":
        A = max(1, A // 2)

    level = attacker.level_from_xp()
    power = getattr(move, "base_power", getattr(move, "power", 0))

    dmg = damageCalcs(level, power, A, D)

    # --- modifiers ---
    rand = random.randint(85, 100) / 100.0
    stab = stab_power(move, attacker)          # expects 1.0 / 1.5 / 2.0
    type_mult = effectiveness(move, target)    # your function
    crit = random.choices([1.0, 1.5], weights=[0.66, 0.33], k=1)[0]  # use choices(), not choice()

    modifier = rand * stab * type_mult * crit
    return max(1, math.floor(dmg * modifier))

class Trainer:
    def __init__(self, party: Sequence[Pokemon], box: Optional[list[Pokemon]] = None):
        self.party = party
        self.box = box

    @property
    def party(self) -> list[Pokemon]:
        return self._party

    @party.setter
    def party(self, value: Sequence[Pokemon]) -> None:
        # 1) reject typing aliases like list[Pokémon] / List[Pokemon]
        if get_origin(value) is not None:
            raise TypeError(
                "Do not pass a type like list[Pokemon]; "
                "pass a real list of Pokemon instances, e.g. [Pokemon('Pikachu')]."
            )
        # 2) must be a sequence (not a string)
        if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
            raise TypeError("party must be a sequence of Pokemon instances")
        # 3) normalize and validate members
        seq = list(value)
        for i, p in enumerate(seq):
            if not hasattr(p, "name"):
                raise TypeError(f"party[{i}] missing required Pokemon attributes")
        self._party = seq

    def pick_starting_pokemon(self):
        if not self.party:
            print("Your party is empty.")
            return None
        if len(self.party) == 1:
            print(f"Only one Pokémon: {self.party[0].name}")
            return self.party[0]

        print("\nPick a starting Pokémon:")
        for idx, p in enumerate(self.party, start=1):
            print(f"{idx}. {p.name}")

        while True:
            try:
                choice = int(input(f"Enter a number 1-{len(self.party)}: "))
                if 1 <= choice <= len(self.party):
                    swap_idx = choice - 1  # convert to 0-based
                    # swap chosen with position 0 (the starter slot)
                    self.party[0], self.party[swap_idx] = self.party[swap_idx], self.party[0]
                    print(f"Starting Pokémon set to: {self.party[0].name}")
                    return self.party[0]
                else:
                    print(f"Please enter a number between 1 and {len(self.party)}.")
            except ValueError:
                print("Please enter a valid number.")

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
        print(f"move_to_box({pokemon.nickname if hasattr(pokemon, 'nickname') else pokemon})")



def check_if_pokemon_ded(pokemon: Pokemon, trainer: Trainer) -> Pokemon:
    if pokemon.HP <= 0:
        print(f"{pokemon.name} has no more HP.")
        if not did_party_die(trainer):
            pokemon = Trainer.pick_starting_pokemon(trainer)
            check_if_pokemon_ded(pokemon, trainer)
    return pokemon



def did_party_die(trainer: Trainer) -> bool:
    dead_pokemon = 0
    if not len(trainer.party) == 1:
        for p in range(len(trainer.party)):
            if trainer.party[p].HP == 0:
                dead_pokemon += 1
                if dead_pokemon == len(trainer.party):
                    return True
        check_if_pokemon_ded(trainer.party[0], trainer)
    return False

@dataclass(slots=True)
class trainerBattle:
    user: Trainer
    opponent: Trainer

    def __post_init__(self):
            if not isinstance(self.user, Trainer):
                raise TypeError(f"{self.user} must be a Trainer, got {type(self.user).__name__}")
            elif not isinstance(self.opponent, Trainer):
                raise TypeError(f'{self.opponent} must be a Trainer, got {type(self.opponent).__name__}')
            if len(self.user.party) <= 0:
                raise ValueError(f"{self.user.party} must have at least 1 alive Pokemon")



@dataclass(slots=True)
class pokemonBattle:
    user: Trainer
    opponent: Pokemon

    def __post_init__(self):
            if not isinstance(self.user, Trainer):
                raise TypeError(f"{self.user} must be a Trainer, got {type(self.user).__name__}")
            elif not isinstance(self.opponent, Pokemon):
                raise TypeError(f'{self.opponent} must be a Pokemon, got {type(self.opponent).__name__}')
            if len(self.user.party) <= 0:
              raise ValueError(f"{self.user.party} must have at least 1 alive Pokemon")



    def startBattle(self):
        turn = 0
        Trainer.pick_starting_pokemon(self.user)
        currentPokemon = self.user.party[0]
        while True:
            check_if_pokemon_ded(currentPokemon, self.user)
            currentPokemon = self.user.party[0]

            if (self.opponent.HP > 0) and (not did_party_die(self.user)):
                if turn % 2 == 0:
                    dmg = finalDamage(self.opponent, currentPokemon)
                    self.opponent.HP = self.opponent.HP - dmg
                    turn += 1
                    print(f"opponent's HP: {self.opponent.HP}")
                elif turn % 2 != 0:
                    opp_dmg = random.randint(5,7)
                    currentPokemon.HP = currentPokemon.HP - opp_dmg
                    turn += 1
                    print(f"Your HP: {currentPokemon.HP}")

            if (self.opponent.HP <= 0) and (not did_party_die(self.user)):
                xpGained = random.randint(10,20)
                currentPokemon.add_xp(xpGained)
                print(f"You won congrats,{currentPokemon.name} has gained {xpGained}")
                break
            elif(self.opponent.HP > 0) and (did_party_die(self.user)):
                # tp to pokecenter
                print("You lose L")
                break

# noinspection PyTypeChecker
def main():


    ember = PokemonMove("Ember", "Fire", "Special", 40, 100, 25)
    ultraPower = PokemonMove("ULTRA POWER", "Fire", "Special", 60, 100, 25)
    ultraPowerP = PokemonMove("ULTRA POWER P", "Fire", "Physical", 60, 100, 25)
    ash_charmander = createPokemon("Charmander",  [tackle, ember, ultraPower, ultraPowerP], nickname="Pookie")
    ash_bulbasaur = createPokemon("Bulbasaur",  [tackle])
    blue_charmander = createPokemon("Charmander", [tackle, ember])
    blue_bulbasaur = createPokemon("Bulbasaur",  [tackle])
    #print(finalDamage(ash_bulbasaur, ash_charmander))
    ash = Trainer([ash_bulbasaur, ash_charmander], [])
    blue = Trainer([blue_charmander, blue_bulbasaur])
    #battle = pokemonBattle(ash, blue_charmander)
    #print(battle.user.party)
    #print(battle.opponent)
    #ash.move_to_box(ash_charmander)
    #print(f"{ash.box} is in your box")

    ash_charmander.add_xp(10000)
    print(f"charmander level = {ash_charmander.level_from_xp()}")

    pokemonBattle.startBattle(pokemonBattle(ash, blue_charmander))

if __name__ == "__main__":
    main()