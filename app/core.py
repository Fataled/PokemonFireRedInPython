from pathlib import Path

import pygame

from .config import SCREEN_W, SCREEN_H, CAPTION, FPS
from .state import GameState
from .assets import load_all
from .screens.overworld import run_overworld
from .screens.battle import BattleScene

# Imports of your original modules happen here, once
from .engine import world as GL
from .ui import battle_ui
from .game import roster as bnk, pkmnItems, pokemon
from app.spriteRelated.TrainerImgs import get_trainers
from app.tools.cutsceneManager import CutsceneManager
from app.ui.widgets import AnimatedLabel
TRAINERS = get_trainers()
from app.ui.ui_hooks import UIHooks
 # a single active modal at a time


def _dialogue_assets():
    base = Path(__file__).resolve().parent / "data" / "png_Files"
    box = str(base / "DiaglogueBox.png")  # keep as str because your manager takes a path
    font = str(Path(__file__).resolve().parent / "data" / "fonts" / "Pokemon Classic.ttf")
    return box, font

def run():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.DOUBLEBUF)
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()

    gs = GameState(
        screen=screen, clock=clock,
        GL=GL, GUI=battle_ui.BattleUI, pokemon=pokemon, bnk=bnk, pkmnItems=pkmnItems, TRAINERS=TRAINERS
    )
    gs.battle_scene = BattleScene(gs)

    gs.assets = load_all()
    gs.cutscene = None
    gs.flags = {}
    gs.set_flag = lambda k, v=True: gs.flags.__setitem__(k, v)
    gs.get_flag = lambda k, default=None: gs.flags.get(k, default)
    gs.clear_flag = lambda k: gs.flags.pop(k, None)
    # dialogue UI bits we’ll reuse for each cutscene

    dialogue_box_path, dialogue_font_path = _dialogue_assets()
    dialogue_label = AnimatedLabel("", 0, 0, font_path=dialogue_font_path, size=12, color=(0, 0, 0), cps=40)

    # === REQUIRED DEFAULTS so later code doesn't AttributeError ===
    gs.b = None                   # current battle opponent (TrainerNPC or wild Pokemon)
    gs.battle_active = False
    gs.battle_ui_state = "start"
    gs.turn = 0
    gs.turn_phase = 0
    gs.turn_order = ("menu", "AI turn")
    gs.next_ready_time = 0
    GL.init_after_display()
    gs.ui = UIHooks(gs)
    gs.modal_ui = None

    GL.clock = clock  # keep compatibility

    # build persistent UI once
    gs.mainUI = battle_ui.BattleUI()
    gs.mainUI.bind_trainers(bnk.player, None)

    battle_scene = BattleScene(gs)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt_ms = int(dt * 1000)
        now = pygame.time.get_ticks()

        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                running = False
                continue

            if gs.modal_ui:  # modal gets first dibs
                gs.modal_ui.handle_event(e)
                continue

            if gs.cutscene and not gs.cutscene.is_finished():
                gs.cutscene.handle_input(e, now)
            else:
                if e.type == pygame.KEYDOWN:
                    GL.player.on_keydown(e.key)

        keys = pygame.key.get_pressed()

        # update all entities on current map
        for ent in [GL.player] + [e for e in GL.Entities if (e is not GL.player) and getattr(e, 'mapID', None) == GL.currMap]:
            ent.update(keys, dt, now)

        # interaction checks
        colCheck = GL.check_what_your_interacting(GL.player.rect, now)
        pair = GL.interactedWithNPC(now, GL.Entities)
        if pair is not None and gs.cutscene is None:
            gs.a, gs.b = pair
        elif pair is None and gs.cutscene is None:
            # only clear when not in a cutscene
            gs.b = None

        # wild encounter binding
        if isinstance(colCheck, pokemon.Pokemon):
            GL.gameState = "wild"
            gs.mainUI.bind_trainers(bnk.player, colCheck)
            for m in gs.mainUI.user.party:
                pokemon.recompute_stats(m); m.apply_nature()
            colCheck.apply_nature(); pokemon.recompute_stats(colCheck)

        # trainer battle start
        if GL.gameState == "overworld" and isinstance(gs.b, GL.TrainerNPC) and not gs.battle_active:
            gs.battle_active = True
            if gs.b.trainer.battled:
                print("you already beat me")
                gs.b = None
                gs.mainUI.bind_trainers(bnk.player, gs.b)
            else:
                gs.mainUI.bind_trainers(bnk.player, gs.b.trainer)
                gs.b = gs.b.trainer
                battle_scene.begin_trainer_battle()

        # non-trainer NPC (placeholder)
        if (
                GL.gameState == "overworld"
                and isinstance(gs.b, GL.NonTrainerNPC)
                and not getattr(gs.b, "spoken", False)
                and gs.cutscene is None  # <-- don't recreate every frame
        ):
            gs.cutscene = CutsceneManager.make(
                gs,
                dialogue_box_path,
                dialogue_label,
                gs.a,
                script = gs.b.script,
                min_wait_ms=400
            )
            gs.cutscene.gs = gs
            gs.cutscene.start(now)

        if gs.modal_ui:
            gs.modal_ui.update(dt_ms)

        # draw / tick by state
        if GL.gameState == "overworld":
            run_overworld(gs)  # draws world, no flip
        elif GL.gameState == "battle":
            gs.battle_scene.trainer_battle_tick()  # ensure this doesn't flip
        elif GL.gameState == "wild":
            gs.battle_scene.wild_battle_tick()  # ensure this doesn't flip

        # draw cutscene ON TOP (no extra flip here)
        if gs.cutscene and not gs.cutscene.is_finished():
            gs.cutscene.update_and_draw(gs.screen, now, dt_ms)
        else:
            if gs.cutscene and gs.cutscene.is_finished():
                gs.cutscene = None
                if isinstance(gs.b, GL.NonTrainerNPC):
                    gs.b.spoken = True
                    gs.b = None

        # draw modal LAST so it's on top of everything
        if gs.modal_ui:
            gs.modal_ui.draw(gs.screen)

        # exactly ONE flip per frame
        pygame.display.flip()
