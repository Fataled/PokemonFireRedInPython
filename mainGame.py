import random
import pygame

import pkmnItems
from pokemon import recompute_stats, did_party_die

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')

import gameLogic as GL
GL.init_after_display()
import gameGUI as GUI
import pokemon
import bank as bnk
battle_ui_state = "menu"
clock = GL.clock
global a,b, prevMap, turn
prevMap = None
turn = 0
# put near the top (after globals)

def end_battle(outcome: str, mainUI):
    """outcome: 'win' | 'loss' | 'escape' | 'caught' """
    global battle_ui_state, turn, prevMap, a
    # mark opponent as battled if you won
    if outcome == "win":
        # mainUI.opponent is a Trainer; mark the actual NPC's trainer if needed
        try:
            mainUI.opponent.battled = True
        except Exception:
            pass

    elif outcome == "caught":
        print(f"You caught {mainUI.opponent.name}")

    # restore world
    GL.gameState = "overworld"
    if prevMap is not None:
        GL.BG = prevMap
    GL.useCamera = True
    # re-enable NPC 'a' if you disabled it
    try:
        a.enable()
    except Exception:
        pass

    # reset battle UI state so next battle starts clean
    battle_ui_state = "menu"
    turn = 0

def runWorld():
    bnk.player.evolvePkMn()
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

def screenLogic(now, mainUI):
    global a, b, prevMap
    pair = GL.interactedWithNPC(now, GL.Entities)
    if not pair:
        return
    a, b = pair
    mainUI.bind_trainers(bnk.player, b.trainer)   # bind once you know them
    print(f"A was {a}, B was {b}")
    if b.trainer.battled:
        print("you already beat me")
        GL.BG = prevMap
        runWorld()
        return

    # transition to battle
    GL.transition_iris_close(screen, duration_ms=500, center=(SCREEN_W // 2, SCREEN_H // 2))
    a.disable()
    GL.gameState = "battle"
    GL.useCamera = False

    for PkMn in mainUI.user.party:
        recompute_stats(PkMn)
        PkMn.apply_nature()

    for PkMn in mainUI.opponent.party:
        recompute_stats(PkMn)
        PkMn.apply_nature()


    # intro screen (modal loop that stays responsive)
    if prevMap is None:
        prevMap = GL.BG
    GL.BG = GL.MAPS_SURFACES[3]
    introUI = GUI.IntroUI(b)

    noPkMnImg = pygame.image.load("png_Files/ui_files/_noPokemonInSlot.png")
    scaledNone = pygame.transform.scale(noPkMnImg, (30,30))

    AlivePkMnImg = pygame.image.load("png_Files/ui_files/_alivePokemon.png")
    scaledAlive = pygame.transform.scale(AlivePkMnImg, (30, 30))

    intro_start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - intro_start < 2000:
        evs = pygame.event.get()
        for e in evs:
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
        screen.blit(GL.BG, (0, 0))
        introUI.drawIntro(screen)
        screen.blit(b.trainer.battleImg, (210,0))
        screen.blit(bnk.player.battleImg, (20, 120))

        for i in range(6):
            screen.blit(scaledNone, (55 + i * 20, 40))
            screen.blit(scaledNone, (212 + i * 20, 216))

        for PkMn in range(mainUI.user.partySize()):
            screen.blit(scaledAlive, (212 + PkMn * 20, 216))

        for PkMn in range(mainUI.opponent.partySize()):
            screen.blit(scaledAlive, (55 + PkMn * 20, 40))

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
    backImg = ui.user.party[0].species.backImg
    frontImg = ui.opponent.party[0].species.frontImg
    screen.blit(backImg, (20, 117))
    screen.blit(frontImg, (210, -20))

    choice = ui.drawMainScene(screen, events)

    # (Optional) HP bars — only if trainers are bound
      # opponent
    renderHP(ui)
    pygame.display.flip()
    return choice

def render_move_frame(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    frontImg = ui.opponent.party[0].species.frontImg
    screen.blit(frontImg, (210, -20))
    choice = ui.drawMovesChoice(screen, events)
    ui.drawContinuousStats(screen)
    renderHP(ui)
    pygame.display.flip()
    return choice

def render_item_frames(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    choice = ui.drawItemChoice(screen, events)
    ui.drawMenu(screen)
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

def wait_for_battle_choice(screen, bg, ui):
    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                return None
        idx = render_battle_frame(screen, bg, ui, events)
        if idx is not None:
            return idx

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

def wait_for_item_pick(screen, bg, ui):
    while True:
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                return None
        idx = render_item_frames(screen, bg, ui, events)
        if idx is not None:
            return idx

def trainerBattleSequence():
    global battle_ui_state, turn
    # --- Player turn (even) ---
    mainUI.rebuild_item_widgets()
    mainUI.rebuild_party_widgets()
    mainUI.rebuild_move_widgets()
    if turn % 2 == 0:
        if battle_ui_state == "menu":
            GL.BG = GL.MAPS_SURFACES[4]
            choice = wait_for_battle_choice(screen, GL.BG, mainUI)
            if choice == 1:
                battle_ui_state = "fight"
            elif choice == 2:
                battle_ui_state = "party"
            elif choice == 3:
                battle_ui_state = "bag"
            elif choice == 4:
                print("You can't run from a trainer")


        elif battle_ui_state == "party":
            GL.BG = GL.MAPS_SURFACES[5]
            idx = wait_for_party_pick(screen, GL.BG, mainUI)
            if idx is not None:
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets()
                    mainUI.rebuild_move_widgets()
                    turn += 1
                    battle_ui_state = "AI turn"
                elif idx == 'cancel':
                    battle_ui_state = "menu"
                # party switch consumes the turn -> hand to AI

        elif battle_ui_state == "bag":
            GL.BG = GL.MAPS_SURFACES[6]
            idx = wait_for_item_pick(screen, GL.BG, mainUI)

            if idx is not None:
                if isinstance(idx, pkmnItems.Items):
                    if idx.itemType == 'pokeball':
                        print("You can't catch another Trainers pokemon.... You monster")
                    elif idx.itemType == 'potion':
                        GL.BG = GL.MAPS_SURFACES[5]
                        pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                        pokemon.Trainer.healPkMn(mainUI.user, idx, pokemonChosen)
                        mainUI.sync_from_models()
                        turn += 1
                        battle_ui_state = "AI turn"
                    elif idx.itemType == 'revive':
                        GL.BG = GL.MAPS_SURFACES[5]
                        pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                        if pokemonChosen == 'cancel':
                            battle_ui_state = 'menu'
                        elif isinstance(pokemonChosen, int):
                            pokemon.Trainer.revivePkMn(mainUI.user, idx, pokemonChosen)
                            mainUI.sync_from_models()
                            turn += 1
                            battle_ui_state = "AI turn"
                elif idx == 'cancel':
                    battle_ui_state = "menu"

        elif battle_ui_state == "fight":
            GL.BG = GL.MAPS_SURFACES[7]
            idx = wait_for_move_pick(screen, GL.BG, mainUI)

            foe = mainUI.opponent.party[0]
            you = mainUI.user.party[0]

            # Start-of-turn status (sleep returns True if action is lost)
            if you.tick_status_start_of_turn():
                print("You r sleep")
                mainUI.sync_from_models()
                turn += 1
                battle_ui_state = "menu"  # hand control back to player
                return

            if you.check_paralysis():
                mainUI.sync_from_models()
                battle_ui_state ="AI turn"
                turn += 1
                return

            if idx is None:
                # nothing picked this frame; stay in 'fight'
                pass

            elif idx == 'cancel':
                # go back to the main menu
                battle_ui_state = "menu"

            elif isinstance(idx, int):
                # a move index was chosen
                dmg = pokemon.finalDamage(
                    mainUI.user.party[0],
                    mainUI.opponent.party[0],
                    mainUI.user.party[0].moves[idx]
                )
                mainUI.opponent.party[0].stats["HP"] -= dmg
                if mainUI.opponent.party[0].stats["HP"] <= 0:
                    mainUI.opponent.party[0].stats["HP"] = 0
                    if not pokemon.did_party_die(mainUI.opponent):
                        mainUI.opponent.swap_pokemon(interactive=False)
                    else:
                        print("You won")
                        end_battle("win", mainUI)
                        return  # leave the sequence immediately

                mainUI.sync_from_models()
                turn += 1
                battle_ui_state = "AI turn"

        # NOTE: No unconditional turn++ here.

    # --- AI turn (odd) ---
    elif battle_ui_state == "AI turn":
        GL.BG = GL.MAPS_SURFACES[4]
        render_battle_frame(screen, GL.BG, mainUI, events)

        foe = mainUI.opponent.party[0]
        you = mainUI.user.party[0]

        # Start-of-turn status (sleep returns True if action is lost)
        if foe.tick_status_start_of_turn():
            print("sleepy time")
            if not did_party_die(mainUI.opponent):
                mainUI.opponent.swap_pokemon(interactive=False)
            mainUI.sync_from_models()
            turn += 1
            battle_ui_state = "menu"  # hand control back to player
            return

        if foe.check_paralysis():
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            turn += 1
            return

        # --- AI picks one move and acts (no while time-waits) ---
        mv = random.randrange(len(foe.moves))
        dmg = pokemon.finalDamage(foe, you, foe.moves[mv])
        you.stats["HP"] -= dmg

        if you.stats["HP"] <= 0:
            you.stats["HP"] = 0
            if pokemon.did_party_die(mainUI.user):
                print("You lost")
                end_battle("loss", mainUI)
                return
            else:
                GL.BG = GL.MAPS_SURFACES[5]
                idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets()
                    mainUI.rebuild_move_widgets()

        # End-of-turn status (burn/poison chip, etc.)
        foe.tick_status_end_of_turn()
        you.tick_status_end_of_turn()

        mainUI.sync_from_models()
        turn += 1
        battle_ui_state = "menu"



def wildPkMnBattleSequence(opponent: pokemon.Pokemon):
    global turn, battle_ui_state,prevMap
    mainUI.bind_trainers(bnk.player, opponent)

    GL.transition_iris_close(screen, duration_ms=500, center=(SCREEN_W // 2, SCREEN_H // 2))
    a.disable()
    GL.useCamera = False

    for PkMn in mainUI.user.party:
        recompute_stats(PkMn)
        PkMn.apply_nature()

    # intro screen (modal loop that stays responsive)
    if prevMap is None:
        prevMap = GL.BG
    GL.BG = GL.MAPS_SURFACES[3]
    introUI = GUI.IntroUI(opponent)

    noPkMnImg = pygame.image.load("png_Files/ui_files/_noPokemonInSlot.png")
    scaledNone = pygame.transform.scale(noPkMnImg, (30, 30))

    AlivePkMnImg = pygame.image.load("png_Files/ui_files/_alivePokemon.png")
    scaledAlive = pygame.transform.scale(AlivePkMnImg, (30, 30))

    intro_start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - intro_start < 2000:
        evs = pygame.event.get()
        for e in evs:
            if e.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
        screen.blit(GL.BG, (0, 0))
        introUI.drawIntro(screen)
        screen.blit(opponent.species.frontImg, (210, 0))
        screen.blit(bnk.player.battleImg, (20, 120))

        for i in range(6):
            screen.blit(scaledNone, (55 + i * 20, 40))

        for PkMn in range(mainUI.user.partySize()):
            screen.blit(scaledAlive, (212 + PkMn * 20, 216))


        pygame.display.flip()

    # switch to battle bg
    GL.BG = GL.MAPS_SURFACES[4]






    # --- Player turn (even) ---
    if turn % 2 == 0:
        if battle_ui_state == "menu":
            GL.BG = GL.MAPS_SURFACES[4]
            choice = wait_for_battle_choice(screen, GL.BG, mainUI)
            if choice == 1:
                battle_ui_state = "fight"
            elif choice == 2:
                battle_ui_state = "party"
            elif choice == 3:
                battle_ui_state = 'bag'
            elif choice == 4:
                end_battle("escape", mainUI)


        elif battle_ui_state == "party":
            GL.BG = GL.MAPS_SURFACES[5]
            idx = wait_for_party_pick(screen, GL.BG, mainUI)
            if idx is not None:
                mainUI.user.swap_pokemon(idx, interactive=False)
                mainUI.rebuild_party_widgets()
                mainUI.rebuild_move_widgets()
                # party switch consumes the turn -> hand to AI
                turn += 1
                battle_ui_state = "AI turn"

        elif battle_ui_state == "bag":
            GL.BG = GL.MAPS_SURFACES[6]
            idx = wait_for_item_pick(screen, GL.BG, mainUI)
            if idx is not None:
                if idx.itemType == 'pokeball':
                    print("You can't catch another Trainers pokemon.... You monster")
                elif idx.itemType == 'potion':
                    GL.BG = GL.MAPS_SURFACES[5]
                    pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                    pokemon.Trainer.healPkMn(mainUI.user, idx, pokemonChosen)
                elif idx.itemType == 'revive':
                    GL.BG = GL.MAPS_SURFACES[5]
                    pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                    pokemon.Trainer.revivePkMn(mainUI.user, idx, pokemonChosen)
                mainUI.sync_from_models()
                turn += 1
                battle_ui_state = "AI turn"

        elif battle_ui_state == "fight":
            GL.BG = GL.MAPS_SURFACES[7]
            idx = wait_for_move_pick(screen, GL.BG, mainUI)
            if idx is not None:
                dmg = pokemon.finalDamage(
                    mainUI.user.party[0],
                    mainUI.opponent,
                    mainUI.user.party[0].moves[idx]
                )
                mainUI.opponent.stats["HP"] -= dmg
                if mainUI.opponent.stats["HP"] <= 0:
                    mainUI.opponent.stats["HP"] = 0
                    print("You won")
                    end_battle("win", mainUI)
                    # jump to next frame; the outer loop will draw overworld
                    return
                mainUI.sync_from_models()
                # player acted -> pass to AI
                turn += 1
                battle_ui_state = "AI turn"
        # --- AI turn (odd) ---
        else:
            if battle_ui_state == "AI turn":
                GL.BG = GL.MAPS_SURFACES[4]
                render_battle_frame(screen, GL.BG, mainUI, events)
                mv = random.randint(0, len(mainUI.opponent.moves) - 1)
                dmg = pokemon.finalDamage(
                    mainUI.opponent.party[0],
                    mainUI.user.party[0],
                    mainUI.opponent.moves[mv]
                )
                mainUI.user.party[0].stats["HP"] -= dmg
                if mainUI.user.party[0].stats["HP"] <= 0:
                    mainUI.user.party[0].stats["HP"] = 0
                    if pokemon.did_party_die(mainUI.user):
                        print("You lost")
                        end_battle("loss", mainUI)
                        return
                    else:
                        GL.BG = GL.MAPS_SURFACES[5]
                        idx = wait_for_party_pick(screen, GL.BG, mainUI)
                        if idx is not None:
                            mainUI.user.swap_pokemon(idx, interactive=False)
                            mainUI.rebuild_party_widgets()
                            mainUI.rebuild_move_widgets()

                mainUI.sync_from_models()
                # AI acted -> return control to player menu
                turn += 1
                battle_ui_state = "menu"





if __name__ == '__main__':
    run = True
    mainUI = GUI.BattleUI()# <-- create once
    mainUI.bind_trainers(bnk.player, None)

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

        colCheck = GL.check_what_your_interacting(GL.player.rect, now)
        if colCheck is not None:
            GL.gameState = "wild"
        screenLogic(now, mainUI)  # pass what it needs

        # 3) DRAW
        if GL.gameState == "overworld":
            runWorld()
        elif GL.gameState == "battle":
            trainerBattleSequence()
        elif GL.gameState == "wild":
            wildPkMnBattleSequence(colCheck)


    pygame.quit()
