import pygame
  # your custom UI classes
pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')


BG = pygame.transform.scale(
    pygame.image.load('png_Files/_selectPokemon.png').convert_alpha(),
    (SCREEN_W, SCREEN_H)
)

import spriteSheet
import spriteSheet as ss
def PkMnBackFrames(fw: int, fh: int ):
    w, h = 33, 33

    Color = (248,232,248)
    sheet_img = pygame.image.load("png_Files/unused/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Back).png")
    sprite_sheet = ss.SpriteSheet(sheet_img)
    img = ss.SpriteSheet.get_image(sprite_sheet, fw,fh, w, h)
    scaled_img = pygame.transform.scale(img, (160, 160))
    scaled_img.set_colorkey(Color)
    return scaled_img

surf0 = spriteSheet.PkMnFrame(0)      # col 0, first big row
surf1 = spriteSheet.PkMnFrame(1)      # col 1, first big row
surf30 = spriteSheet.PkMnFrame(30)    # col 0, second big row (since 30 columns)
surf60 = spriteSheet.PkMnFrame(60)    # col 0, second big row (since 30 columns)

def TrainerImgs(fw: int, fh: int ):
    w, h = 58, 58
    Color = (255,0,0)
    sheet_img = pygame.image.load(
        "png_Files/unused/Game Boy _ GBC - Pokemon Red _ Blue - Characters - Characters (Battle).png")
    sprite_sheet = ss.SpriteSheet(sheet_img)
    img = ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h,origin_col=0.2*fw, origin_row=0.08*fh)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

img = pygame.image.load("png_Files/ui_files/_arrowPointerDown.png")
scaled_img = pygame.transform.scale(img, (20, 20))
rotated_img = pygame.transform.rotate(scaled_img, 180)
rotatLeft= pygame.transform.rotate(scaled_img, 270)

# UI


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



        # --- draw ---
        screen.blit(BG, (0, 0))
       # screen.blit(PkMnBackFrames(0,11), (20, 120))
        #screen.blit(surf0, (210, 0))
        screen.blit(surf60, (210, 0))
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