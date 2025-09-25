import pygame
from .hpbar import draw_hp_fill


# Render helpers split from the battle loop


def renderHP(screen, ui, assets):
    if ui.user and ui.opponent:
        p0 = ui.user.party[0]
        e0 = ui.opponent if getattr(ui.opponent, 'species', None) is not None else ui.opponent.party[0]
        draw_hp_fill(screen, (270, 253, 115, 8), p0.stats["HP"], p0.max_hp, glossy=True)
        draw_hp_fill(screen, (80, 53, 115, 8), e0.stats["HP"], e0.max_hp, glossy=True)
        screen.blit(assets["hp_cover"], (50, 50))
        screen.blit(assets["hp_cover"], (240, 250))




def render_battle_frame(screen, bg_surface, ui, events, assets, pokemon):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()


    backImg = ui.user.party[0].backImg
    if hasattr(ui.opponent, 'party'):
        frontImg = ui.opponent.party[0].frontImg
    else:
        frontImg = ui.opponent.species.frontImg


    screen.blit(backImg, (20, 140))
    screen.blit(frontImg, (210, 0))
    screen.blit(assets['battle_bar'], (0, 290))


    ui.drawContinuousStats(screen)
    choice = ui.drawMainScene(screen, events)
    renderHP(screen, ui, assets)
    pygame.display.flip()
    return choice




def render_move_frame(screen, bg_surface, ui, events, assets, pokemon):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    backImg = ui.user.party[0].backImg
    if hasattr(ui.opponent, 'party'):
        frontImg = ui.opponent.party[0].species.frontImg
    else:
        frontImg = ui.opponent.species.frontImg
    screen.blit(backImg, (20, 140))
    screen.blit(frontImg, (210, 0))
    screen.blit(assets['move_overlay'], (0, 293))
    choice = ui.drawMovesChoice(screen, events)
    ui.drawContinuousStats(screen)
    renderHP(screen, ui, assets)
    pygame.display.flip()
    return choice




def render_item_frames(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    choice = ui.drawItemChoice(screen, events)
    pygame.display.flip()
    return choice