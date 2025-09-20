import pokemon as pkmn

ash_charmander = pkmn.createPokemon("Charmander",  [pkmn.MOVES["Tackle"], pkmn.MOVES["Ember"], pkmn.MOVES["Growl"]], nickname="Pookie")
ash_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Tackle"], pkmn.MOVES["Growl"], pkmn.MOVES["Ember"], pkmn.MOVES["Bubble"]])
blue_charmander = pkmn.createPokemon("Charmander", [pkmn.MOVES["Tackle"]])
blue_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Tackle"]])
venasaur_test = pkmn.createPokemon("Venusaur", [pkmn.MOVES["Tackle"],pkmn.MOVES["SolarBeam"]])
ash_charmander.add_xp(10000)
ash_bulbasaur.add_xp(10000)

ash = pkmn.Trainer("Ash",[venasaur_test, ash_bulbasaur, ash_charmander], [])
blue = pkmn.Trainer("Blue",[venasaur_test, blue_bulbasaur], [])

pkmn.recompute_stats(ash_charmander)
print(ash_charmander.stats)