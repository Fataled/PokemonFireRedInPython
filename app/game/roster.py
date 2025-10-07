from __future__ import annotations

from pathlib import Path

import pygame

# Use module-style imports consistently
from . import pokemon as pkmn
from .pokemonMoves import MOVES as PMOVES
# ----------------------------------------------------------------------------
# Assets (safe pathing; no convert_alpha so it's import-safe before display init)
# ----------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = (BASE_DIR / "../data").resolve()
PNG_DIR =  "png_Files"

_player_png_path = f"data/{PNG_DIR}/playerbattleStart.png"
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
rithvikGengar = pkmn.createPokemon("Gengar", [PMOVES["Night Shade"], PMOVES["Hyper Beam"], PMOVES["Thunderbolt"], PMOVES["Tackle"]], shiny=True, nickname="Rithvik")
simonePikachu = pkmn.createPokemon("Pikachu", [PMOVES["Thunderbolt"], PMOVES["Growl"], PMOVES["Quick Attack"], PMOVES["Tackle"]])

# XP to bump levels for testing
ash_charmander.add_xp(4000)
ash_bulbasaur.add_xp(4000)
ellisonLapras.add_xp(10000)
rithvikGengar.add_xp(10000)
simonePikachu.add_xp(3000)
allaineVaporeon.add_xp(10000)

#========================================================
# Gym Pokémon (Gym Leader Pokemon/ Important Trainers)
#=======================================================
BrockGeodude = pkmn.createPokemon("Geodude",[PMOVES["Tackle"], PMOVES["Defense Curl"]])
BrockOnix = pkmn.createPokemon("Onix", [PMOVES["Tackle"], PMOVES["Harden"], PMOVES["Bind"], PMOVES["Rock Tomb"]])
BrockGeodude.add_xp(1200)
BrockOnix.add_xp(1400)
# ----------------------------------------------------------------------------


#===============================================================================
# Trainers
# Note: TRAINERS.back/front return Surfaces sliced from the trainer sheet.
#===============================================================================
player = pkmn.Trainer(
    "Ash",
    [rithvikGengar],
    [],
    None,
    "red",
    {},
    False,
)

BugBoy = pkmn.Trainer("BugBoy", [pkmn.createWildPokemon("Caterpie", 5)],[],False,"player_leaf",{})

blue = pkmn.Trainer(
    "Blue",
    [pkmn.createWildPokemon("Charizard", 30), blue_bulbasaur],
    [],
    False,
    'player_leaf',
    {},
)

karam = pkmn.Trainer(
    "Karam",
    [],
    [],
    True,
    'rival_early',
    {},
)

trainerEllison = pkmn.Trainer(
    "Ellison",
    [ellisonLapras],
    [],
    False,
    'player_leaf',
    {},
)

trainerRithvik = pkmn.Trainer(
    "Rithvik",
    [rithvikGengar],
    [],
    False,
    'player_leaf',
    {},
)

trainerSimone = pkmn.Trainer(
    "Simone",
    [simonePikachu],
    [],
    False,
    'player_leaf',
    {},
)

trainerAllaine = pkmn.Trainer(
    "Allaine",
    [allaineVaporeon],
    [],
    False,
    'player_leaf',
    {},
)

Brock = pkmn.Trainer(
    "Brock",
    [BrockGeodude, BrockOnix],
    [],
    False,
    'gym_00',
    {}
)


# NPCs pick from here when they build and this builds from json
opponents = [karam, Brock, BugBoy, trainerRithvik]
