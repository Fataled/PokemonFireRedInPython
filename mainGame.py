import pygame
pygame.init()
SCREEN_W, SCREEN_H = 400, 400
global screen
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

import gameLogic as GL
GL.init_after_display()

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