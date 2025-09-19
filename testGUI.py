import pygame
from gameGUI import Label, Button  # your custom UI classes

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

BG = pygame.transform.scale(
    pygame.image.load('png_Files/_battleSelect.png').convert_alpha(),
    (SCREEN_W, SCREEN_H)
)

# UI
opponentName = Label(f'Blue wants'+'\n \nto fight', (20, 300), size=24, color=(0, 0, 0), font_path="fonts/PKMN RBYGSC.ttf")
opponentPKMNName = Label('Charizard', (20,0), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
opponentPKMNLV = Label(':L45', (85,27), font_path="fonts/PKMN RBYGSC.ttf", size= 16)

PKMNName = Label('charizard', (200,153), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
PKMNLV = Label(':L45', (280,180), font_path="fonts/PKMN RBYGSC.ttf", size=16, color=(0, 0, 0))
PKMNHP = Label('50',(240,220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
PKMNMAXHP = Label('50',(320,220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
cancel = Button('cancel', (100,217, 200,30), font_path="fonts/PKMN RBYGSC.ttf", bg=None, size=16, on_click=lambda: print('Cancel') )

selectPkMn0 = Button('Charmander', (120,295,80,20),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : print('Charmander') )
PkMnLv0 = Label('Normal', (50,220), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
PkMnHP0 = Label('312/  312', (280,28), font_path="fonts/PKMN RBYGSC.ttf", size=16, color=(0, 0, 0))

clock = pygame.time.Clock()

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
        screen.blit(BG, (0, 0))              # background first
        selectPkMn0.draw(screen)
        PkMnLv0.draw(screen)
        PkMnHP0.draw(screen)# then labels               # then buttons           # then labels               # then buttons
        pygame.display.flip()                 # present the frame

    pygame.quit()

if __name__ == '__main__':
    main()

#(100,84, 200,30), (100,128, 200,30), (100,173, 200,30), (100,217, 200,30)