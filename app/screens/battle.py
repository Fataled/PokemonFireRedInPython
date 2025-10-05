import random
from dataclasses import dataclass
from typing import Any

import pygame

from app.game.pokemon import Trainer, Pokemon
from app.ui.widgets import Label, AnimatedLabel
from ..config import PACE, now_ms
from ..ui import battle_views
from ..ui.battle_views import (
    render_battle_frame, render_move_frame, render_item_frames
)


@dataclass
class BattleScene:
    gs: Any
    on_end = None
    _wild_foe = None

    def __post_init__(self):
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
        if self.gs.turn_phase < len(self.gs.turn_order):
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

    def relayBattleInfo(self, player, foe, ui):
        import pygame
        gs = self.gs
        GL = gs.GL
        screen = gs.screen

        # Background
        GL.BG = GL.BATTLE_SURFACES[0]

        W, H = screen.get_width(), screen.get_height()
        CLOCK = getattr(gs, "clock", None) or pygame.time.Clock()

        # --- Dialogue area geometry ---
        DIALOG_H = 72
        PAD = 10
        dialog_rect = pygame.Rect(8, H - DIALOG_H - 8, W - 16, DIALOG_H)  # bottom box

        # Optional: simple dialogue box style (drawn if you don't have a sprite box)
        def draw_dialog_box(surf: pygame.Surface, rect: pygame.Rect):
            pygame.draw.rect(surf, (235, 235, 235,0), rect, border_radius=6)
            pygame.draw.rect(surf, (30, 30, 30,0), rect, width=2, border_radius=6)

        # --- Label setup (one instance reused) ---
        label = AnimatedLabel(
            "",
            x=dialog_rect.left + PAD,  # will be ignored after set_container()
            y=dialog_rect.top + PAD,
            font_path="data/fonts/PKMN RBYGSC.ttf",
            size=16,
            color=(10, 10, 10),
            cps=40,
            wrap_width=None,  # we’ll set via set_wrap_width below
            line_spacing=2,
        )
        label.set_container(dialog_rect, anchor="topleft")
        label.set_margins(left=PAD, top=PAD, baseline_offset=0)
        label.set_wrap_width(dialog_rect.width - (PAD * 2))

        def blit_sides():
            screen.blit(GL.BG, (0, 0))
            backImg = ui.user.party[0].backImg
            if hasattr(ui.opponent, "party"):
                frontImg = ui.opponent.party[0].frontImg
            else:
                frontImg = ui.opponent.species.frontImg

            screen.blit(backImg, (20, 140))
            screen.blit(frontImg, (W - 190, 0))
            # UI overlays
            battle_views.renderHP(screen, ui, gs.assets)
            ui.drawContinuousStats(screen)


            # Dialogue box last so it’s on top
            draw_dialog_box(screen, dialog_rect)

        def show_line_animated(text: str, min_ms: int = 700):
            """Type out `text`; allow fast-forward with SPACE/ENTER/Z.
            Stays on screen for at least `min_ms`."""
            label.set_text(text or "")
            label.reset_animation(pygame.time.get_ticks())
            t0 = pygame.time.get_ticks()

            while True:
                # --- input / events ---
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        return  # or raise SystemExit
                    if e.type == pygame.KEYDOWN:
                        # Fast-forward if still typing; otherwise proceed if min time has elapsed
                        if e.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z):
                            if not label.done:
                                label.fast_forward()
                            else:
                                if pygame.time.get_ticks() - t0 >= min_ms:
                                    return

                # --- draw frame ---
                blit_sides()

                # Animate + draw label (this both updates and renders)
                now = pygame.time.get_ticks()
                _done = label.animateText(screen, now)

                pygame.display.flip()

                # Auto-advance once finished AND min time elapsed
                if _done and (now - t0) >= min_ms:
                    return

                CLOCK.tick(60)

        # Show the two descriptors sequentially using AnimatedLabel only
        show_line_animated(getattr(gs, "descriptorPlayer", ""), 700)
        show_line_animated(getattr(gs, "descriptorAI", ""), 700)

        # Proceed
        self.endOfTurn(gs, ui, GL, player, foe)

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
            if isinstance(gs.b, Trainer):
                GL.last_battle_at = now_ms()
            else:
                GL.last_wild_at = now_ms()
            try: ui.opponent.battled = True
            except Exception: pass
        elif outcome == "capture":
            GL.last_wild_at = now_ms()
            print(f"You caught {getattr(ui.opponent, 'name', '??')}")
        elif outcome == "escape":
            GL.last_wild_at = now_ms()
            print("You got away safely.")
        elif outcome == "loss":
            if isinstance(gs.b, Trainer):
                GL.last_battle_at = now_ms()
            else:
                GL.last_wild_at = now_ms()
            print("You blacked out!")

        GL.BG = GL.Map_Link[GL.currMap]
        GL.gameState = "overworld"
        GL.useCamera = True
        try:
            gs.a.enable()
        except Exception:
            pass
        gs.b = None
        ui.bind_trainers(gs.bnk.player, gs.b)
        gs.battle_active = False
        gs.battle_ui_state = "start"
        GL.track = GL.currMap
        gs.audio.playBGMusic(GL.track)
        gs.turn = 0


    # ---- waits ----
    def wait_for_battle_choice(self):
        gs = self.gs
        GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
            idx = render_battle_frame(gs.screen, GL.BG, gs.mainUI, events, gs.assets,)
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
            idx = render_move_frame(gs.screen, GL.BG, gs.mainUI, events, gs.assets)
            if idx is not None: return idx

    def wait_for_item_pick(self):
        gs = self.gs; GL = gs.GL
        while True:
            events = pygame.event.get()
            for e in events:
                if e.type == pygame.QUIT: return None
            idx = render_item_frames(gs.screen, GL.BG, gs.mainUI, events)
            if idx is not None: return idx

    #----- States of Battle --------
    def endOfTurn(self, gs, ui, GL, player: Pokemon, foe: Pokemon):
        player.tick_status_end_of_turn()
        foe.tick_status_end_of_turn()
        ui.sync_from_models()
        GL.BG = GL.BATTLE_SURFACES[1]
        gs.playerChosenMove = None
        gs.AIChosenMove = None
        self._pause("after_hit")
        self._next_phase()


    def partySelect(self, GL, ui, gs) :
        GL.BG = GL.BATTLE_SURFACES[2]
        self._ensure_party_widgets()
        idx = self.wait_for_party_pick()
        if idx is None: return
        if idx == 'cancel':
            gs.battle_ui_state = 'menu'
            return
        if isinstance(idx, int):
            ui.user.swap_pokemon(idx, interactive=False)
            # after any swap (both player & AI paths), before resuming:
            ui.user.party[0].recompute_effective_stats()
            if isinstance(ui.opponent, Trainer):
                ui.opponent.party[0].recompute_effective_stats()
            else:
                ui.opponent.recompute_effective_stats()
            ui.clearSelectPkMn()
            ui.rebuild_move_widgets()
            ui.sync_from_models()
            GL.BG = GL.BATTLE_SURFACES[1]
            gs.playerChosenMove = None
            self._pause("after_switch")
            self._next_phase()
            return

    def bagSelect(self, GL, ui, gs) :
        GL.BG = GL.BATTLE_SURFACES[3]
        item = self.wait_for_item_pick()
        if item is None: return
        if item == 'cancel':
            gs.battle_ui_state = 'menu'
            return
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
                    ui.clearSelectPkMn()
                    ui.sync_from_models()
                    GL.BG = GL.BATTLE_SURFACES[1]
                    gs.playerChosenMove = None
                    self._pause("after_switch")
                    self._next_phase()
                    return
                else:
                    gs.battle_ui_state = 'menu'
                    return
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
                    ui.clearSelectPkMn()
                    ui.sync_from_models()
                    GL.BG = GL.BATTLE_SURFACES[1]
                    gs.playerChosenMove = None
                    self._pause("after_switch")
                    self._next_phase()
                    return

    def checkForKO(self, gs, ui):
        if not self.gs.pokemon.did_party_die(ui.opponent):
            ui.opponent.swap_pokemon(interactive=False)
            # after any swap (both player & AI paths), before resuming:
            ui.user.party[0].recompute_effective_stats()
            ui.opponent.party[0].recompute_effective_stats()
            ui.rebuild_party_widgets()
            ui.rebuild_move_widgets()
            ui.sync_from_models()
            self._pause("after_switch")
            gs.battle_ui_state = 'start'
        else:
            self.end_battle("win")
        return

    def dealDmg(self,
                playerMove,  # PokemonMove | LearnedMove | None
                aiMove,  # PokemonMove | LearnedMove
                gs, ui,
                player,  # Pokemon (user)
                AI):  # Pokemon (opponent)

        # --- setup descriptors ---
        gs.descriptorPlayer = ""
        gs.descriptorAI = ""

        # --- normalize moves (ensure 'dud' if None) ---
        if playerMove is None:
            from app.game.pokemonMoves import MOVES
            playerMove = MOVES['dud']

        # --- priorities ---
        def _prio(m):
            # LearnedMove has .move.priority; PokemonMove has .priority
            return getattr(getattr(m, "move", m), "priority", 0)

        p_prio = _prio(playerMove)
        a_prio = _prio(aiMove)

        # --- per-strike helper ---
        def perform_strike(attacker, defender, move, side: str) -> bool:
            """
            Executes a single attack if the attacker can act.
            side: 'user' or 'opponent' (who the attacker belongs to)
            Returns True if the battle ended (win/loss), else False.
            """
            # Status gate: if attacker is blocked this turn, they don't act
            if attacker.tick_status_start_of_turn():
                # Optional: set a small descriptor line for blocking status
                desc = f"{attacker.name} couldn't move!"
                if side == "user":
                    gs.descriptorPlayer = desc
                else:
                    gs.descriptorAI = desc
                return False

            # Compute damage + descriptor
            dmg, desc = self.gs.pokemon.finalDamage(attacker, defender, move)

            # Write descriptor to the correct slot
            if side == "user":
                gs.descriptorPlayer = desc
            else:
                gs.descriptorAI = desc

            # Apply damage
            defender.stats['HP'] = max(0, defender.stats['HP'] - int(dmg))

            # If defender fainted, either swap or end battle
            if defender.stats['HP'] <= 0:
                if side == "user":  # user attacked -> opponent might faint
                    if self.gs.pokemon.did_party_die(ui.opponent):
                        self.end_battle("win")
                        return True
                    else:
                        ui.opponent.swap_pokemon(interactive=False)
                else:  # opponent attacked -> user might faint
                    if self.gs.pokemon.did_party_die(ui.user):
                        self.end_battle("loss")
                        return True
                    else:
                        ui.user.swap_pokemon(interactive=False)

            return False  # battle continues

        # --- build turn order ---
        if p_prio > a_prio:
            turn_order = [("user", player, AI, playerMove),
                          ("opponent", AI, player, aiMove)]
        elif p_prio < a_prio:
            turn_order = [("opponent", AI, player, aiMove),
                          ("user", player, AI, playerMove)]
        else:
            # speed tie: follow previously computed gs.turn_order
            # expected values: ("menu","AI turn") or ("AI turn","menu")
            first = gs.turn_order[0] if hasattr(gs, "turn_order") and gs.turn_order else "menu"
            if first == "menu":
                turn_order = [("user", player, AI, playerMove),
                              ("opponent", AI, player, aiMove)]
            else:
                turn_order = [("opponent", AI, player, aiMove),
                              ("user", player, AI, playerMove)]

        # --- execute turns in order; stop if battle ends after first strike ---
        for side, atk, dfn, mv in turn_order:
            ended = perform_strike(atk, dfn, mv, side)
            if ended:
                return  # ✅ no _next_phase() here
        self._next_phase()

        # --- advance to next phase if both acted and battle continues ---

    def dealDmg_wild(self,
                     playerMove,  # PokemonMove | LearnedMove | None
                     aiMove,  # PokemonMove | LearnedMove
                     gs, ui,
                     player,  # Pokemon (user)
                     foe):  # Pokemon (wild)

        # reset descriptors each exchange
        gs.descriptorPlayer = ""
        gs.descriptorAI = ""

        # --- ensure playerMove exists (fallback to 'dud') ---
        if playerMove is None:
            import app.game.pokemonMoves as pm
            playerMove = pm.MOVES['dud']  # PokemonMove

        # --- priority helper (handles LearnedMove vs PokemonMove) ---
        def _prio(m):
            return getattr(getattr(m, "move", m), "priority", 0)

        p_prio = _prio(playerMove)
        a_prio = _prio(aiMove)

        # --- per-strike helper (no opponent party; faint -> win) ---
        def perform_strike(attacker, defender, move, is_user: bool) -> bool:
            # status gate for attacker
            if attacker.tick_status_start_of_turn():
                desc = f"{attacker.name} couldn't move!"
                if is_user:
                    gs.descriptorPlayer = desc
                else:
                    gs.descriptorAI = desc
                return False

            dmg, desc = self.gs.pokemon.finalDamage(attacker, defender, move)
            if is_user:
                gs.descriptorPlayer = desc
            else:
                gs.descriptorAI = desc

            defender.stats['HP'] = max(0, defender.stats['HP'] - int(dmg))

            if defender.stats['HP'] <= 0:
                if is_user:
                    # user hit the wild mon -> battle ends with a win
                    self.end_battle("win")
                    return True
                else:
                    # wild mon KO’d the user’s active mon
                    if self.gs.pokemon.did_party_die(ui.user):
                        self.end_battle("loss")
                        return True
                    else:
                        ui.user.swap_pokemon(interactive=False)
            return False

        # --- decide order (priority; tie uses gs.turn_order[0]) ---
        if p_prio > a_prio:
            order = [(True, player, foe, playerMove),
                     (False, foe, player, aiMove)]
        elif p_prio < a_prio:
            order = [(False, foe, player, aiMove),
                     (True, player, foe, playerMove)]
        else:
            first = gs.turn_order[0] if getattr(gs, "turn_order", None) else "menu"
            order = ([(True, player, foe, playerMove),
                      (False, foe, player, aiMove)]
                     if first == "menu" else
                     [(False, foe, player, aiMove),
                      (True, player, foe, playerMove)])

        # --- execute; stop early if battle ended ---
        for is_user, atk, dfn, mv in order:
            if perform_strike(atk, dfn, mv, is_user):
                return
        self._next_phase()

    # ---- main loops ----
    def trainer_battle_tick(self):
        gs = self.gs
        GL = gs.GL
        ui = gs.mainUI

        you = ui.user.party[0]
        foe = ui.opponent.party[0]

        you.recompute_effective_stats()
        foe.recompute_effective_stats()

        if now_ms() < gs.next_ready_time:
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets,)
            return

        if gs.battle_ui_state == "start":
            p_spe, o_spe = you.effStats['Spe'], foe.effStats['Spe']
            if p_spe > o_spe:
                gs.turn_order = ("menu","AI turn")
                gs.turn_order += ("duel","display")
            elif p_spe < o_spe:
                gs.turn_order = ("AI turn","menu")
                gs.turn_order += ("duel","display")
            else:
                gs.turn_order = (random.choice((("menu","AI turn"),("AI turn","menu"))))
                gs.turn_order += ("duel","display")
            gs.turn_phase = 0
            gs.battle_ui_state = gs.turn_order[0]
            ui.rebuild_move_widgets()
            self._pause("between_turns")
            return

        if gs.battle_ui_state == "menu":
            GL.BG = GL.BATTLE_SURFACES[1]
            choice = self.wait_for_battle_choice()
            if choice is None: return
            if   choice == 1:
                gs.battle_ui_state = "fight"
            elif choice == 2:
                gs.battle_ui_state = "party"
                self.partySelect(GL, ui, gs)
            elif choice == 3:
                gs.battle_ui_state = "bag"
                self.bagSelect(GL, ui, gs)
            elif choice == 4: print("You can't run from a trainer")
            return

        if gs.battle_ui_state == "fight":
            if you.tick_status_start_of_turn():
                ui.sync_from_models()
                self._pause("after_switch")
                self._next_phase()
                return
            GL.BG = GL.BATTLE_SURFACES[4]
            you = ui.user.party[0]
            idx = self.wait_for_move_pick()

            if idx is None:
                return
            if idx == 'cancel':
                gs.battle_ui_state = 'menu'
                return

            if isinstance(idx, int):
                lm = you.moves[idx]  # LearnedMove
                if lm.pp <= 0:
                    # TODO: replace with your UI message system
                    print(f"{you.name} has no PP left for {lm.move.name}!")
                    self._pause("after_hit")
                    return
                else:
                    gs.playerChosenMove = lm
                gs.playerChosenMove = lm

            self._next_phase()
            return

        if gs.battle_ui_state == "AI turn":
            GL.BG = GL.BATTLE_SURFACES[1]
            foe = ui.opponent.party[0]
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets,)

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
            gs.AIChosenMove = lm
            self._next_phase()
            return

        if gs.battle_ui_state == "duel":
            self.dealDmg(gs.playerChosenMove, gs.AIChosenMove, gs, ui,you, foe)
            return

        if gs.battle_ui_state == "display":
            self.relayBattleInfo(you, foe, ui)
            return

        return

    # ---- wild battle ----
    def wild_battle_tick(self):
        gs = self.gs
        GL = gs.GL
        ui = gs.mainUI

        if not hasattr(self, "_wild_foe"):
            self._wild_foe = None
        if self._wild_foe is None:
            self._wild_foe = ui.opponent  # the single wild Pokemon
        ui.opponent = self._wild_foe

        if now_ms() < gs.next_ready_time:
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets)
            return

        you = ui.user.party[0]
        foe = ui.opponent  # single Pokemon, not a trainer

        # keep stats fresh
        you.recompute_effective_stats()
        foe.recompute_effective_stats()

        if gs.battle_ui_state == 'start':
            p_spe = you.effStats['Spe']
            o_spe = foe.effStats['Spe']
            if p_spe > o_spe:
                gs.turn_order = ("menu", "AI turn")
            elif p_spe < o_spe:
                gs.turn_order = ("AI turn", "menu")
            else:
                gs.turn_order = random.choice((("menu", "AI turn"), ("AI turn", "menu")))
            gs.turn_order += ("duel", "display")  # <-- add display phase for message showcase
            gs.turn_phase = 0
            gs.battle_ui_state = gs.turn_order[0]
            ui.rebuild_move_widgets()
            self._pause("between_turns")
            return

        if gs.battle_ui_state == 'menu':
            GL.BG = GL.BATTLE_SURFACES[1]
            choice = self.wait_for_battle_choice()
            if choice is None:
                return
            if choice == 1:
                gs.battle_ui_state = 'fight'
            elif choice == 2:
                gs.battle_ui_state = 'party'
                self.partySelect(GL, ui, gs)
            elif choice == 3:
                gs.battle_ui_state = 'bag'
                self.bagSelect(GL, ui, gs)
            elif choice == 4:
                self.end_battle('escape')
                GL.last_wild_at = pygame.time.get_ticks()
            return

        if gs.battle_ui_state == "fight":
            if you.tick_status_start_of_turn():
                ui.sync_from_models()
                self._pause("after_switch")
                self._next_phase()
                return
            GL.BG = GL.BATTLE_SURFACES[4]
            you = ui.user.party[0]
            idx = self.wait_for_move_pick()
            if idx is None:
                return
            if idx == 'cancel':
                gs.battle_ui_state = 'menu'
                return
            if isinstance(idx, int):
                lm = you.moves[idx]  # LearnedMove
                if lm.pp <= 0:
                    print(f"{you.name} has no PP left for {lm.move.name}!")
                    self._pause("after_hit")
                    return
                gs.playerChosenMove = lm
            self._next_phase()
            return

        if gs.battle_ui_state == 'AI turn':
            GL.BG = GL.BATTLE_SURFACES[1]
            render_battle_frame(gs.screen, GL.BG, ui, pygame.event.get(), gs.assets)

            foe = ui.opponent
            if foe.tick_status_start_of_turn():
                ui.sync_from_models()
                self._pause("after_hit")
                self._next_phase()
                return

            # pick a usable move
            mv = random.randrange(len(foe.moves))
            lm = foe.moves[mv]
            if lm.pp <= 0:
                usable = [i for i, m in enumerate(foe.moves.to_list()) if m.pp > 0]
                if not usable:
                    # (Optional) Struggle hook here
                    self._pause("after_hit")
                    self._next_phase()
                    return
                mv = random.choice(usable)
                lm = foe.moves[mv]
            gs.AIChosenMove = lm
            self._next_phase()
            return

        if gs.battle_ui_state == "duel":
            # use the wild-specific damage resolver (sets descriptors too)
            self.dealDmg_wild(gs.playerChosenMove, gs.AIChosenMove, gs, ui, you, foe)
            return

        if gs.battle_ui_state == "display":
            # showcase messages (uses AnimatedLabel/UI flow you added)
            self.relayBattleInfo(you, foe, ui)
            return


# ---------- Intro UI ----------
class IntroUI:
    def __init__(self, opponent_entity):
        """
        opponent_entity: anything that has .trainer with a .name (your NPC, etc.)
        """
        self.b = opponent_entity
        font = "data/fonts/PKMN RBYGSC.ttf"
        # multi-line label example
        self.opponentName = Label(f'{self.b.name if Trainer else self.b.name()} wants\nto fight', (20, 310),
                                  size=24, color=(0, 0, 0), font_path=font)

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentName.draw(screen)

