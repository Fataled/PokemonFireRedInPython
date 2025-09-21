import pygame

import bank
import spriteSheet
from gameGUI import Label, Button  # your custom UI classes
import spriteSheet as ss
import pokemon as pkmn
import bank as bnk

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

BG = pygame.transform.scale(
    pygame.image.load('png_Files/_selectPokemon.png').convert_alpha(),
    (SCREEN_W, SCREEN_H)
)
def PkMnBackFrames(fw: int, fh: int ):
    w, h = 33, 33

    Color = (248,232,248)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Back).png")
    sprite_sheet = ss.SpriteSheet(sheet_img)
    img = ss.SpriteSheet.get_image(sprite_sheet, fw,fh, w, h)
    scaled_img = pygame.transform.scale(img, (160, 160))
    scaled_img.set_colorkey(Color)
    return scaled_img

def PkMnFrontFrames(fw: int, fh: int ):
    w, h = 58, 58
    Color = (255, 0, 0)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Color Front).png")
    sprite_sheet = ss.SpriteSheet(sheet_img)
    img = ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h, origin_col=-0.019 * fw, origin_row=0.345*fh)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

def TrainerImgs(fw: int, fh: int ):
    w, h = 58, 58
    Color = (255,0,0)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Characters - Characters (Battle).png")
    sprite_sheet = ss.SpriteSheet(sheet_img)
    img = ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h,origin_col=0.1*fw, origin_row=0.08*fh)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

img = pygame.image.load("png_Files/ui_files/_arrowPointerDown.png")
scaled_img = pygame.transform.scale(img, (20, 20))
rotated_img = pygame.transform.rotate(scaled_img, 180)
rotatLeft= pygame.transform.rotate(scaled_img, 270)

# UI
opponentName = Label(f'Blue wants'+'\n \nto fight', (20, 300), size=24, color=(0, 0, 0), font_path="fonts/PKMN RBYGSC.ttf")
opponentPKMNName = Label('Charizard', (20,0), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
opponentPKMNLV = Label(':L45', (85,27), font_path="fonts/PKMN RBYGSC.ttf", size= 16)

PKMNName = Label('x99', (310,133), font_path="fonts/PKMN RBYGSC.ttf", size=18, color=(0, 0, 0))
PKMNLV = Label(':L45', (280,180), font_path="fonts/PKMN RBYGSC.ttf", size=16, color=(0, 0, 0))
PKMNHP = Label('50',(240,220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
PKMNMAXHP = Label('50',(320,220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
cancel = Button('cancel', (100,240, 200,25), font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: print('Cancel'))
down = Button('', (317,219, 25,25), font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: print('Cancel'))
down.set_text(scaled_img)

up = Button('', (340,219, 25,25), font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: print('Cancel'))
up.set_text(rotated_img)
selectPkMn0 = Button('Charmander', (120,295,80,20),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : print('Charmander') )
PkMnLv0 = Label('40', (165,245), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
PkMnHP0 = Label('312/  312', (280,28), font_path="fonts/PKMN RBYGSC.ttf", size=16, color=(0, 0, 0))

print(list(bnk.player.bag.keys())[0])
cancel.set_text(rotatLeft)

clock = pygame.time.Clock()
llll = 6

def main():
    run = True
    while run:
        dt = clock.tick(60) / 1000.0

        # --- events ---
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                run = False
            # toggles

            selectPkMn0.handle_event(e)


        # --- draw ---
        screen.blit(BG, (0, 0))
       # screen.blit(PkMnBackFrames(0,11), (20, 120))
        screen.blit(PkMnFrontFrames(1,0), (210, 0))
        PKMNName.draw(screen)
        cancel.draw(screen)
        #selectPkMn0.draw(screen)
        #PkMnLv0.draw(screen)
        #PkMnHP0.draw(screen)# then labels               # then buttons           # then labels               # then buttons
        pygame.display.flip()                 # present the frame

    pygame.quit()

if __name__ == '__main__':
    main()

#(100,84, 200,30), (100,128, 200,30), (100,173, 200,30), (100,217, 200,30)

#(100,90, 200,25) + 43 per slot
#(310,90) = 43 per slot
#down = Button('', (317,219, 25,25), font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: print('Cancel'))
#down.set_text(scaled_img)

#up = Button('', (340,219, 25,25), font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: print('Cancel'))
#up.set_text(rotated_img)