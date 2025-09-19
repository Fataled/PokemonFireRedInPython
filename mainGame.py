import pygame

import pokemon

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

import gameLogic as GL
GL.init_after_display()
import gameGUI as GUI

battle_ui_state = "menu"
clock = GL.clock  # you already have one

def screenLogic(now, mainUI):
    pair = GL.interactedWithNPC(now, GL.Entities)
    if not pair:
        return
    a, b = pair
    mainUI.bind_trainers(a.trainer, b.trainer)   # bind once you know them
    print(f"A was {a}, B was {b}")
    if b.battled:
        print("you already beat me")
        return

    # transition to battle
    GL.transition_iris_close(screen, duration_ms=500, center=(SCREEN_W // 2, SCREEN_H // 2))
    a.disable()
    GL.gameState = "battle"
    GL.useCamera = False

    # intro screen (modal loop that stays responsive)
    GL.BG = GL.MAPS_SURFACES[3]
    introUI = GUI.IntroUI(b)
    intro_start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - intro_start < 2000:
        evs = pygame.event.get()
        for e in evs:
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
        screen.blit(GL.BG, (0, 0))
        introUI.drawIntro(screen)
        pygame.display.flip()

    # switch to battle bg
    GL.BG = GL.MAPS_SURFACES[4]

def render_PkMn_frame(ui, events):
    screen.blit(GL.BG, (0, 0))
    ui.sync_from_models()
    choice = ui.drawPkMnSwap(screen, events)  # returns index/None
    pygame.display.flip()
    return choice

def render_PkMn_moves(ui, events):
    screen.blit(GL.BG, (0, 0))
    ui.sync_from_models()
    choice = ui.drawMoveChoice(screen, events)
    pygame.display.flip()
    return choice

def _draw_hp_bar(surf, rect, hp, max_hp):
    """Tiny helper for a GB-style HP bar."""
    x, y, w, h = rect
    pygame.draw.rect(surf, (0, 0, 0), (x-1, y-1, w+2, h+2), 1)      # border
    if max_hp <= 0:
        fill_w = 0
    else:
        pct = max(0.0, min(1.0, hp / max_hp))
        fill_w = int(w * pct)
    # simple color ramp (optional)
    color = (34, 177, 76) if fill_w > w*0.5 else (255, 201, 14) if fill_w > w*0.2 else (237, 28, 36)
    pygame.draw.rect(surf, color, (x, y, fill_w, h))

def renderHP(ui):
    if ui.user and ui.opponent:
        p0 = ui.user.party[0]
        e0 = ui.opponent.party[0]
        # adjust these rectangles to your layout
        _draw_hp_bar(screen, (242, 206, 115, 8), p0.stats["HP"], p0.max_hp)  # your Pokémon
        _draw_hp_bar(screen, (80,  52, 115, 8), e0.stats["HP"], e0.max_hp)

def render_battle_frame(screen, bg_surface, ui, events):
    """
    Draw the main battle HUD (names/levels/HP labels) using ui.drawMainScene().
    Optionally draws simple HP bars if trainers are bound.
    """
    # background
    screen.blit(bg_surface, (0, 0))

    # refresh labels from models (safe if not yet bound)
    ui.sync_from_models()

    # draw name/Lv/HP labels you set up in BattleUI.__init__
    choice = ui.drawMainScene(screen, events)

    # (Optional) HP bars — only if trainers are bound
      # opponent
    renderHP(ui)
    pygame.display.flip()
    return choice

def render_move_frame(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    choice = ui.drawMovesChoice(screen, events)
    ui.drawMainScene(screen, events)
    renderHP(ui)
    pygame.display.flip()
    return choice


def render_party_frame(screen, bg_surface, ui, events):
    """
    Draw the party selection list (built in ui._rebuild_party_widgets()) and
    return the selected index (int) or None if nothing clicked this frame.
    """

    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    choice_idx = ui.drawPkMnSwap(screen, events)  # returns int | None
    pygame.display.flip()
    return choice_idx

def wait_for_party_pick(screen, bg, ui):
    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                return None
        idx = render_party_frame(screen, bg, ui, events)
        if idx is not None:
            return idx

def wait_for_move_pick(screen, bg, ui):
    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                return None
        idx = render_move_frame(screen, bg, ui, events)
        if idx is not None:
            return idx

if __name__ == '__main__':
    run = True
    mainUI = GUI.BattleUI()  # <-- create once
    turn = 0
    while run:
        dt = clock.tick(60) / 1000.0
        now = pygame.time.get_ticks()

        # 1) events ONCE
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                run = False
            elif e.type == pygame.KEYDOWN:
                GL.player.on_keydown(e.key)

        keys = pygame.key.get_pressed()

        # 2) update world
        for ent in GL.Entities:
            ent.update(keys, dt, now)

        GL.check_what_your_interacting(GL.player.rect, now)
        screenLogic(now, mainUI)  # pass what it needs

        # 3) DRAW
        if not GL.useCamera or GL.gameState == "battle":
            if turn % 2 == 0:
                if battle_ui_state == "menu":
                    GL.BG = GL.MAPS_SURFACES[4]
                    choice = render_battle_frame(screen, GL.BG, mainUI, events)
                    if choice == 1:
                        battle_ui_state = "fight"
                    elif choice == 2:
                        battle_ui_state = "party"
                    elif choice == 3:
                        print("Bag")
                    elif choice == 4:
                        print("Run")

                elif battle_ui_state == "party":
                    GL.BG = GL.MAPS_SURFACES[5]
                    idx = wait_for_party_pick(screen, GL.BG, mainUI)
                    if idx is not None:
                       mainUI.user.swap_pokemon(idx, interactive=False)
                       mainUI.rebuild_party_widgets()
                       mainUI.rebuild_move_widgets()
                       #after picking (or if you implement a Cancel), go back:
                       battle_ui_state = "menu"

                elif battle_ui_state == "fight":
                    GL.BG = GL.MAPS_SURFACES[7]
                    idx = wait_for_move_pick(screen, GL.BG, mainUI)
                    if idx is not None:
                        dmg = pokemon.finalDamage(mainUI.user.party[0], mainUI.opponent.party[0], mainUI.user.party[0].moves[idx])
                        mainUI.opponent.party[0].stats["HP"] -= dmg
                        mainUI.sync_from_models()
                        battle_ui_state = "menu"

                turn += 2
                continue  # skip overworld draw

        # overworld camera path
        cam = GL.camera_rect_centered_on(
            GL.player.rect.center, pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
            SCREEN_W, SCREEN_H, GL.zoom
        )
        view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)
        view.blit(GL.BG.subsurface(cam), (0, 0))
        for ent in sorted(GL.Entities, key=lambda s: s.rect.bottom):
            view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y - cam.y))
        screen.blit(pygame.transform.scale(view, (SCREEN_W, SCREEN_H)), (0, 0))
        pygame.display.flip()

    pygame.quit()
