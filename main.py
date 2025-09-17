import pygame
pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

from gameLogic import *
# --- main loop ---
if __name__ == '__main__':
    run = True
    while run:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                player.on_keydown(event.key)

        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        for ent in Entities:
            ent.update(keys,dt, now)

        check_portal_under_feet(player.rect, now)

        cam = camera_rect_centered_on(player.rect.center, pygame.Rect(0, 0, WORLD_W, WORLD_H),
                                      SCREEN_W, SCREEN_H, zoom)
        view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)

        bg_slice = BG.subsurface(cam)
        view.blit(bg_slice, (0, 0))

        # draw world at negative offset, then player with same offset
        for ent in sorted(Entities, key=lambda s: s.rect.bottom):
            view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y-cam.y))

        screen.blit(pygame.transform.scale(view, (SCREEN_W, SCREEN_H)), (0, 0))
        pygame.display.flip()

    pygame.quit()

#Spawns
#Pallet Town: pos=(102,130)
#Pewter City: pos=(365, 620)
#
#