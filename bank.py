import pokemon as pkmn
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

#----------- Possibly instead of regular trainers lets make this the elite four we got ice/electric/ghost/unknown ----------------
ellisonLapras = pkmn.createPokemon("Lapras", [pkmn.MOVES["Harden"],pkmn.MOVES["Water Gun"],pkmn.MOVES["Ice Beam"],pkmn.MOVES["Body Slam"]])
allaineVaporeon = pkmn.createPokemon("Vaporeon",[pkmn.MOVES["Water Gun"], pkmn.MOVES["Ice Beam"], pkmn.MOVES["Body Slam"], pkmn.MOVES["Swift"]] )
rithvikGengar = pkmn.createPokemon("Gengar",[pkmn.MOVES["Dream Eater"], pkmn.MOVES["Hyper Beam"], pkmn.MOVES["Thunderbolt"], pkmn.MOVES["Psychic"]], shiny=True, )
simonePikachu = pkmn.createPokemon("Pikachu",[pkmn.MOVES["Thunderbolt"], pkmn.MOVES["Growl"], pkmn.MOVES["Quick Attack"], pkmn.MOVES["Toxic"]])
#----------------------------------------------------------------------------------------------------------------------------------
ash_charmander.add_xp(4000)
ash_bulbasaur.add_xp(4000)
ellisonLapras.add_xp(10000)
rithvikGengar.add_xp(10000)
simonePikachu.add_xp(10000)
allaineVaporeon.add_xp(10000)

player = pkmn.Trainer("Ash", [simonePikachu, ash_charmander, pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30)], [], None, TRAINERS.back(TRAINER_BACK_IDX["red"]), {items.pokeball: 5, items.potion: 5, items.revive: 5, items.maxRevive: 1})
blue = pkmn.Trainer("Blue",[pkmn.createWildPokemon("Charizard", 30), blue_bulbasaur], [],False, TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})
karam = pkmn.Trainer("Karam", [pkmn.createWildPokemon('Sandshrew', 30),pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30), pkmn.createWildPokemon("Bulbasaur", 30)], [], False, TRAINERS.front(TRAINER_FRONT_IDX['rival_early']), {})
trainerEllison = pkmn.Trainer("Ellison", [ellisonLapras],[],False, TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})
trainerRithvik = pkmn.Trainer("Rithvic", [rithvikGengar],[], False, TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})
trainerSimone = pkmn.Trainer("Simone", [simonePikachu],[],False, TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})
trainerAllaine = pkmn.Trainer("Allaine", [allaineVaporeon],[],False,TRAINERS.front(TRAINER_FRONT_IDX['player_leaf']), {})