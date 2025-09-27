import pygame

# your custom UI classes
pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

BG = pygame.image.load("LearnNewMove.png")

img = pygame.image.load("app/data/png_Files/PlayerHealthBar.png").convert_alpha()
img = pygame.transform.scale_by(img, 2)


clock = pygame.time.Clock()
llll = 5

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
        screen.blit(BG, (0, 0))# then buttons           # then labels               # then buttons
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