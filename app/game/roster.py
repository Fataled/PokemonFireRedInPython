from __future__ import annotations

from pathlib import Path

import pygame

# Use module-style imports consistently
from . import pokemon as pkmn
from .pokemonMoves import MOVES as PMOVES
from . import pkmnItems as items

from app.spriteRelated.TrainerImgs import get_trainers, TRAINER_FRONT_IDX, TRAINER_BACK_IDX
TRAINERS = get_trainers()

# ----------------------------------------------------------------------------
# Assets (safe pathing; no convert_alpha so it's import-safe before display init)
# ----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = (BASE_DIR / "../data").resolve()
PNG_DIR = DATA_DIR / "png_Files"

_player_png_path = PNG_DIR / "playerbattleStart.png"
playerPNG = pygame.image.load(str(_player_png_path))
PLAYER_BATTLE_START = pygame.transform.scale(playerPNG, (180, 180))
PLAYER_BATTLE_START.set_colorkey((255, 0, 0))

# ----------------------------------------------------------------------------
# Sample Pokémon (leveling to demonstrate evolutions/movesets, etc.)
# ----------------------------------------------------------------------------
ash_charmander = pkmn.createPokemon(
    "Charmander",
    [PMOVES["Tackle"], PMOVES["Ember"], PMOVES["Growl"], PMOVES['Take Down']],
    nickname="Pookie",
    shiny=True,
)
ash_bulbasaur = pkmn.createPokemon(
    "Bulbasaur",
    [PMOVES["Sleep Powder"], PMOVES["Growl"], PMOVES["Ember"], PMOVES["Poison Powder"]],
)
blue_charmander = pkmn.createPokemon("Charmander", [PMOVES["Tackle"]])
blue_bulbasaur = pkmn.createPokemon("Bulbasaur", [PMOVES["Tackle"]])
venasaur_test = pkmn.createPokemon("Venusaur", [PMOVES["Tackle"], PMOVES["SolarBeam"]])

# Elite-ish demo lineup
ellisonLapras = pkmn.createPokemon("Lapras", [PMOVES["Harden"], PMOVES["Water Gun"], PMOVES["Ice Beam"], PMOVES["Body Slam"]])
allaineVaporeon = pkmn.createPokemon("Vaporeon", [PMOVES["Water Gun"], PMOVES["Ice Beam"], PMOVES["Body Slam"], PMOVES["Swift"]])
rithvikGengar = pkmn.createPokemon("Gengar", [PMOVES["Night Shade"], PMOVES["Hyper Beam"], PMOVES["Thunderbolt"], PMOVES["Tackle"]], shiny=True)
simonePikachu = pkmn.createPokemon("Pikachu", [PMOVES["Thunderbolt"], PMOVES["Growl"], PMOVES["Quick Attack"], PMOVES["Tackle"]])

# XP to bump levels for testing
ash_charmander.add_xp(4000)
ash_bulbasaur.add_xp(4000)
ellisonLapras.add_xp(10000)
rithvikGengar.add_xp(10000)
simonePikachu.add_xp(3000)
allaineVaporeon.add_xp(10000)

# ----------------------------------------------------------------------------
# Trainers
# Note: TRAINERS.back/front return Surfaces sliced from the trainer sheet.
# ----------------------------------------------------------------------------
player = pkmn.Trainer(
    "Ash",
    [],
    [],
    None,
    TRAINERS.back(TRAINER_BACK_IDX["red"]),
    {items.pokeball: 5, items.potion: 5, items.revive: 5, items.maxRevive: 1},
)

blue = pkmn.Trainer(
    "Blue",
    [pkmn.createWildPokemon("Charizard", 30), blue_bulbasaur],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']),
    {},
)

karam = pkmn.Trainer(
    "Karam",
    [pkmn.createWildPokemon('Sandshrew', 30), pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30), pkmn.createWildPokemon("Bulbasaur", 30)],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['rival_early']),
    {},
)

trainerEllison = pkmn.Trainer(
    "Ellison",
    [ellisonLapras],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']),
    {},
)

trainerRithvik = pkmn.Trainer(
    "Rithvik",
    [rithvikGengar],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']),
    {},
)

trainerSimone = pkmn.Trainer(
    "Simone",
    [simonePikachu],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']),
    {},
)

trainerAllaine = pkmn.Trainer(
    "Allaine",
    [allaineVaporeon],
    [],
    False,
    TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']),
    {},
)
#simonePikachu, ash_charmander, pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30)]