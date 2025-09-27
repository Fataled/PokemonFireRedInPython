import random
import pygame
from dataclasses import dataclass
from app.ui.widgets import Label
from app.game.pokemon import Trainer
from ..config import PACE, now_ms
from ..ui.battle_views import (
    render_battle_frame, render_move_frame, render_item_frames
)

@dataclass
class BattleScene:
    gs: any
    on_end = None

    def __post_init__(self):
        GL = self.gs.GL
        TRAINERS = self.gs.TRAINERS
        # Red back image setup (safe helper if available)
        try:
            from app.spriteRelated.TrainerImgs import TRAINER_BACK_IDX
            self.RED_IMG = TRAINERS.back(TRAINER_BACK_IDX["red"], scale_to=(160,160))
        except Exception:
            # fallback index 0
            self.RED_IMG = TRAINERS.back(0, scale_to=(160,160))

    # ---- small helpers ----
    def _pause(self, key_or_ms):
        self.gs.next_ready_time = now_ms() + (PACE[key_or_ms] if isinstance(key_or_ms, str) else int(key_or_ms))

    def _next_phase(self):
        self.gs.turn_phase += 1
        if self.gs.turn_phase < 2:
            self.gs.battle_ui_state = self.gs.turn_order[self.gs.turn_phase]
        else:
            self.gs.battle_ui_state = "start"
            self.gs.turn += 1

    def _ensure_party_widgets(self):
        ui = self.gs.mainUI
        if not getattr(ui, "_selectPkMnWidgets", None) or ui.selectPkMnLen() != ui.user.partySize():
            ui.rebuild_party_widgets()

    # ---- transitions / setup ----
    def begin_trainer_battle(self):
        gs = self.gs; GL = gs.GL
        ui = gs.mainUI
        GL.player.disable()

        if ui.user.did_party_die():
            return

        GL.transition_iris_close(gs.screen, duration_ms=500, center=(gs.screen.get_width()//2, gs.screen.get_height()//2))
        gs.a.disable()
        GL.gameState = "battle"; GL.useCamera = False

        for m in ui.user.party:
            self.gs.pokemon.recompute_stats(m); m.apply_nature()
        for m in ui.opponent.party:
            self.gs.pokemon.recompute_stats(m); m.apply_nature()
        # at start of a battle (after apply_nature()):
        for m in ui.user.party:
            self.gs.pokemon.recompute_stats(m)
            m.apply_nature()
            m.recompute_effective_stats()
        for m in ui.opponent.party:
            self.gs.pokemon.recompute_stats(m)
            m.apply_nature()
            m.recompute_effective_stats()

        # intro slide of Red
        GL.BG = GL.BATTLE_SURFACES[0]

        HOLD_TIME, SLIDE_TIME = 300, 600
        TOTAL = HOLD_TIME + SLIDE_TIME

        start_pos   = pygame.Vector2(20, 130)
        off_x       = -self.RED_IMG.get_width() - 10
        end_pos     = pygame.Vector2(off_x, start_pos.y)

        def ease_out_cubic(u: float) -> float:
            u = max(0.0, min(1.0, u))
            return 1.0 - (1.0 - u) ** 3

        t0 = pygame.time.get_ticks()
        while True:
            t = pygame.time.get_ticks() - t0
            if t >= TOTAL: break
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); raise SystemExit
            gs.screen.blit(GL.BG, (0,0))
            gs.mainUI.drawIntro(gs.screen)
            opp_img = gs.b.battleImg if hasattr(gs.b, 'battleImg') else getattr(gs.b, 'frontImg', None)
            if opp_img: gs.screen.blit(opp_img, (210, 0))
            pos = start_pos if t < HOLD_TIME else start_pos.lerp(end_pos, ease_out_cubic((t-HOLD_TIME)/SLIDE_TIME))
            gs.screen.blit(self.RED_IMG, pos)
            gs.screen.blit(gs.assets["pokeballbar"], (190, 220))
            gs.screen.blit(gs.assets["pokeballbarE"], (0, 50))
            for i in range(ui.user.partySize()):
                gs.screen.blit(gs.assets["pokeball"], (230 + i * 20, 220))
            for i in range(ui.opponent.partySize()):
                gs.screen.blit(gs.assets["pokeball"], (155 - i * 20, 50))
            pygame.display.flip()
        GL.BG = GL.BATTLE_SURFACES[1]

    def end_battle(self, outcome: str):
        gs = self.gs; GL = gs.GL
        ui = gs.mainUI
        gs.last_battle_result = outcome
        if callable(self.on_end):
            try:
                self.on_end(outcome)
            except Exception as e:
                print("Battle on_end error:", e)
        if outcome == "win":
            try: ui.opponent.battled = True
            except Exception: pass
        elif outcome == "capture":
            GL.last_wild_at = now_ms()
            print(f"You caught {getattr(ui.opponent, 'name', '??')}")
        elif outcome == "escape":
            GL.last_wild_at = now_ms()
            print("You got away safely.")
        elif outcome == "loss":
            GL.last_battle_at = now_ms()
            print("You blacked out!")

        GL.gameState = "overworld"
        if GL.prevMap is not None:
            GL.BG = GL.prevMap
        GL.useCamera = True
        try:
            gs.a.enable()
        except Exception:
            pass
        gs.b = None
        ui.bind_trainers(gs.bnk.player, gs.b)
        gs.battle_active = False
        gs.battle_ui_state = "start"
        gs.turn = 0


    # ---- waits ----
    def wait_for_battle_choice(self):
        gs = self.gs; GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
            idx = render_battle_frame(gs.screen, GL.BG, gs.mainUI, events, gs.assets, gs.pokemon)
            if idx is not None: return idx

    def wait_for_party_pick(self):
        gs = self.gs; GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
            gs.screen.blit(GL.BG, (0,0))
            gs.mainUI.sync_from_models()
            idx = gs.mainUI.drawPkMnSwap(gs.screen, events)
            pygame.display.flip()
            if idx is not None: return idx

    def wait_for_move_pick(self):
        gs = self.gs; GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
                if e.type == pygame.KEYDOWN and e.key == pygame.K_q:
                    return 'cancel'
            idx = render_move_frame(gs.screen, GL.BG, gs.mainUI, events, gs.assets, gs.pokemon)
            if idx is not None: return idx

    def wait_for_item_pick(self):
        gs = self.gs; GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
            idx = render_item_frames(gs.screen, GL.BG, gs.mainUI, events)
            if idx is not None: return idx

    # ---- main loops ----
    def trainer_battle_tick(self):
        gs = self.gs; GL = gs.GL; ui = gs.mainUI; pokemon = gs.pokemon

        you = ui.user.party[0]
        foe = ui.opponent.party[0]

        for pkmn in ui.user.party:
            pkmn.recompute_effective_stats()
        for pkmn in ui.opponent.party:
            pkmn.recompute_effective_stats()

        if now_ms() < gs.next_ready_time:
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets, pokemon)
            return

        if gs.battle_ui_state == "start":
            p_spe, o_spe = you.effStats['Spe'], foe.effStats['Spe']
            if p_spe > o_spe: gs.turn_order = ("menu","AI turn")
            elif p_spe < o_spe: gs.turn_order = ("AI turn","menu")
            else: gs.turn_order = random.choice((("menu","AI turn"),("AI turn","menu")))
            gs.turn_phase = 0
            gs.battle_ui_state = gs.turn_order[0]
            ui.rebuild_move_widgets()
            self._pause("between_turns")
            return

        if gs.battle_ui_state == "menu":
            GL.BG = GL.BATTLE_SURFACES[1]
            choice = self.wait_for_battle_choice()
            if choice is None: return
            if   choice == 1: gs.battle_ui_state = "fight"
            elif choice == 2: gs.battle_ui_state = "party"
            elif choice == 3: gs.battle_ui_state = "bag"
            elif choice == 4: print("You can't run from a trainer")
            return

        if gs.battle_ui_state == "party":
            GL.BG = GL.BATTLE_SURFACES[2]
            self._ensure_party_widgets()
            idx = self.wait_for_party_pick()
            if idx is None: return
            if idx == 'cancel': gs.battle_ui_state = 'menu'; return
            if isinstance(idx, int):
                ui.user.swap_pokemon(idx, interactive=False)
                # after any swap (both player & AI paths), before resuming:
                ui.user.party[0].recompute_effective_stats()
                ui.opponent.party[0].recompute_effective_stats()
                ui.clearSelectPkMn(); ui.rebuild_move_widgets(); ui.sync_from_models()
                GL.BG = GL.BATTLE_SURFACES[1]
                self._pause("after_switch"); self._next_phase(); return

        if gs.battle_ui_state == "bag":
            GL.BG = GL.BATTLE_SURFACES[3]
            item = self.wait_for_item_pick()
            if item is None: return
            if item == 'cancel': gs.battle_ui_state = 'menu'; return
            if isinstance(item, self.gs.pkmnItems.Items):
                if item.itemType == 'pokeball':
                    print("You can't catch another Trainer's Pokémon.")
                    return
                if item.itemType == 'potion':
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    target = self.wait_for_party_pick()
                    if target is None: return
                    if target != 'cancel':
                        self.gs.pokemon.Trainer.healPkMn(ui.user, item, target)
                        mon = ui.user.party[target]  # or chosen index you just healed/revived
                        mon.recompute_effective_stats()
                        ui.sync_from_models()
                        ui.clearSelectPkMn(); ui.sync_from_models(); GL.BG = GL.BATTLE_SURFACES[1]
                        self._pause("after_switch"); self._next_phase(); return
                    else:
                        gs.battle_ui_state = 'menu'; return
                if item.itemType == 'revive':
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    target = self.wait_for_party_pick()
                    if target is None: return
                    if target == 'cancel': gs.battle_ui_state = 'menu'; return
                    if isinstance(target, int):
                        self.gs.pokemon.Trainer.revivePkMn(ui.user, item, target)
                        mon = ui.user.party[target]  # or chosen index you just healed/revived
                        mon.recompute_effective_stats()
                        ui.sync_from_models()
                        ui.clearSelectPkMn(); ui.sync_from_models(); GL.BG = GL.BATTLE_SURFACES[1]
                        self._pause("after_switch"); self._next_phase(); return

        if gs.battle_ui_state == "fight":
            GL.BG = GL.BATTLE_SURFACES[4]
            you = ui.user.party[0]
            foe = ui.opponent.party[0]
            idx = self.wait_for_move_pick()

            if you.tick_status_start_of_turn():
                ui.sync_from_models(); self._pause("after_hit"); self._next_phase(); return

            if idx is None: return
            if idx == 'cancel': gs.battle_ui_state = 'menu'; return

            if isinstance(idx, int):
                lm = you.moves[idx]  # LearnedMove
                if lm.pp <= 0:
                    # TODO: replace with your UI message system
                    print(f"{you.name} has no PP left for {lm.move.name}!")
                    self._pause("after_hit")
                    return
                dmg = self.gs.pokemon.finalDamage(you, foe, lm)
                foe.stats["HP"] -= dmg
                ui.sync_from_models()
                if foe.stats["HP"] <= 0:
                    foe.stats["HP"] = 0
                    self._pause("after_ko")
                    if not self.gs.pokemon.did_party_die(ui.opponent):
                        ui.opponent.swap_pokemon(interactive=False)
                        # after any swap (both player & AI paths), before resuming:
                        ui.user.party[0].recompute_effective_stats()
                        ui.opponent.party[0].recompute_effective_stats()
                        ui.rebuild_party_widgets(); ui.rebuild_move_widgets(); ui.sync_from_models()
                        self._pause("after_switch")
                        gs.battle_ui_state = 'start'
                    else:
                        self.end_battle("win")
                    return
                self._pause("after_hit"); self._next_phase(); return

        if gs.battle_ui_state == "AI turn":
            GL.BG = GL.BATTLE_SURFACES[1]
            you = ui.user.party[0]
            foe = ui.opponent.party[0]
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets, self.gs.pokemon)


            if foe.tick_status_start_of_turn():
                ui.sync_from_models()
                self._pause("after_hit")
                self._next_phase()
                return

            # AI turn:
            mv = random.randrange(len(foe.moves))
            lm = foe.moves[mv]
            if lm.pp <= 0:
                # pick the next move with PP, or skip
                usable = [i for i, m in enumerate(foe.moves.to_list()) if m.pp > 0]
                if not usable:
                    # Optional: Struggle hook goes here
                    self._pause("after_hit")
                    self._next_phase()
                    return
                mv = random.choice(usable)
                lm = foe.moves[mv]
            dmg = self.gs.pokemon.finalDamage(foe, you, lm)
            you.stats["HP"] -= dmg
            ui.sync_from_models()

            if you.stats["HP"] <= 0:
                you.stats["HP"] = 0
                self._pause("after_ko")
                if self.gs.pokemon.did_party_die(ui.user):
                    self.end_battle("loss"); return
                else:
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    idx = self.wait_for_party_pick()
                    if isinstance(idx, int):
                        ui.user.swap_pokemon(idx, interactive=False)
                        # after any swap (both player & AI paths), before resuming:
                        ui.user.party[0].recompute_effective_stats()
                        ui.opponent.party[0].recompute_effective_stats()
                        ui.rebuild_party_widgets(); ui.rebuild_move_widgets(); ui.clearSelectPkMn()
                        GL.BG = GL.BATTLE_SURFACES[1]
                        ui.sync_from_models()
                        self._pause("after_switch"); gs.battle_ui_state = 'start'; return
                    return

            foe.tick_status_end_of_turn(); you.tick_status_end_of_turn()
            ui.sync_from_models(); self._pause("after_hit"); self._next_phase(); return

    # ---- wild battle ----
    def wild_battle_tick(self):
        gs = self.gs
        GL = gs.GL
        ui = gs.mainUI
        pokemon = gs.pokemon

        if not hasattr(self, "_wild_foe"):
            self._wild_foe = None

        if self._wild_foe is None:
            self._wild_foe = ui.opponent

        ui.opponent = self._wild_foe

        if now_ms() < gs.next_ready_time:
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets, pokemon)
            return

        you = ui.user.party[0]
        foe = ui.opponent

        if gs.battle_ui_state == 'start':
            p_spe, o_spe = you.effStats['Spe'], foe.effStats['Spe']
            if p_spe > o_spe: gs.turn_order = ("menu","AI turn")
            elif p_spe < o_spe: gs.turn_order = ("AI turn","menu")
            else: gs.turn_order = random.choice((("menu","AI turn"),("AI turn","menu")))
            gs.turn_phase = 0
            gs.battle_ui_state = gs.turn_order[0]
            self._pause("between_turns"); return

        if gs.battle_ui_state == 'menu':
            GL.BG = GL.BATTLE_SURFACES[1]
            choice = self.wait_for_battle_choice()
            if choice is None: return
            if   choice == 1: gs.battle_ui_state = 'fight'
            elif choice == 2: gs.battle_ui_state = 'party'
            elif choice == 3: gs.battle_ui_state = 'bag'
            elif choice == 4:
                self.end_battle('escape'); GL.last_wild_at = pygame.time.get_ticks()
            return

        if gs.battle_ui_state == 'party':
            GL.BG = GL.BATTLE_SURFACES[2]
            self._ensure_party_widgets()
            idx = self.wait_for_party_pick()
            if idx is None: return
            if idx == 'cancel': gs.battle_ui_state = 'menu'; return
            if isinstance(idx, int):
                ui.user.swap_pokemon(idx, interactive=False)
                # after any swap (both player & AI paths), before resuming:
                ui.user.party[0].recompute_effective_stats()
                ui.clearSelectPkMn()
                ui.rebuild_move_widgets()
                ui.sync_from_models()
                GL.BG = GL.BATTLE_SURFACES[1]
                self._pause('after_switch'); self._next_phase(); return

        if gs.battle_ui_state == 'bag':
            GL.BG = GL.BATTLE_SURFACES[3]
            item = self.wait_for_item_pick()
            if item is None: return
            if item == 'cancel': gs.battle_ui_state = 'menu'; return
            if isinstance(item, self.gs.pkmnItems.Items):
                if item.itemType == 'pokeball':
                    if ui.user.catchPkMn(foe, item):
                        self.end_battle('capture'); GL.last_wild_at = pygame.time.get_ticks()
                    else:
                        self._pause('after_hit'); self._next_phase()
                    return
                if item.itemType == 'potion':
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    target = self.wait_for_party_pick()
                    if target is None: return
                    if target != 'cancel':
                        self.gs.pokemon.Trainer.healPkMn(ui.user, item, target)
                        mon = ui.user.party[target]  # or chosen index you just healed/revived
                        mon.recompute_effective_stats()
                        ui.sync_from_models()
                        ui.clearSelectPkMn(); ui.sync_from_models(); GL.BG = GL.BATTLE_SURFACES[1]
                        self._pause('after_switch'); self._next_phase(); return
                    else:
                        gs.battle_ui_state = 'menu'; return
                if item.itemType == 'revive':
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    target = self.wait_for_party_pick()
                    if target is None: return
                    if target == 'cancel': gs.battle_ui_state = 'menu'
                    elif isinstance(target, int):
                        self.gs.pokemon.Trainer.revivePkMn(ui.user, item, target)
                        mon = ui.user.party[target]  # or chosen index you just healed/revived
                        mon.recompute_effective_stats()
                        ui.sync_from_models()
                        ui.clearSelectPkMn(); ui.sync_from_models(); GL.BG = GL.BATTLE_SURFACES[1]
                        self._pause('after_switch'); self._next_phase(); return

        if gs.battle_ui_state == 'fight':
            GL.BG = GL.BATTLE_SURFACES[4]
            you = ui.user.party[0]
            foe = ui.opponent
            idx = self.wait_for_move_pick()



            if you.tick_status_start_of_turn():
                ui.sync_from_models(); self._pause('after_hit'); self._next_phase(); return


            if idx is None: return
            if idx == 'cancel': gs.battle_ui_state = 'menu'; return

            if isinstance(idx, int):
                dmg = self.gs.pokemon.finalDamage(you, foe, you.moves[idx])
                foe.stats['HP'] -= dmg
                ui.sync_from_models()
                if foe.stats['HP'] <= 0:
                    foe.stats['HP'] = 0
                    self._pause('after_ko'); self.end_battle('win')
                    GL.last_wild_at = pygame.time.get_ticks()
                    return
                self._pause('after_hit')
                self._next_phase()
                return

        if gs.battle_ui_state == 'AI turn':
            GL.BG = GL.BATTLE_SURFACES[1]
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets, self.gs.pokemon)

            you = ui.user.party[0]; foe = ui.opponent

            if foe.tick_status_start_of_turn():
                ui.sync_from_models()
                self._pause('after_hit')
                self._next_phase()
                return

            mv = random.randrange(len(foe.moves))
            dmg = self.gs.pokemon.finalDamage(foe, you, foe.moves[mv])
            you.stats['HP'] -= dmg
            ui.sync_from_models()

            if you.stats['HP'] <= 0:
                you.stats['HP'] = 0
                self._pause('after_ko')
                if self.gs.pokemon.did_party_die(ui.user):
                    self.end_battle('loss')
                    GL.last_wild_at = pygame.time.get_ticks()
                    return
                else:
                    GL.BG = GL.BATTLE_SURFACES[2]
                    self._ensure_party_widgets()
                    idx = self.wait_for_party_pick()
                    if isinstance(idx, int):
                        ui.user.swap_pokemon(idx, interactive=False)
                        ui.rebuild_party_widgets(); ui.rebuild_move_widgets(); ui.clearSelectPkMn()
                        GL.BG = GL.BATTLE_SURFACES[1]
                        ui.sync_from_models()
                        self._pause('after_switch')
                        gs.battle_ui_state = 'start'
                        return
                    return

            foe.tick_status_end_of_turn(); you.tick_status_end_of_turn()
            ui.sync_from_models()
            self._pause('after_hit')
            self._next_phase()
            return

# ---------- Intro UI ----------
class IntroUI:
    def __init__(self, opponent_entity):
        """
        opponent_entity: anything that has .trainer with a .name (your NPC, etc.)
        """
        self.b = opponent_entity
        font = "app/data/fonts/PKMN RBYGSC.ttf"
        # multi-line label example
        self.opponentName = Label(f'{self.b.name if Trainer else self.b.name()} wants\nto fight', (20, 310),
                                  size=24, color=(0, 0, 0), font_path=font)

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentName.draw(screen)