import pokemon as pkmn
import pygame
from TrainerImgs import *
import pkmnItems as items


playerPNG = pygame.image.load("png_Files/playerbattleStart.png")
scaledImg = pygame.transform.scale(playerPNG, (180, 180))
scaledImg.set_colorkey((255,0,0))

ash_charmander = pkmn.createPokemon("Charmander",  [pkmn.MOVES["Tackle"], pkmn.MOVES["Ember"], pkmn.MOVES["Growl"], pkmn.MOVES['Take Down']], nickname="Pookie", shiny=True)
ash_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Sleep Powder"], pkmn.MOVES["Growl"], pkmn.MOVES["Ember"], pkmn.MOVES["PoisonPowder"]])
blue_charmander = pkmn.createPokemon("Charmander", [pkmn.MOVES["Tackle"]])
blue_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Tackle"]])
venasaur_test = pkmn.createPokemon("Venusaur", [pkmn.MOVES["Tackle"],pkmn.MOVES["SolarBeam"]])
ash_charmander.add_xp(4000)
ash_bulbasaur.add_xp(4000)

player = pkmn.Trainer("Ash", [ash_bulbasaur, ash_charmander, pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30)], [], None, TRAINERS.back(TRAINER_BACK_IDX["red"]), {items.pokeball: 5, items.potion: 5, items.revive: 5, items.maxRevive: 1})
blue = pkmn.Trainer("Blue",[pkmn.createWildPokemon("Charizard", 30), blue_bulbasaur], [],False, TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})
karam = pkmn.Trainer("Karam", [pkmn.createWildPokemon('Bulbasaur', 30),pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30), pkmn.createWildPokemon("Bulbasaur", 30)], [], False, TRAINERS.front(TRAINER_FRONT_IDX['rival_early']), {})
#Brock is 7