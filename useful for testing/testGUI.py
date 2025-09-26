import pygame

# your custom UI classes
pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

import gameGUI

BGA = pygame.transform.scale(
    pygame.image.load('../app/data/png_Files/PokemonSelectMenu.png').convert_alpha(),
    (SCREEN_W, SCREEN_H)
)

BG = pygame.image.load('../app/data/png_Files/PokemonSelectMenu.png').convert_alpha()
BG = pygame.transform.scale(BG, (SCREEN_W, SCREEN_H))

bar = pygame.image.load('../app/data/png_Files/PokemonNotSelected.png').convert_alpha()
bar = pygame.transform.scale(bar, (245,53))

pokeballbar = pygame.image.load("../app/data/png_Files/PokeballBar.png")
pokeballbar = pygame.transform.scale_by(pokeballbar, 2)

pokeballbarE = pygame.transform.rotate(pokeballbar, 180)
pokeballbarE = pygame.transform.flip(pokeballbarE, False, True)


AlivePkMnImg = pygame.image.load("../app/data/png_Files/pokeballNew.png")
scaledAlive = pygame.transform.scale(AlivePkMnImg, (20, 20))


btn = gameGUI.Button("", (20, 310, 90, 30))
btn2 = gameGUI.Button("", (130, 310, 90, 30))
btn3 = gameGUI.Button("", (20, 350, 90, 30))




img = pygame.image.load("../app/data/png_Files/PlayerHealthBar.png").convert_alpha()
img = pygame.transform.scale_by(img, 2)

img2 = pygame.image.load("../app/data/png_Files/HPCover.png").convert_alpha()
img2 = pygame.transform.scale_by(img2, 2.2)

txt0 = gameGUI.Label("PP         /", (280, 322), font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=12, color=(0, 0, 0))
txt = gameGUI.Label("20", (310, 322))
txt2 = gameGUI.Label("20", (350, 322))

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
        screen.blit(bar, (160, 25))
       # screen.blit(PkMnBackFrames(0,11), (20, 120))
        #screen.blit(pokeballbar, (190, 220))
        #screen.blit(pokeballbarE, (0, 50))
        pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(0, 0, 20, 20))
        for i in range(5):
            screen.blit(scaledAlive, (230 + i * 20, 220))
        for i in range(5):
            screen.blit(scaledAlive, (155 - i * 20, 50))
        #btn.draw(screen)
        #btn2.draw(screen)
        #btn3.draw(screen)
        #txt.draw(screen)
        #txt2.draw(screen)
        #txt0.draw(screen)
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