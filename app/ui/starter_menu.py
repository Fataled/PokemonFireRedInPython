# app/ui/starter_menu.py
from __future__ import annotations
from typing import Sequence, Callable, Optional, Any
import pygame



class StarterMenu:
    """
    Simple 3-choice starter selector.
    Controls: Left/Right to change, Enter/Z to confirm, Esc/X to cancel.
    Draws as a centered panel; non-blocking; set gs.modal_ui=None when done.
    """
    def __init__(self, gs, options: Sequence[Any], on_done: Callable[[Optional[Any]], None]):
        self.gs = gs
        self.options = list(options)[:3]    # expect 3
        self.on_done = on_done
        self.index = 0
        self.alive = True

        # layout
        self.screen = gs.screen
        sw, sh = self.screen.get_size()
        self.panel_w, self.panel_h = 360, 210
        self.panel = pygame.Rect((sw - self.panel_w)//2, (sh - self.panel_h)//2, self.panel_w, self.panel_h)

        self.title_font = pygame.font.Font(getattr(gs, "default_font_path", None) or pygame.font.get_default_font(), 18)
        self.name_font  = pygame.font.Font(getattr(gs, "default_font_path", None) or pygame.font.get_default_font(), 16)
        self.help_font  = pygame.font.Font(getattr(gs, "default_font_path", None) or pygame.font.get_default_font(), 14)

        # optional: dim background slightly
        self.dim_surf = pygame.Surface((sw, sh), pygame.SRCALPHA)
        self.dim_surf.fill((0,0,0,120))

        # slots for 3 choices
        gap = 14
        slot_w = (self.panel_w - 4*gap) // 3
        slot_h = 110
        top_y  = self.panel.top + 56
        x = self.panel.left + gap
        self.slots = [
            pygame.Rect(x + i*(slot_w+gap), top_y, slot_w, slot_h)
            for i in range(3)
        ]

    # --- lifecycle ---
    def close(self, choice: Optional[Any]) -> None:
        if not self.alive: return
        self.alive = False
        try:
            self.on_done(choice)
        finally:
            # hand control back to the game
            self.gs.modal_ui = None

    # --- input / update / draw ---
    def handle_event(self, e: pygame.event.Event) -> None:
        if not self.alive: return
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_LEFT, pygame.K_a):
                self.index = (self.index - 1) % len(self.options)
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                self.index = (self.index + 1) % len(self.options)
            elif e.key in (pygame.K_RETURN, pygame.K_z):
                self.close(self.options[self.index])
            elif e.key in (pygame.K_ESCAPE, pygame.K_x):
                self.close(None)

    def update(self, dt_ms: int) -> None:
        # no-op; sprinkle animations here if you like
        pass

    def draw(self, screen: pygame.Surface) -> None:
        if not self.alive: return
        # 1) dim bg
        screen.blit(self.dim_surf, (0,0))
        # 2) panel
        pygame.draw.rect(screen, (245,245,245), self.panel, border_radius=12)
        pygame.draw.rect(screen, (30,30,30),   self.panel, width=2, border_radius=12)
        # 3) title
        title = self.title_font.render("Choose your starter", True, (20,20,20))
        screen.blit(title, (self.panel.centerx - title.get_width()//2, self.panel.top + 14))
        # 4) slots
        for i, rect in enumerate(self.slots):
            is_sel = (i == self.index)
            pygame.draw.rect(screen, (230,230,230) if is_sel else (240,240,240), rect, border_radius=10)
            pygame.draw.rect(screen, (0,0,0), rect, width=2 if is_sel else 1, border_radius=10)
            # sprite or ball placeholder
            sprite = getattr(self.options[i], "sprite", None) or getattr(self.options[i], "icon", None)
            if sprite and isinstance(sprite, pygame.Surface):
                # center sprite
                sr = sprite.get_rect(center=(rect.centerx, rect.top+46))
                screen.blit(sprite, sr)
            else:
                # draw a pokéball-ish placeholder
                center = (rect.centerx, rect.top+46)
                pygame.draw.circle(screen, (255,255,255), center, 20)
                pygame.draw.circle(screen, (0,0,0), center, 20, 2)
                pygame.draw.line(screen, (0,0,0), (center[0]-20, center[1]), (center[0]+20, center[1]), 2)
                pygame.draw.circle(screen, (0,0,0), center, 6, 2)

            # name
            # app/ui/starter_menu.py (ensure these lookups exist)
            name = getattr(self.options[i], "name", None) or getattr(self.options[i], "species", "???")
            sprite = getattr(self.options[i], "frontImg", None) or getattr(self.options[i], "icon", None)
            sprite = pygame.transform.scale_by(sprite, 0.8)

            name_surf = self.name_font.render(str(name), True, (20,20,20))
            screen.blit(name_surf, (rect.centerx - name_surf.get_width()//2, rect.bottom - 26))
            screen.blit(sprite,(rect.centerx - sprite.get_width()//2, rect.bottom - 150))
        # 5) help
        help_text = self.help_font.render("←/→ choose   Z/Enter confirm   X/Esc cancel", True, (40,40,40))
        screen.blit(help_text, (self.panel.centerx - help_text.get_width()//2, self.panel.bottom - 24))
