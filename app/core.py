import pygame

from .config import SCREEN_W, SCREEN_H, CAPTION, FPS
from .state import GameState
from .assets import load_all, get_asset
from .screens.overworld import run_overworld
from .screens.battle import BattleScene

# Imports of your original modules happen here, once
from .engine import world as GL
import gameGUI as GUI
from .game import roster as bnk, pkmnItems, pokemon
from app.spriteRelated.TrainerImgs import get_trainers, TRAINER_FRONT_IDX, TRAINER_BACK_IDX
TRAINERS = get_trainers()


def run():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()

    gs = GameState(
        screen=screen, clock=clock,
        GL=GL, GUI=GUI, pokemon=pokemon, bnk=bnk, pkmnItems=pkmnItems, TRAINERS=TRAINERS
    )

    gs.assets = load_all()

    # === REQUIRED DEFAULTS so later code doesn't AttributeError ===
    gs.b = None                   # current battle opponent (TrainerNPC or wild Pokemon)
    gs.battle_active = False
    gs.battle_ui_state = "start"
    gs.turn = 0
    gs.turn_phase = 0
    gs.turn_order = ("menu", "AI turn")
    gs.next_ready_time = 0
    GL.init_after_display()

    GL.clock = clock  # keep compatibility

    # build persistent UI once
    gs.mainUI = GUI.BattleUI()
    gs.mainUI.bind_trainers(bnk.player, None)

    battle_scene = BattleScene(gs)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        now = pygame.time.get_ticks()

        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                GL.player.on_keydown(e.key)

        keys = pygame.key.get_pressed()

        # update all entities on current map
        for ent in [GL.player] + [e for e in GL.Entities if (e is not GL.player) and getattr(e, 'mapID', None) == GL.currMap]:
            ent.update(keys, dt, now)

        # interaction checks
        colCheck = GL.check_what_your_interacting(GL.player.rect, now)
        pair = GL.interactedWithNPC(now, GL.Entities)
        if pair is not None:
            gs.a, gs.b = pair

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
        if GL.gameState == "overworld" and isinstance(gs.b, GL.NonTrainerNPC) and not gs.b.spoken:
            pass

        # draw / tick by state
        if GL.gameState == "overworld":
            run_overworld(gs)
        elif GL.gameState == "battle":
            battle_scene.trainer_battle_tick()
        elif GL.gameState == "wild":
            battle_scene.wild_battle_tick()

    pygame.quit()