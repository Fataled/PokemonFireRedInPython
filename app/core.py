from pathlib import Path

import pygame

from app.spriteRelated.TrainerImgs import get_trainers
from app.tools.cutscene_actions import CutsceneTextUI
from app.tools.dialogueChoser import try_talk
from app.ui.ui_hooks import UIHooks
from app.ui.widgets import AnimatedLabel
from .assets import load_all
from .audio.audioHandler import AudioHandler
from .config import SCREEN_W, SCREEN_H, CAPTION, FPS
from .engine import saveFile
from .engine import world as GL
from .engine.world import Player, NurseJoy
from .game import roster as bnk, pkmnItems, pokemon
from .game.pkmnItems import ITEMS_BY_NAME
from .game.pokeDex import POKEDEX
from .game.pokemonMoves import MOVES
from .screens.battle import BattleScene
from .screens.overworld import run_overworld
from .state import GameState
from .tools.characterCreator import ALL_CHARACTERS
from .ui import battle_ui

# a single active modal at a time
TRAINERS = get_trainers()

def _dialogue_assets():
    base = Path("data/png_Files")
    box = str(base / "sprites/DiaglogueBox.png")  # keep as str because your manager takes a path
    font = str(Path("data/fonts/Pokemon Classic.ttf"))
    return box, font

savePath = Path("saves/slot1.json")


def run():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.DOUBLEBUF)
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()

    def make_gs():
        return GameState(
            screen=screen, clock=clock,
            GL=GL, GUI=battle_ui.BattleUI, pokemon=pokemon, bnk=bnk,
            pkmnItems=pkmnItems, TRAINERS=TRAINERS, playerFlags=[], audio=AudioHandler(),
        )

    registries = {
        "POKEDEX": POKEDEX,
        "MOVES": MOVES,
        "ITEMS": ITEMS_BY_NAME,
        "PokemonClass": pokemon.Pokemon,
        "TrainerClass": pokemon.Trainer,
        "GameStateFactory": make_gs,
        # use the same key your deserializer expects (you used "afterLoadHook" earlier)
        #"afterLoadHook": lambda gs: GL.on_after_load(),
    }

    gs = None
    if savePath.is_file():
        try:
            gs = saveFile.loadSave(savePath, registries)# <-- capture the return!
            if gs is None:
                raise ValueError("loadSave returned None")
        except Exception as e:
            print("Load failed:", e)

    if gs is None:
        gs = make_gs()

    gs.battle_scene = BattleScene(gs)
    gs.assets = load_all()
    gs.cutscene = None
    gs.flags = {}
    gs.set_flag = lambda k, v=True: gs.flags.__setitem__(k, v)
    gs.get_flag = lambda k, default=None: gs.flags.get(k, default)
    gs.clear_flag = lambda k: gs.flags.pop(k, None)
    # dialogue UI bits we’ll reuse for each cutscene

    dialogue_box_path, dialogue_font_path = _dialogue_assets()

    dialogue_label = AnimatedLabel(
        "", 0, 0, font_path=dialogue_font_path, size=12, color=(0, 0, 0), cps=40
    )

    # ⬇️ Load the actual box image (this was None before)
    dialogue_box = pygame.image.load(dialogue_box_path).convert_alpha()

    # place box at bottom with a small margin
    BOX_MARGIN = 0
    box_x = BOX_MARGIN
    box_y = SCREEN_H - dialogue_box.get_height() - BOX_MARGIN

    # build the cutscene text UI, tell it where to draw the box, and how wide text may be
    gs.csui = CutsceneTextUI(
        label=dialogue_label,
        box_surf=dialogue_box,
        box_pos=(box_x, box_y),
        text_inset=(12, 10),  # padding inside box (x,y)
        wrap_font_path=dialogue_font_path,  # for measuring wrap width
        wrap_font_size=12,
        max_text_width=dialogue_box.get_width() - 24,  # box width minus left/right inset
        enable_wrap=True,  # set False if your label can't render \n
    )

    while False:
        print("Why are you even reading this...")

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

            if gs.modal_ui:
                gs.modal_ui.handle_event(e)
                continue

            if gs.cutscene and not gs.cutscene.is_finished():
                gs.cutscene.handle_event(gs, e)  # <- use handle_event
                continue

            if e.type == pygame.KEYDOWN:
                GL.player.on_keydown(e.key)
                if e.key == pygame.K_z or e.key == pygame.K_RETURN:  # your interact key(s)
                    if (gs.GL.gameState == "overworld"
                            and isinstance(gs.b, GL.NonTrainerNPC)
                            and (gs.cutscene is None or gs.cutscene.is_finished())):
                        try_talk(gs, gs.b)
                if e.key == pygame.K_l:
                    saveFile.saveGame(gs)
                    print("Saved Game")
                if e.key == pygame.K_m:
                    pygame.mixer.music.set_volume(0.01)
                if e.key == pygame.K_ESCAPE and gs.GL.gameState == "overworld":
                    gs.GL.pauseGame(gs)


        keys = pygame.key.get_pressed()

        # update world only if not cutscene-locked
        if not gs.flags.get("cutscene_lock", False):
            for ent in [GL.player] + [e for e in GL.Entities
                                      if (e is not GL.player) and getattr(e, 'mapID', None) == GL.currMap]:
                ent.update(keys, dt, now)

        # interaction resolution (keep as you have)
        colCheck = GL.check_what_your_interacting(GL.player.rect, now)
        pair = GL.interactedWithNPC(now, GL.Entities)
        if pair is not None and gs.cutscene is None:
            gs.a, gs.b = pair
        elif pair is None and gs.cutscene is None:
            gs.b = None

        pair = GL.nearNPC_closest(GL.NPCs)

        # Option A: always clear, then set if found (no stale state, may flicker)
        gs.a = gs.b = None
        if pair:
            a, b = pair
            if b is not None and gs.cutscene is None:
                gs.a, gs.b = a, b

        # tick cutscene
        if gs.cutscene and not gs.cutscene.is_finished():
            done = gs.cutscene.update(gs, dt_ms, now)  # <- use update()
            if done:
                gs.cutscene = None
                # spoken marking should be inside the script tail; fallback safeguard:
                # npc = getattr(done, "origin_npc", None)
                # if npc and isinstance(npc, GL.NonTrainerNPC):
                #     npc.spoken = True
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

        # draw / tick by state (your existing)
        if gs.GL.gameState == "overworld":
            run_overworld(gs)
        elif gs.GL.gameState == "battle":
            gs.battle_scene.trainer_battle_tick()
            gs.GL.track = "Battle"
            gs.audio.playBGMusic(GL.track)
        elif gs.GL.gameState == "wild":
            gs.battle_scene.wild_battle_tick()
            gs.GL.track = "Battle"
            gs.audio.playBGMusic(GL.track)

        # draw cutscene overlay
        if gs.cutscene and not gs.cutscene.is_finished():
            gs.cutscene.draw(gs, gs.screen)  # <- use draw()

        # modal last
        if gs.modal_ui:
            gs.modal_ui.draw(gs.screen)



        pygame.display.flip()

