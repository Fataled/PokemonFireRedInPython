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

surf0 = spriteSheet.PkMnFrame(0)      # col 0, first big row
surf1 = spriteSheet.PkMnFrame(1)      # col 1, first big row
surf30 = spriteSheet.PkMnFrame(30)    # col 0, second big row (since 30 columns)
surf60 = spriteSheet.PkMnFrame(60)    # col 0, second big row (since 30 columns)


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
        screen.blit()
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