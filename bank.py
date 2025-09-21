import pokemon as pkmn
import pygame
import spriteSheet as Ss
import pkmnItems as items

def TrainerImgs(fw: int, fh: int ):
    w, h = 58, 58
    Color = (255,0,0)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Characters - Characters (Battle).png")
    sprite_sheet = Ss.SpriteSheet(sheet_img)
    img = Ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h, origin_col=0.1 * fw, origin_row=0.08 * fh)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

playerPNG = pygame.image.load("png_Files/playerbattleStart.png")
scaledImg = pygame.transform.scale(playerPNG, (180, 180))
scaledImg.set_colorkey((255,0,0))

ash_charmander = pkmn.createPokemon("Charmander",  [pkmn.MOVES["Tackle"], pkmn.MOVES["Ember"], pkmn.MOVES["Growl"]], nickname="Pookie")
ash_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Tackle"], pkmn.MOVES["Growl"], pkmn.MOVES["Ember"], pkmn.MOVES["Bubble"]])
blue_charmander = pkmn.createPokemon("Charmander", [pkmn.MOVES["Tackle"]])
blue_bulbasaur = pkmn.createPokemon("Bulbasaur",  [pkmn.MOVES["Tackle"]])
venasaur_test = pkmn.createPokemon("Venusaur", [pkmn.MOVES["Tackle"],pkmn.MOVES["SolarBeam"]])
ash_charmander.add_xp(3000)
ash_bulbasaur.add_xp(3000)

player = pkmn.Trainer("Ash", [ash_bulbasaur, ash_charmander, pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30), pkmn.createWildPokemon("Bulbasaur", 30), pkmn.createWildPokemon("Charmander", 30)], [], None, scaledImg, {items.pokeball: 5, items.potion: 5, items.revive: 5, items.maxRevive: 1})
blue = pkmn.Trainer("Blue",[pkmn.createWildPokemon("Charizard", 30), blue_bulbasaur], [],False, TrainerImgs(4,12), {})
karam = pkmn.Trainer("Karam", [pkmn.createWildPokemon('Bulbasaur', 30),pkmn.createWildPokemon("Blastoise", 30), pkmn.createWildPokemon("Squirtle", 30), pkmn.createWildPokemon("Bulbasaur", 30)], [], False, TrainerImgs(4,12), {})
#Brock is 7