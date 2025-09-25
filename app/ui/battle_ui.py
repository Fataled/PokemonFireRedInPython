from __future__ import annotations

import pygame
from typing import List, Optional, Tuple, Callable

# External game modules expected by existing codebase
import gameGUI as GUI  # expects GUI.Button, GUI.Label/AnimatedLabel (optional)
from pokemon import Pokemon, Trainer  # type: ignore

# ——————————————————————————————————————————————————————————
# BattleUI (continuation)
# Notes
# - This file finishes the BattleUI class you started.
# - It focuses on: drawing panels, HP bars, party grid (2x2), move grid (2x2) showing TYPE ONLY,
#   event handling for menu -> move -> (optional) target selection, and swapping to party.
# - Hook points are provided for the outer battle loop (e.g., trainerBattle.startBattle()).
# - Keep surfaces small & fast; no blocking loops inside draw().
# - Feel free to rename or wire these callbacks to your existing systems.
# ——————————————————————————————————————————————————————————


def draw_hp_bar(surf: pygame.Surface, rect: pygame.Rect, cur: int, maxv: int) -> None:
    cur = max(0, min(cur, maxv))
    # border
    pygame.draw.rect(surf, (0, 0, 0), rect, 1)
    # fill
    if maxv <= 0:
        frac = 0.0
    else:
        frac = cur / maxv
    inner = rect.inflate(-2, -2)
    fill_w = int(inner.w * frac)
    # color by health fraction
    if frac > 0.5:
        color = (0, 200, 0)
    elif frac > 0.2:
        color = (240, 200, 0)
    else:
        color = (220, 40, 40)
    if fill_w > 0:
        pygame.draw.rect(surf, color, (inner.x, inner.y, fill_w, inner.h))


class BattleUI:
    """
    A lightweight, stateful UI for turn-based battles. You can:
      - Show player/opponent panels
      - Show 2x2 command menu (Fight/Bag/Pokémon/Run)
      - Show a 2x2 grid of moves (TYPE only, per your request)
      - Show a 2x2 grid of party slots (1 2 / 3 4)
    Events are handled via handle_event(); draw() paints current state.
    """

    MENU_ITEMS = ("Fight", "Bag", "Pokémon", "Run")

    def __init__(self, user: Trainer, opponent: Trainer):
        self.user: Trainer = user
        self.opponent: Trainer = opponent

        # Rendering state
        self.state: str = "menu"  # menu | moves | party | bag | run_confirm | locked
        self.message: Optional[str] = None

        # Widgets
        self._menu_buttons: List[GUI.Button] = []
        self._move_buttons: List[GUI.Button] = []
        self._party_buttons: List[GUI.Button] = []

        # Selections (consumed by outer battle loop)
        self.pending_action: Optional[Tuple[str, int]] = None  # ("move", idx) or ("party", idx) or ("run", 0)

        # Layout cache
        self._screen_size = (400, 400)  # update if your game uses different
        self._rebuild_menu_widgets()
        self._rebuild_move_widgets()
        self._rebuild_party_widgets()

    # ——— Public API ———
    def set_message(self, text: Optional[str]) -> None:
        self.message = text

    def lock(self) -> None:
        """Prevent inputs (e.g., while animating)."""
        self.state = "locked"

    def unlock_to_menu(self) -> None:
        if self.message:
            self.message = None
        self.state = "menu"

    def unlock_to_moves(self) -> None:
        self.state = "moves"

    def draw(self, screen: pygame.Surface) -> None:
        W, H = screen.get_size()
        self._screen_size = (W, H)

        screen.fill((240, 240, 240))
        self._draw_sides(screen)
        self._draw_bottom_panel(screen)

        if self.state == "menu":
            for b in self._menu_buttons:
                b.draw(screen)
        elif self.state == "moves":
            self._rebuild_move_widgets()  # in case moves changed
            for b in self._move_buttons:
                b.draw(screen)
        elif self.state == "party":
            self._rebuild_party_widgets()  # in case party changed
            for b in self._party_buttons:
                b.draw(screen)
        elif self.state == "run_confirm":
            # Very simple confirm text; wire into your own confirm UI if desired.
            self._draw_center_text(screen, "Attempt to run? Press Enter to confirm, Esc to cancel.")
        # locked: nothing extra (bottom panel still visible)

        if self.message:
            self._draw_message_box(screen, self.message)

    def handle_event(self, ev: pygame.event.Event) -> None:
        if self.state == "locked":
            return

        if self.state == "menu":
            for b in self._menu_buttons:
                b.handle_event(ev)
        elif self.state == "moves":
            for b in self._move_buttons:
                b.handle_event(ev)
        elif self.state == "party":
            for b in self._party_buttons:
                b.handle_event(ev)
        elif self.state == "run_confirm":
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_RETURN:
                    self.pending_action = ("run", 0)
                    self.state = "locked"
                elif ev.key == pygame.K_ESCAPE:
                    self.state = "menu"

    def consume_action(self) -> Optional[Tuple[str, int]]:
        """Pop and return any player choice made by the UI."""
        act = self.pending_action
        self.pending_action = None
        return act

    # ——— Drawing helpers ———
    def _draw_sides(self, screen: pygame.Surface) -> None:
        W, H = self._screen_size
        # Opponent panel (top-left)
        opp_rect = pygame.Rect(20, 20, W // 2 - 40, 60)
        pygame.draw.rect(screen, (220, 220, 220), opp_rect)
        pygame.draw.rect(screen, (0, 0, 0), opp_rect, 1)
        try:
            foe = self.opponent.party[0]
            self._draw_mon_header(screen, opp_rect, foe, is_player=False)
        except Exception:
            pass

        # Player panel (bottom-right)
        pl_rect = pygame.Rect(W // 2 + 20, H // 2 + 10, W // 2 - 40, 70)
        pygame.draw.rect(screen, (220, 220, 220), pl_rect)
        pygame.draw.rect(screen, (0, 0, 0), pl_rect, 1)
        try:
            me = self.user.party[0]
            self._draw_mon_header(screen, pl_rect, me, is_player=True)
        except Exception:
            pass

    def _draw_mon_header(self, screen: pygame.Surface, rect: pygame.Rect, mon: Pokemon, *, is_player: bool) -> None:
        # Name & LV
        font = pygame.font.SysFont(None, 18)
        name = getattr(mon, "name", getattr(mon.species, "name", "???"))
        lvl = getattr(mon, "level", getattr(mon, "lvl", 1))
        txt = f"{name} Lv{lvl}"
        screen.blit(font.render(txt, True, (20, 20, 20)), (rect.x + 8, rect.y + 6))

        # HP bar (player side visible; foe optional)
        if is_player:
            cur = getattr(mon, "HP", 0)
            mx = getattr(mon, "MaxHP", max(1, cur))
            hp_rect = pygame.Rect(rect.x + 8, rect.y + 30, rect.w - 16, 12)
            draw_hp_bar(screen, hp_rect, cur, mx)
            hp_label = font.render(f"HP: {cur}/{mx}", True, (30, 30, 30))
            screen.blit(hp_label, (hp_rect.x, hp_rect.y - 16))

    def _draw_bottom_panel(self, screen: pygame.Surface) -> None:
        W, H = self._screen_size
        panel = pygame.Rect(0, H - 110, W, 110)
        pygame.draw.rect(screen, (245, 245, 245), panel)
        pygame.draw.line(screen, (0, 0, 0), (0, panel.y), (W, panel.y), 1)

        # Menu labels when applicable
        if self.state == "menu":
            font = pygame.font.SysFont(None, 20)
            hint = font.render("Choose an action:", True, (10, 10, 10))
            screen.blit(hint, (12, panel.y + 8))
        elif self.state == "moves":
            font = pygame.font.SysFont(None, 20)
            hint = font.render("Choose a move:", True, (10, 10, 10))
            screen.blit(hint, (12, panel.y + 8))
        elif self.state == "party":
            font = pygame.font.SysFont(None, 20)
            hint = font.render("Choose a Pokémon:", True, (10, 10, 10))
            screen.blit(hint, (12, panel.y + 8))

    def _draw_message_box(self, screen: pygame.Surface, text: str) -> None:
        W, H = self._screen_size
        box = pygame.Rect(10, H - 105, W - 20, 100)
        pygame.draw.rect(screen, (255, 255, 255), box)
        pygame.draw.rect(screen, (0, 0, 0), box, 1)
        font = pygame.font.SysFont(None, 18)
        # Basic wrap
        lines = []
        words = text.split()
        line = ""
        for w in words:
            test = f"{line} {w}".strip()
            if font.size(test)[0] < box.w - 12:
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
        y = box.y + 8
        for ln in lines[:4]:
            screen.blit(font.render(ln, True, (15, 15, 15)), (box.x + 8, y))
            y += 20

    def _draw_center_text(self, screen: pygame.Surface, text: str) -> None:
        W, H = self._screen_size
        font = pygame.font.SysFont(None, 20)
        surf = font.render(text, True, (20, 20, 20))
        screen.blit(surf, surf.get_rect(center=(W // 2, H // 2)))

    # ——— Widgets ———
    def _rebuild_menu_widgets(self) -> None:
        self._menu_buttons.clear()
        W, H = self._screen_size
        # 2x2 grid in the bottom panel
        panel_y = H - 110
        grid = [
            pygame.Rect(W - 200, panel_y + 10, 90, 36),
            pygame.Rect(W - 100, panel_y + 10, 90, 36),
            pygame.Rect(W - 200, panel_y + 56, 90, 36),
            pygame.Rect(W - 100, panel_y + 56, 90, 36),
        ]
        labels = list(self.MENU_ITEMS)

        def on_click_factory(idx: int) -> Callable[[], None]:
            def _cb() -> None:
                lab = labels[idx]
                if lab == "Fight":
                    self.state = "moves"
                elif lab == "Bag":
                    self.state = "bag"  # You can open your Bag UI here
                elif lab == "Pokémon":
                    self.state = "party"
                elif lab == "Run":
                    self.state = "run_confirm"
            return _cb

        for i, r in enumerate(grid):
            b = GUI.Button(labels[i], r, on_click=on_click_factory(i))
            self._menu_buttons.append(b)

    def _rebuild_move_widgets(self) -> None:
        self._move_buttons.clear()
        W, H = self._screen_size
        panel_y = H - 110
        # 2x2 grid of move buttons, label is TYPE only
        grid = [
            pygame.Rect(12, panel_y + 30, 140, 32),
            pygame.Rect(12 + 150, panel_y + 30, 140, 32),
            pygame.Rect(12, panel_y + 30 + 38, 140, 32),
            pygame.Rect(12 + 150, panel_y + 30 + 38, 140, 32),
        ]

        moves = getattr(self.user.party[0], "moves", []) if self.user.party else []

        def click_move(idx: int) -> Callable[[], None]:
            def _cb() -> None:
                self.pending_action = ("move", idx)
                self.state = "locked"  # outer loop performs the move, then calls unlock_to_menu()
            return _cb

        for i in range(4):
            if i < len(moves) and moves[i] is not None:
                mv = moves[i]
                label = getattr(mv, "type", "---")
            else:
                mv = None
                label = "— — —"
            b = GUI.Button(label, grid[i], on_click=click_move(i))
            self._move_buttons.append(b)

    def _rebuild_party_widgets(self) -> None:
        self._party_buttons.clear()
        W, H = self._screen_size
        panel_y = H - 110
        # 2x2 grid: positions 0..3 (1 2 / 3 4)
        cell_w, cell_h = 150, 36
        start_x, start_y = 12, panel_y + 30
        rects: List[pygame.Rect] = []
        for r in range(2):
            for c in range(2):
                rects.append(pygame.Rect(start_x + c * (cell_w + 12), start_y + r * (cell_h + 10), cell_w, cell_h))

        def on_pick(idx: int) -> Callable[[], None]:
            def _cb() -> None:
                # Validate slot has a Pokémon and is alive
                if 0 <= idx < len(self.user.party):
                    mon = self.user.party[idx]
                    if getattr(mon, "HP", 0) > 0:
                        self.pending_action = ("party", idx)
                        self.state = "locked"
                # else ignore
            return _cb

        for i, r in enumerate(rects):
            label = "— empty —"
            if i < len(self.user.party):
                mon = self.user.party[i]
                label = getattr(mon, "name", getattr(mon.species, "name", f"Slot {i+1}"))
            b = GUI.Button(label, r, on_click=on_pick(i))
            self._party_buttons.append(b)


# ——————————————————————————————————————————————————————————
# Suggested Outer-Loop Integration
# In your battle loop:
#   ui = BattleUI(user, opponent)
#   while battle_active:
#       for ev in pygame.event.get():
#           ui.handle_event(ev)
#       act = ui.consume_action()
#       if act:
#           kind, idx = act
#           if kind == "move":
#               # Perform move idx for user.party[0]; resolve animations & damage
#               # When done:
#               ui.unlock_to_menu()
#           elif kind == "party":
#               # Swap active with idx (ensure different)
#               # When done:
#               ui.unlock_to_menu()
#           elif kind == "run":
#               # Attempt to run
#               pass
#       ui.draw(screen)
#       pygame.display.flip()
