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
global a
b = None
battle_active = False
turn_order = ()
turn_phase = 0
PACE = {
    "before_action": 200,   # brief wind-up before an action
    "after_hit":    400,    # show HP drop before next phase
    "after_ko":     650,    # linger a bit longer on a KO
    "after_switch": 500,    # pause after switching Pokémon
    "between_turns":350,    # brief pause when a new turn starts
}
next_ready_time = 0
visible_npc_ids = set()
last_map = None
last_cam_chunk = None
turn = 0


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
    global battle_ui_state, turn, a, b, battle_active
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
    try:
        a.enable()
    except Exception:
        pass

    b = None
    mainUI.bind_trainers(bnk.player, b)# <-- so the NPC path can be entered for the next trainer
    battle_active = False
    battle_ui_state = "start"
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

pokeballbar = pygame.image.load("png_Files/PokeballBar.png")
pokeballbar = pygame.transform.scale_by(pokeballbar, 2)

pokeballbarE = pygame.transform.rotate(pokeballbar, 180)
pokeballbarE = pygame.transform.flip(pokeballbarE, False, True)


AlivePkMnImg = pygame.image.load("png_Files/pokeballNew.png")
scaledAlive = pygame.transform.scale(AlivePkMnImg, (20, 20))

# build once near your globals, after TRAINERS is constructed
RED_IMG = TRAINERS.safe_red_back(scale_to=(160,160))

def screenLogic(mainUI):
    global a, b, battle_active

    # prevent double entry
    if battle_active:
        return
    battle_active = True

    # bind once; then replace b with the actual Trainer (not the NPC wrapper)
    if isinstance(b, GL.TrainerNPC):
        mainUI.bind_trainers(bnk.player, b.trainer)
        if b.trainer.battled:
            print("you already beat me")
            b = None
            mainUI.bind_trainers(bnk.player, b)
            if GL.prevMap is not None:
                GL.BG = GL.prevMap
            mainUI.bind_trainers(bnk.player, None)
            battle_active = False  # reset the guard
            runWorld()
            return
        b = b.trainer        # <-- IMPORTANT: stop retriggering the isinstance(NPC) check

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

    start_pos   = pygame.Vector2(20, 130)
    offscreen_x = -RED_IMG.get_width() - 10
    end_pos     = pygame.Vector2(offscreen_x, start_pos.y)

    def ease_out_cubic(u: float) -> float:
        u = max(0.0, min(1.0, u)); return 1.0 - (1.0 - u) ** 3

    t0 = pygame.time.get_ticks()
    while True:
        now = pygame.time.get_ticks()
        t = now - t0
        if t >= TOTAL_TIME:
            break

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit

        screen.blit(GL.BG, (0, 0))
        introUI.drawIntro(screen)

        opp_img = b.battleImg if isinstance(b, pokemon.Trainer) else b.frontImg
        if opp_img:
            screen.blit(opp_img, (210, 0))

        if t < HOLD_TIME:
            trainer_pos = start_pos
        else:
            u = (t - HOLD_TIME) / SLIDE_TIME
            trainer_pos = start_pos.lerp(end_pos, ease_out_cubic(u))

        screen.blit(RED_IMG, trainer_pos)

        screen.blit(pokeballbar, (190, 220))
        screen.blit(pokeballbarE, (0, 50))

        # party markers (unchanged)
        for i in range(mainUI.user.partySize()):
            screen.blit(scaledAlive, (230 + i * 20, 220))
        for i in range(mainUI.opponent.partySize()):
            screen.blit(scaledAlive, (155 - i * 20, 50))

        pygame.display.flip()

    GL.BG = GL.BattleSurfaces[1]

def _lerp_color(a, b, t: float):
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))

def _hp_color(pct: float):
    """
    Smoothly blend RED -> YELLOW -> GREEN as HP goes 0% -> 100%.
    """
    pct = max(0.0, min(1.0, pct))
    RED     = (237, 28, 36)
    YELLOW  = (255, 211, 67)
    GREEN   = (34, 177, 76)

    if pct < 0.5:
        # 0..0.5  : RED -> YELLOW
        t = pct / 0.5
        return _lerp_color(RED, YELLOW, t)
    else:
        # 0.5..1 : YELLOW -> GREEN
        t = (pct - 0.5) / 0.5
        return _lerp_color(YELLOW, GREEN, t)

def _shade(c, a=40):  # quick lighten/darken helpers
    return min(c[0] + a, 255), min(c[1] + a, 255), min(c[2] + a, 255)
def _dark(c, a=40):
    return max(c[0] - a, 0), max(c[1] - a, 0), max(c[2] - a, 0)

def _draw_hp_fill(surf, rect, hp, max_hp, *, glossy=True, segmented=False):
    """
    Draw ONLY the green→red fill inside `rect`.
    You should draw your outline image separately (on top).

    glossy=True  : 1px highlight at top + 1px dark line at bottom (GBA vibe)
    segmented=True: draw subtle vertical separators every 2px (optional)
    """
    x, y, w, h = rect
    if w <= 0 or h <= 0 or max_hp <= 0:
        return

    pct = max(0.0, min(1.0, hp / float(max_hp)))
    fill_w = int(w * pct)
    if fill_w <= 0:
        return

    base = _hp_color(pct)

    # fill base
    pygame.draw.rect(surf, base, (x, y, fill_w, h))

    # optional FRLG-ish gloss: light top edge, dark bottom edge
    if glossy and h >= 3:
        pygame.draw.line(surf, _shade(base, 55), (x, y), (x + fill_w - 1, y))
        pygame.draw.line(surf, _dark(base, 55),  (x, y + h - 1), (x + fill_w - 1, y + h - 1))

    # optional subtle segment separators (every 2 px)
    if segmented and fill_w > 2:
        sep_col = _dark(base, 30)
        for sx in range(x + 2, x + fill_w, 2):
            surf.fill(sep_col, (sx, y + 1, 1, max(1, h - 2)))

def renderHP(ui):
    if ui.user and ui.opponent:
        p0 = ui.user.party[0]
        if isinstance(ui.opponent, pokemon.Pokemon):
            e0 = ui.opponent
        else:
            e0 = ui.opponent.party[0]

        img = pygame.image.load("png_Files/HPCover.png").convert_alpha()
        img = pygame.transform.scale_by(img, 2.2)
        # adjust these rectangles to your layout
        _draw_hp_fill(screen, (270, 253, 115, 8), p0.stats["HP"], p0.max_hp, glossy=True, segmented=False)
        _draw_hp_fill(screen, (80,  53, 115, 8), e0.stats["HP"], e0.max_hp, glossy=True, segmented=False)
        screen.blit(img, (50, 50))
        screen.blit(img, (240, 250))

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
    screen.blit(backImg, (20, 140))
    screen.blit(frontImg, (210, 0))
    bar = pygame.image.load('png_Files/MainUIBaNewr.png').convert_alpha()
    screen.blit(bar, (0, 290))
    ui.drawContinuousStats(screen)
    choice = ui.drawMainScene(screen, events)
    # (Optional) HP bars — only if trainers are bound
      # opponent
    renderHP(ui)
    pygame.display.flip()
    return choice

def render_move_frame(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    backImg = ui.user.party[0].backImg
    if isinstance(ui.opponent, pokemon.Trainer):
        frontImg = ui.opponent.party[0].species.frontImg
    else:
        frontImg = ui.opponent.species.frontImg
    screen.blit(backImg, (20, 140))
    screen.blit(frontImg, (210, 0))
    overlay = pygame.image.load('png_Files/BattleUIOverlay.png').convert_alpha()
    screen.blit(overlay, (0, 293))
    choice = ui.drawMovesChoice(screen, events)
    ui.drawContinuousStats(screen)
    renderHP(ui)
    pygame.display.flip()
    return choice

def render_item_frames(screen, bg_surface, ui, events):
    screen.blit(bg_surface, (0, 0))
    ui.sync_from_models()
    choice = ui.drawItemChoice(screen, events)
    pygame.display.flip()
    return choice

def _ensure_party_widgets(mainUI):
    # Build the party buttons once if they aren't present
    if not getattr(mainUI, "_selectPkMnWidgets", None) or mainUI.selectPkMnLen() == 13:
        mainUI.rebuild_party_widgets()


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
            if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                return 'cancel'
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
def _next_phase():
    # uses the globals declared at top of function
    global turn_phase, turn_order, battle_ui_state, turn
    turn_phase += 1
    if turn_phase < 2:
        battle_ui_state = turn_order[turn_phase]  # other side acts now
    else:
        battle_ui_state = "start"  # new turn next frame
        turn += 1

def _now_ms():
    return pygame.time.get_ticks()

def _pause(ms_key_or_int):
    """Schedule a short, non-blocking pause."""
    global next_ready_time
    ms = PACE[ms_key_or_int] if isinstance(ms_key_or_int, str) else int(ms_key_or_int)
    next_ready_time = _now_ms() + ms

def trainerBattleSequence():
    global battle_ui_state, turn, turn_order, turn_phase, next_ready_time

    you = mainUI.user.party[0]
    foe = mainUI.opponent.party[0]

    # --- pacing gate (render only) ---
    if _now_ms() < next_ready_time:
        # draw current frame so HP bars etc. update; do NOT rebuild widgets here
        render_battle_frame(screen, GL.BG, mainUI, pygame.event.get())
        return

    # --- decide order once per turn ---
    if battle_ui_state == "start":
        p_spe = you.effStats['Spe']; o_spe = foe.effStats['Spe']
        if p_spe > o_spe:
            turn_order = ("menu", "AI turn")
        elif p_spe < o_spe:
            turn_order = ("AI turn", "menu")
        else:
            turn_order = random.choice((("menu","AI turn"), ("AI turn","menu")))
        turn_phase = 0
        battle_ui_state = turn_order[turn_phase]
        _pause("between_turns")
        return

    # --- RESTORED: player main menu (buttons) ---
    if battle_ui_state == "menu":
        GL.BG = GL.BattleSurfaces[1]
        choice = wait_for_battle_choice(screen, GL.BG, mainUI)
        if choice is None:
            return  # still waiting on click/hover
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

    # --- party switch ---
    if battle_ui_state == "party":
        GL.BG = GL.BattleSurfaces[2]
        _ensure_party_widgets(mainUI)
        idx = wait_for_party_pick(screen, GL.BG, mainUI)
        if idx is None: return
        if idx == 'cancel':
            battle_ui_state = "menu"; return
        if isinstance(idx, int):
            mainUI.user.swap_pokemon(idx, interactive=False)
            # clear picker & flip to battle HUD immediately
            mainUI.clearSelectPkMn()
            mainUI.rebuild_move_widgets()
            GL.BG = GL.BattleSurfaces[1]
            mainUI.sync_from_models()
            _pause("after_switch")
            _next_phase()
        return

    # --- bag actions ---
    if battle_ui_state == "bag":
        GL.BG = GL.BattleSurfaces[3]
        idx = wait_for_item_pick(screen, GL.BG, mainUI)
        if idx is None: return
        if idx == 'cancel':
            battle_ui_state = "menu"; return

        if isinstance(idx, pkmnItems.Items):
            if idx.itemType == 'pokeball':
                print("You can't catch another Trainer's Pokémon.")
                return

            elif idx.itemType == 'potion':
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                if pokemonChosen is None: return
                if pokemonChosen != 'cancel':
                    pokemon.Trainer.healPkMn(mainUI.user, idx, pokemonChosen)
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    _next_phase()
                else:
                    battle_ui_state = "menu"
                return

            elif idx.itemType == 'revive':
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                pokemonChosen = wait_for_party_pick(screen, GL.BG, mainUI)
                if pokemonChosen is None: return
                if pokemonChosen == 'cancel':
                    battle_ui_state = 'menu'
                elif isinstance(pokemonChosen, int):
                    pokemon.Trainer.revivePkMn(mainUI.user, idx, pokemonChosen)
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    _next_phase()
                return

    # --- fight ---
    if battle_ui_state == "fight":
        GL.BG = GL.BattleSurfaces[4]
        idx = wait_for_move_pick(screen, GL.BG, mainUI)

        you = mainUI.user.party[0]; foe = mainUI.opponent.party[0]

        if you.tick_status_start_of_turn():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return
        if you.check_paralysis():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return

        if idx is None: return
        if idx == 'cancel':
            battle_ui_state = "menu"; return

        if isinstance(idx, int):
            dmg = pokemon.finalDamage(you, foe, you.moves[idx])
            foe.stats["HP"] -= dmg
            mainUI.sync_from_models()

            if foe.stats["HP"] <= 0:
                foe.stats["HP"] = 0
                _pause("after_ko")
                if not pokemon.did_party_die(mainUI.opponent):
                    mainUI.opponent.swap_pokemon(interactive=False)
                    mainUI.rebuild_party_widgets()
                    mainUI.rebuild_move_widgets()
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    battle_ui_state = "start"  # end turn on KO
                else:
                    end_battle("win", mainUI)
                return

            _pause("after_hit")
            _next_phase()
            return

    # --- AI turn ---
    if battle_ui_state == "AI turn":
        GL.BG = GL.BattleSurfaces[1]
        render_battle_frame(screen, GL.BG, mainUI, pygame.event.get())

        you = mainUI.user.party[0]; foe = mainUI.opponent.party[0]

        if foe.tick_status_start_of_turn():
            if not did_party_die(mainUI.opponent):
                mainUI.opponent.swap_pokemon(interactive=False)
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return

        if foe.check_paralysis():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return

        mv = random.randrange(len(foe.moves))
        dmg = pokemon.finalDamage(foe, you, foe.moves[mv])
        you.stats["HP"] -= dmg
        mainUI.sync_from_models()

        if you.stats["HP"] <= 0:
            you.stats["HP"] = 0
            _pause("after_ko")
            if pokemon.did_party_die(mainUI.user):
                end_battle("loss", mainUI); return
            else:
                # player must pick replacement; end the turn after switch
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets(); mainUI.rebuild_move_widgets()
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    battle_ui_state = "start"
                    return
                return  # still choosing

        # no KO: finish status, give player their phase
        foe.tick_status_end_of_turn(); you.tick_status_end_of_turn()
        mainUI.sync_from_models()
        _pause("after_hit")
        _next_phase()
        return


def wildPkMnBattleSequence():
    global battle_ui_state, turn, turn_order, turn_phase, next_ready_time

    # --- non-blocking pause gate ---
    if _now_ms() < next_ready_time:
        render_battle_frame(screen, GL.BG, mainUI, pygame.event.get())
        return

    you = mainUI.user.party[0]      # player mon
    foe = mainUI.opponent           # wild mon (single)

    # --- decide order once per turn ---
    if battle_ui_state == "start":
        p_spe = you.effStats['Spe']; o_spe = foe.effStats['Spe']
        if p_spe > o_spe:
            turn_order = ("menu", "AI turn")
        elif p_spe < o_spe:
            turn_order = ("AI turn", "menu")
        else:
            turn_order = random.choice((("menu","AI turn"), ("AI turn","menu")))
        turn_phase = 0
        battle_ui_state = turn_order[turn_phase]
        _pause("between_turns")
        return

    # --- player main menu (buttons) ---
    if battle_ui_state == "menu":
        GL.BG = GL.BattleSurfaces[1]
        choice = wait_for_battle_choice(screen, GL.BG, mainUI)
        if choice is None:
            return
        if choice == 1:
            battle_ui_state = "fight"
        elif choice == 2:
            battle_ui_state = "party"
        elif choice == 3:
            battle_ui_state = "bag"
        elif choice == 4:
            # wild battles allow fleeing
            end_battle("escape", mainUI)
            GL.last_wild_at = pygame.time.get_ticks()
        return

    # --- party switch (consumes your phase) ---
    if battle_ui_state == "party":
        GL.BG = GL.BattleSurfaces[2]
        _ensure_party_widgets(mainUI)  # build once
        idx = wait_for_party_pick(screen, GL.BG, mainUI)
        if idx is None: return
        if idx == 'cancel':
            battle_ui_state = "menu"; return
        if isinstance(idx, int):
            mainUI.user.swap_pokemon(idx, interactive=False)
            mainUI.clearSelectPkMn()
            mainUI.rebuild_move_widgets()
            GL.BG = GL.BattleSurfaces[1]
            mainUI.sync_from_models()
            _pause("after_switch")
            _next_phase()
        return

    # --- bag (balls/potions/revives) ---
    if battle_ui_state == "bag":
        GL.BG = GL.BattleSurfaces[3]
        item = wait_for_item_pick(screen, GL.BG, mainUI)
        if item is None: return
        if item == 'cancel':
            battle_ui_state = "menu"; return

        if isinstance(item, pkmnItems.Items):
            if item.itemType == 'pokeball':
                if mainUI.user.catchPkMn(foe, item):
                    end_battle("capture", mainUI)
                    GL.last_wild_at = pygame.time.get_ticks()
                else:
                    _pause("after_hit")
                    _next_phase()
                return

            elif item.itemType == 'potion':
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                target_idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if target_idx is None: return
                if target_idx != 'cancel':
                    pokemon.Trainer.healPkMn(mainUI.user, item, target_idx)
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    _next_phase()
                else:
                    battle_ui_state = "menu"
                return

            elif item.itemType == 'revive':
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                target_idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if target_idx is None: return
                if target_idx == 'cancel':
                    battle_ui_state = 'menu'
                elif isinstance(target_idx, int):
                    pokemon.Trainer.revivePkMn(mainUI.user, item, target_idx)
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    _next_phase()
                return

    # --- fight (player) ---
    if battle_ui_state == "fight":
        GL.BG = GL.BattleSurfaces[4]
        idx = wait_for_move_pick(screen, GL.BG, mainUI)

        you = mainUI.user.party[0]; foe = mainUI.opponent

        if you.tick_status_start_of_turn():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return
        if you.check_paralysis():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return

        if idx is None: return
        if idx == 'cancel':
            battle_ui_state = "menu"; return

        if isinstance(idx, int):
            dmg = pokemon.finalDamage(you, foe, you.moves[idx])
            foe.stats["HP"] -= dmg
            mainUI.sync_from_models()

            if foe.stats["HP"] <= 0:
                foe.stats["HP"] = 0
                _pause("after_ko")
                end_battle("win", mainUI)
                GL.last_wild_at = pygame.time.get_ticks()
                return

            _pause("after_hit")
            _next_phase()
            return

    # --- AI turn (wild) ---
    if battle_ui_state == "AI turn":
        GL.BG = GL.BattleSurfaces[1]
        render_battle_frame(screen, GL.BG, mainUI, pygame.event.get())

        you = mainUI.user.party[0]; foe = mainUI.opponent

        if foe.tick_status_start_of_turn():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return
        if foe.check_paralysis():
            mainUI.sync_from_models()
            _pause("after_hit"); _next_phase(); return

        mv = random.randrange(len(foe.moves))
        dmg = pokemon.finalDamage(foe, you, foe.moves[mv])
        you.stats["HP"] -= dmg
        mainUI.sync_from_models()

        if you.stats["HP"] <= 0:
            you.stats["HP"] = 0
            _pause("after_ko")
            if pokemon.did_party_die(mainUI.user):
                end_battle("loss", mainUI)
                GL.last_wild_at = pygame.time.get_ticks()
                return
            else:
                GL.BG = GL.BattleSurfaces[2]
                _ensure_party_widgets(mainUI)
                idx = wait_for_party_pick(screen, GL.BG, mainUI)
                if isinstance(idx, int):
                    mainUI.user.swap_pokemon(idx, interactive=False)
                    mainUI.rebuild_party_widgets(); mainUI.rebuild_move_widgets()
                    mainUI.clearSelectPkMn()
                    GL.BG = GL.BattleSurfaces[1]
                    mainUI.sync_from_models()
                    _pause("after_switch")
                    battle_ui_state = "start"   # end turn after KO & switch
                    return
                return  # still choosing

        foe.tick_status_end_of_turn(); you.tick_status_end_of_turn()
        mainUI.sync_from_models()
        _pause("after_hit")
        _next_phase()
        return


if __name__ == "__main__":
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
        pair = GL.interactedWithNPC(now, GL.Entities)
        if pair is not None:
            a, b = pair

        if isinstance(colCheck, pokemon.Pokemon):
            GL.gameState = "wild"
            mainUI.bind_trainers(bnk.player, colCheck)
            for PkMn in mainUI.user.party:
                recompute_stats(PkMn)
                PkMn.apply_nature()
            if isinstance(b, pokemon.Pokemon):
                b.apply_nature()
                recompute_stats(b)

        if GL.gameState == "overworld" and isinstance(b, GL.TrainerNPC) and not battle_active:
            screenLogic(mainUI)
        # pass what it needs

        # 3) DRAW
        if GL.gameState == "overworld":
            runWorld()
        elif GL.gameState == "battle":
            trainerBattleSequence()
        elif GL.gameState == "wild":
            wildPkMnBattleSequence()


    pygame.quit()
