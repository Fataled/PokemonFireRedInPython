import pygame

pygame.init()
SCREEN_W, SCREEN_H = 400, 400
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')
import gameLogic as GL
GL.init_after_display()
import gameGUI as GUI
import pokemon
import bank as bnk
import pkmnItems
from pokemon import recompute_stats, did_party_die
import random
from TrainerImgs import TRAINERS
battle_ui_state = "start"
clock = GL.clock
global a,b

visible_npc_ids = set()
last_map = None
last_cam_chunk = None
turn = 0
def blit_contain(screen, img, dest_size=(400, 400), fill_color=(0,0,0)):
    iw, ih = img.get_size()
    dw, dh = dest_size
    scale = min(dw/iw, dh/ih)             # contain (fit inside)
    nw, nh = int(iw*scale), int(ih*scale)
    scaled = pygame.transform.smoothscale(img, (nw, nh))

    # clear screen so the previous bg never peeks through
    screen.fill(fill_color)

    # center
    x = (dw - nw) // 2
    y = (dh - nh) // 2
    screen.blit(scaled, (x, y))

def _cam_chunk(rect, size=128):
    return rect.x // size, rect.y // size

def refresh_npc_visibility(cam):
    global last_map, last_cam_chunk, visible_npc_ids
    # early exit unless map or coarse camera chunk changed
    chunk = _cam_chunk(cam)
    if last_map == GL.currMap and last_cam_chunk == chunk:
        return
    last_map = GL.currMap
    last_cam_chunk = chunk

    # compute new visible set (by map + on screen)
    new_visible = {
        id(n) for n in GL.NPCs
        if n.mapID == GL.currMap and n.rect.colliderect(cam)
    }

    # enable/disable using deltas
    old_visible = visible_npc_ids
    to_enable  = new_visible - old_visible
    to_disable = old_visible - new_visible

    # quick id->obj map
    idx = {id(n): n for n in GL.NPCs}

    for nid in to_enable:
        npc = idx[nid]
        if not npc.enabled:
            npc.enable()

    for nid in to_disable:
        npc = idx[nid]
        if npc.enabled:
            npc.disable()

    visible_npc_ids = new_visible

# put near the top (after globals)
def end_battle(outcome: str, mainUI):
    global battle_ui_state, turn, a
    if outcome == "win":
        try: mainUI.opponent.battled = True
        except Exception: pass
    elif outcome == "capture":
        print(f"You caught {getattr(mainUI.opponent, 'name', '??')}")
    elif outcome == "escape":
        print("You got away safely.")
    elif outcome == "loss":
        print("You blacked out!")

    GL.gameState = "overworld"
    if GL.prevMap is not None:
        GL.BG = GL.prevMap
    GL.useCamera = True
    try: a.enable()
    except Exception: pass
    battle_ui_state = "menu"
    turn = 0

def runWorld():
    bnk.player.evolvePkMn()

    cam = GL.camera_rect_centered_on(
        GL.player.rect.center, pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
        SCREEN_W, SCREEN_H, GL.zoom
    )

    refresh_npc_visibility(cam)

    view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)
    view.blit(GL.BG, (0, 0), area=cam)

    # only entities on this map (+ player), and optionally inside camera
    visible_npcs = [n for n in GL.NPCs if getattr(n, "mapID", None) == GL.currMap and n.rect.colliderect(cam)]
    vis_ids = {id(n) for n in visible_npcs}
    for npc in GL.NPCs:
        should = id(npc) in vis_ids
        if npc.enabled != should:
            npc.enable() if should else npc.disable()

    to_draw = [GL.player] + visible_npcs

    for ent in sorted(to_draw, key=lambda s: s.rect.bottom):
        view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y - cam.y))

    # ✨ Clear the screen, then scale the view up to 400x400
    screen.fill((0, 0, 0))
    screen.blit(pygame.transform.scale(view, (SCREEN_W, SCREEN_H)), (0, 0))
    pygame.display.flip()

# --- build once before the loop ---
# --- build once before the loop (put with your other globals) ---
try:
    # if your original TrainerImgs exposes these friendly indices:
    from TrainerImgs import TRAINER_BACK_IDX
    RED_BACK_IMG = TRAINERS.back(TRAINER_BACK_IDX["red"], scale_to=(160, 160))
except Exception:
    # fallback: Red is back index 0 on the original sheet
    RED_BACK_IMG = TRAINERS.back(0, scale_to=(160, 160))
noPkMnImg = pygame.image.load("png_Files/ui_files/_noPokemonInSlot.png")
scaledNone = pygame.transform.scale(noPkMnImg, (30, 30))
AlivePkMnImg = pygame.image.load("png_Files/ui_files/_alivePokemon.png")
scaledAlive = pygame.transform.scale(AlivePkMnImg, (30, 30))

# build once near your globals, after TRAINERS is constructed
RED_IMG = TRAINERS.safe_red_back(scale_to=(160,160))

def screenLogic(now, mainUI):
    global a, b

    pair = GL.interactedWithNPC(now, GL.Entities)
    if not pair:
        return
    a, b = pair

    if isinstance(b, GL.TrainerNPC):
        mainUI.bind_trainers(bnk.player, b.trainer)
        if b.trainer.battled:
            print("you already beat me")
            if GL.prevMap is not None:
                GL.BG = GL.prevMap
            mainUI.bind_trainers(bnk.player, None)
            runWorld()
            return
    else:
        mainUI.bind_trainers(bnk.player, b)

    GL.transition_iris_close(screen, duration_ms=500, center=(SCREEN_W // 2, SCREEN_H // 2))
    a.disable()
    GL.gameState = "battle"
    GL.useCamera = False

    for PkMn in mainUI.user.party:
        recompute_stats(PkMn)
        PkMn.apply_nature()
    if isinstance(b, pokemon.Pokemon):
        b.apply_nature(); recompute_stats(b)
    else:
        for PkMn in mainUI.opponent.party:
            recompute_stats(PkMn); PkMn.apply_nature()

    # intro: Red back only (hold → slide left)
    GL.BG = GL.BattleSurfaces[0]
    introUI = GUI.IntroUI(b)

    HOLD_TIME  = 300
    SLIDE_TIME = 600
    TOTAL_TIME = HOLD_TIME + SLIDE_TIME

    start_pos   = pygame.Vector2(20, 120)
    offscreen_x = -RED_IMG.get_width() - 10
    end_pos     = pygame.Vector2(offscreen_x, start_pos.y)

    def ease_out_cubic(u: float) -> float:
        u = max(0.0, min(1.0, u)); return 1.0 - (1.0 - u) ** 3

    t0 = pygame.time.get_ticks()
    while True:
        now2 = pygame.time.get_ticks()
        t = now2 - t0
        if t >= TOTAL_TIME:
            break

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit

        screen.blit(GL.BG, (0, 0))
        introUI.drawIntro(screen)

        opp_img = getattr(getattr(b, "trainer", None), "battleImg", None)
        if opp_img:
            screen.blit(opp_img, (210, 0))

        if t < HOLD_TIME:
            trainer_pos = start_pos
        else:
            u = (t - HOLD_TIME) / SLIDE_TIME
            trainer_pos = start_pos.lerp(end_pos, ease_out_cubic(u))

        screen.blit(RED_IMG, trainer_pos)

        # party markers (unchanged)
        for i in range(6):
            screen.blit(scaledNone, (55 + i * 20, 40))
            screen.blit(scaledNone, (212 + i * 20, 216))
        for i in range(mainUI.user.partySize()):
            screen.blit(scaledAlive, (212 + i * 20, 216))
        for i in range(mainUI.opponent.partySize()):
            screen.blit(scaledAlive, (55 + i * 20, 40))

        pygame.display.flip()

    GL.BG = GL.BattleSurfaces[1]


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
        if isinstance(ui.opponent, pokemon.Pokemon):
            e0 = ui.opponent
        else:
            e0 = ui.opponent.party[0]
        # adjust these rectangles to your layout
        _draw_hp_bar(screen, (242, 206, 115, 8), p0.stats["HP"], p0.max_hp)  # your Pokémon
        _draw_hp_bar(screen, (80,  52, 115, 8), e0.stats["HP"], e0.max_hp)


# noinspection PyUnboundLocalVariable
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
    backImg = ui.user.party[0].backImg

    if isinstance(ui.opponent, pokemon.Trainer):
        frontImg = ui.opponent.party[0].frontImg
    elif isinstance(ui.opponent, pokemon.Pokemon):
        frontImg = ui.opponent.species.frontImg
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
    if isinstance(ui.opponent, pokemon.Trainer):
        frontImg = ui.opponent.party[0].species.frontImg
    else:
        frontImg = ui.opponent.species.frontImg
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

# set once at battle start:

def trainerBattleSequence():
    global battle_ui_state, turn

    mainUI.rebuild_item_widgets()
    mainUI.rebuild_party_widgets()
    mainUI.rebuild_move_widgets()

    you = mainUI.user.party[0]
    foe = mainUI.opponent.party[0]

    # 1) Decide order once per turn
    if battle_ui_state == "start":
        p_spe = you.effStats['Spe']
        o_spe = foe.effStats['Spe']
        if p_spe > o_spe:
            battle_ui_state = "menu"
        elif p_spe < o_spe:
            battle_ui_state = "AI turn"
        else:
            # tie-breaker (pick one; or flip each turn)
            battle_ui_state = random.choice(("menu", "AI turn"))
        return  # <-- stop here this frame

    # 2) Player main menu
    if battle_ui_state == "menu":
        GL.BG = GL.BattleSurfaces[1]
        choice = wait_for_battle_choice(screen, GL.BG, mainUI)
        if choice is None:
            return  # still waiting for input, stay in menu
        if choice == 1:
            battle_ui_state = "fight"
        elif choice == 2:
            battle_ui_state = "party"
        elif choice == 3:
            battle_ui_state = "bag"
        elif choice == 4:
            print("You can't run from a trainer")
            # stay in menu
        return

    # 3) Party
    if battle_ui_state == "party":
        GL.BG = GL.BattleSurfaces[2]
        idx = wait_for_party_pick(screen, GL.BG, mainUI)
        if idx is None:
            return  # waiting
        if idx == 'cancel':
            battle_ui_state = "menu"
            return
        if isinstance(idx, int):
            mainUI.user.swap_pokemon(idx, interactive=False)
            mainUI.rebuild_party_widgets()
            mainUI.rebuild_move_widgets()
            battle_ui_state = "AI turn"  # switch uses your turn
        return

    # 4) Bag
    if battle_ui_state == "bag":
        GL.BG = GL.BattleSurfaces[3]
        idx = wait_for_item_pick(screen, GL.BG, mainUI)
        if idx is None:
            return  # waiting
        if idx == 'cancel':
            battle_ui_state = "menu"
            return
        if isinstance(idx, pkmnItems.Items):
            if idx.itemType == 'pokeball':
                print("You can't catch another Trainer's Pokémon.")
                return
            elif idx.itemType == 'potion':
                GL.BG = GL.BattleSurfaces[2]
                pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                if pokemonChosen is None:
                    return
                if pokemonChosen != 'cancel':
                    pokemon.Trainer.healPkMn(mainUI.user, idx, pokemonChosen)
                    mainUI.sync_from_models()
                    battle_ui_state = "AI turn"
                else:
                    battle_ui_state = "menu"
                return
            elif idx.itemType == 'revive':
                GL.BG = GL.BattleSurfaces[2]
                pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                if pokemonChosen is None:
                    return
                if pokemonChosen == 'cancel':
                    battle_ui_state = 'menu'
                elif isinstance(pokemonChosen, int):
                    pokemon.Trainer.revivePkMn(mainUI.user, idx, pokemonChosen)
                    mainUI.sync_from_models()
                    battle_ui_state = "AI turn"
                return

    # 5) Fight
    if battle_ui_state == "fight":
        GL.BG = GL.BattleSurfaces[4]
        idx = wait_for_move_pick(screen, GL.BG, mainUI)

        you = mainUI.user.party[0]   # refresh after possible swaps
        foe = mainUI.opponent.party[0]

        if you.tick_status_start_of_turn():
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return
        if you.check_paralysis():
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return

        if idx is None:
            return  # waiting in fight menu
        if idx == 'cancel':
            battle_ui_state = "menu"
            return

        if isinstance(idx, int):
            dmg = pokemon.finalDamage(you, foe, you.moves[idx])
            foe.stats["HP"] -= dmg
            if foe.stats["HP"] <= 0:
                foe.stats["HP"] = 0
                if not pokemon.did_party_die(mainUI.opponent):
                    mainUI.opponent.swap_pokemon(interactive=False)
                else:
                    print("You won")
                    end_battle("win", mainUI)
                    return
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return

    # 6) AI turn
    if battle_ui_state == "AI turn":
        GL.BG = GL.BattleSurfaces[2]
        render_battle_frame(screen, GL.BG, mainUI, events)

        you = mainUI.user.party[0]
        foe = mainUI.opponent.party[0]

        if foe.tick_status_start_of_turn():
            if not did_party_die(mainUI.opponent):
                mainUI.opponent.swap_pokemon(interactive=False)
            mainUI.sync_from_models()
            battle_ui_state = "menu"
            return

        if foe.check_paralysis():
            mainUI.sync_from_models()
            battle_ui_state = "menu"
            return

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
                GL.BG = GL.BattleSurfaces[2]
                idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets()
                    mainUI.rebuild_move_widgets()

        foe.tick_status_end_of_turn()
        you.tick_status_end_of_turn()
        mainUI.sync_from_models()

        battle_ui_state = "start"   # next turn: re-evaluate speed
        turn += 1
        return



def wildPkMnBattleSequence():
    global battle_ui_state, turn

    # Keep widgets in sync each frame (same as trainer battle)
    mainUI.rebuild_item_widgets()
    mainUI.rebuild_party_widgets()
    mainUI.rebuild_move_widgets()

    you = mainUI.user.party[0]  # <- wild: single Pokemon object
    foe = mainUI.opponent
    # 1) Decide order once per turn
    if battle_ui_state == "start":
        p_spe = you.effStats['Spe']
        o_spe = foe.effStats['Spe']
        if p_spe > o_spe:
            battle_ui_state = "menu"
        elif p_spe < o_spe:
            battle_ui_state = "AI turn"
        else:
            battle_ui_state = random.choice(("menu", "AI turn"))  # tie-breaker
        return  # stop here this frame

    # 2) Player main menu
    if battle_ui_state == "menu":
        GL.BG = GL.BattleSurfaces[1]
        choice = wait_for_battle_choice(screen, GL.BG, mainUI)
        if choice is None:
            return  # still waiting for input
        if choice == 1:
            battle_ui_state = "fight"
        elif choice == 2:
            battle_ui_state = "party"
        elif choice == 3:
            battle_ui_state = "bag"
        elif choice == 4:
            # Wild battles allow running
            end_battle("escape", mainUI)
            return
        return

    # 3) Party
    if battle_ui_state == "party":
        GL.BG = GL.BattleSurfaces[2]
        idx = wait_for_party_pick(screen, GL.BG, mainUI)
        if idx is None:
            return  # waiting
        if idx == 'cancel':
            battle_ui_state = "menu"
            return
        if isinstance(idx, int):
            mainUI.user.swap_pokemon(idx, interactive=False)
            mainUI.rebuild_party_widgets()
            mainUI.rebuild_move_widgets()
            battle_ui_state = "AI turn"  # switch uses your turn
        return

    # 4) Bag
    if battle_ui_state == "bag":
        GL.BG = GL.BattleSurfaces[3]
        item = wait_for_item_pick(screen, GL.BG, mainUI)
        if item is None:
            return  # waiting
        if item == 'cancel':
            battle_ui_state = "menu"
            return

        if isinstance(item, pkmnItems.Items):
            if item.itemType == 'pokeball':
                if mainUI.user.catchPkMn(foe, item):
                  end_battle("capture", mainUI)
                  GL.last_wild_at = now
                else:
                    battle_ui_state = "AI turn"
                return
            elif item.itemType == 'potion':
                GL.BG = GL.BattleSurfaces[3]
                target_idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if target_idx is None:
                    return
                if target_idx != 'cancel':
                    pokemon.Trainer.healPkMn(mainUI.user, item, target_idx)
                    mainUI.sync_from_models()
                    battle_ui_state = "AI turn"
                else:
                    battle_ui_state = "menu"
                return
            elif item.itemType == 'revive':
                GL.BG = GL.BattleSurfaces[3]
                target_idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if target_idx is None:
                    return
                if target_idx == 'cancel':
                    battle_ui_state = 'menu'
                elif isinstance(target_idx, int):
                    pokemon.Trainer.revivePkMn(mainUI.user, item, target_idx)
                    mainUI.sync_from_models()
                    battle_ui_state = "AI turn"
                return

    # 5) Fight
    if battle_ui_state == "fight":
        GL.BG = GL.BattleSurfaces[4]
        idx = wait_for_move_pick(screen, GL.BG, mainUI)

        you = mainUI.user.party[0]   # refresh after possible swaps
        foe = mainUI.opponent

        if you.tick_status_start_of_turn():
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return
        if you.check_paralysis():
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return

        if idx is None:
            return  # waiting in fight menu
        if idx == 'cancel':
            battle_ui_state = "menu"
            return

        if isinstance(idx, int):
            dmg = pokemon.finalDamage(you, foe, you.moves[idx])
            foe.stats["HP"] -= dmg
            if foe.stats["HP"] <= 0:
                foe.stats["HP"] = 0
                if not pokemon.did_party_die(mainUI.opponent):
                    mainUI.opponent.swap_pokemon(interactive=False)
                else:
                    print("You won")
                    end_battle("win", mainUI)
                    GL.last_wild_at = now
                    return
            mainUI.sync_from_models()
            battle_ui_state = "AI turn"
            return

    # 6) AI turn
    if battle_ui_state == "AI turn":
        GL.BG = GL.BattleSurfaces[1]
        events = pygame.event.get()  # if your renderer needs events
        render_battle_frame(screen, GL.BG, mainUI, events)

        you = mainUI.user.party[0]

        # Start-of-turn status
        if foe.tick_status_start_of_turn():
            mainUI.sync_from_models()
            battle_ui_state = "menu"
            return
        if foe.check_paralysis():
            mainUI.sync_from_models()
            battle_ui_state = "menu"
            return

        mv = random.randrange(len(foe.moves))
        dmg = pokemon.finalDamage(foe, you, foe.moves[mv])
        you.stats["HP"] -= dmg

        if you.stats["HP"] <= 0:
            you.stats["HP"] = 0
            if pokemon.did_party_die(mainUI.user):
                print("You lost")
                end_battle("loss", mainUI)
                GL.last_wild_at = now
                return
            else:
                GL.BG = GL.MAPS_SURFACES[5]
                idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets()
                    mainUI.rebuild_move_widgets()

        foe.tick_status_end_of_turn()
        you.tick_status_end_of_turn()
        mainUI.sync_from_models()

        battle_ui_state = "start"   # next turn: re-evaluate speed
        turn += 1
        return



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
        # example in your main loop:
        for ent in [GL.player] + [e for e in GL.Entities
                                  if (e is not GL.player) and getattr(e, "mapID", None) == GL.currMap]:
            ent.update(keys, dt, now)

        colCheck = GL.check_what_your_interacting(GL.player.rect, now)
        if isinstance(colCheck, pokemon.Pokemon):
            GL.gameState = "wild"
            mainUI.bind_trainers(bnk.player, colCheck)
        if isinstance(mainUI.opponent, pokemon.Pokemon|pokemon.Trainer):
            screenLogic(now, mainUI)  # pass what it needs

        # 3) DRAW
        if GL.gameState == "overworld":
            runWorld()
        elif GL.gameState == "battle":
            trainerBattleSequence()
        elif GL.gameState == "wild":
            wildPkMnBattleSequence()


    pygame.quit()
