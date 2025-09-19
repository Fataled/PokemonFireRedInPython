import pygame

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

from characterCreator import Character
import gameLogic as GL
from gameGUI import Label, Button
from pokemon import Pokemon
GL.init_after_display()

def createMainGUI(a: Character, b: Character):
    opponentName = Label(f'{b.trainer.name} wants' + '\n \nto fight', (20, 300), size=24, color=(0, 0, 0),font_path="fonts/PKMN RBYGSC.ttf")
    opponentPKMNName = Label(f'{b.trainer.party[0].name}', (20, 0), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
    opponentPKMNLV = Label(f':L{Pokemon.level_from_xp(b.trainer.party[0])}', (85, 27), font_path="fonts/PKMN RBYGSC.ttf", size=16)
    PKMNName = Label(f'{a.trainer.party[0].name}', (200, 153), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
    PKMNLV = Label(f':L{Pokemon.level_from_xp(a.trainer.party[0])}', (280, 180), font_path="fonts/PKMN RBYGSC.ttf", size=16, color=(0, 0, 0))
    PKMNHP = Label(f'{a.trainer.party[0].stats["HP"]}', (240, 220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
    PKMNMAXHP = Label(f'{a.trainer.party[0].max_hp}', (320, 220), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
    opponentPKMNName.draw(screen)
    opponentPKMNLV.draw(screen)
    PKMNName.draw(screen)
    PKMNLV.draw(screen)
    PKMNHP.draw(screen)
    PKMNMAXHP.draw(screen)

def screenLogic():
    pair = GL.interactedWithNPC(now, GL.Entities)
    if pair:
        a, b = pair
        print(f"A was {a}, B was {b}")
        if not b.battled:
            GL.transition_iris_close(screen, duration_ms=500, center=(SCREEN_W / 2, SCREEN_H / 2))
            a.disable()
            GL.gameState = "battle"
            GL.useCamera = False
            #------------------
            GL.BG = GL.MAPS_SURFACES[3]
            screen.blit(GL.BG, (0, 0))
            pygame.display.flip()
            #--------------------
            pygame.time.wait(2000)
            GL.BG = GL.MAPS_SURFACES[4]
            screen.blit(GL.BG, (0, 0))
            createMainGUI(a, b)
            pygame.display.flip()
            #-----------------------------
            GL.challenged(a, b)
        else:
            print("you already beat me")




# --- main loop ---
if __name__ == '__main__':
    run = True
    while run:
        dt = GL.clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                GL.player.on_keydown(event.key)

        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        for ent in GL.Entities:
            ent.update(keys,dt, now)


        GL.check_what_your_interacting(GL.player.rect, now)
        screenLogic()

        # --- DRAW ---
        if not GL.useCamera or GL.gameState == "battle":
            # no camera: draw battle background full screen
            screen.blit(GL.BG, (0, 0))  # assume pre-scaled; otherwise scale here once
            # draw any battle UI here (HP bars, menus, etc.)
            pygame.display.flip()
            continue

        cam = GL.camera_rect_centered_on(GL.player.rect.center, pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
                                      SCREEN_W, SCREEN_H, GL.zoom)
        view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)

        bg_slice = GL.BG.subsurface(cam)
        view.blit(bg_slice, (0, 0))

        # draw world at negative offset, then player with same offset
        for ent in sorted(GL.Entities, key=lambda s: s.rect.bottom):
            view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y-cam.y))

        screen.blit(pygame.transform.scale(view, (SCREEN_W, SCREEN_H)), (0, 0))
        pygame.display.flip()

    pygame.quit()

#Spawns
#Pallet Town: pos=(102,130)
#Pewter City: pos=(365, 620)
#
#