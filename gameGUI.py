# gameGUI.py
from __future__ import annotations

from typing import TYPE_CHECKING, Optional, List, Tuple, Union
import pygame

if TYPE_CHECKING:
    # Only for type checkers; not executed at runtime
    import pokemon as pkmn


# ---------- helpers ----------
def _mkfont(font_path: Optional[str], size: int) -> pygame.font.Font:
    # font_path=None uses a system default
    return pygame.font.Font(font_path, size)


# ---------- Label ----------
class Label:
    def __init__(self, text: str, pos: Tuple[int, int], *,
                 font_path: Optional[str] = None, size: int = 24,
                 color: Tuple[int, int, int] = (0, 0, 0), bg: Optional[Tuple[int, int, int, int]] = None):
        """
        bg=None -> transparent. Otherwise pass RGB or RGBA.
        """
        self.font_path = font_path
        self.size = size
        self.color = color
        self.bg = bg

        self.font = _mkfont(font_path, size)
        self.text = text
        self.image = self.font.render(text, True, color)
        self.rect = self.image.get_rect(topleft=pos)
        self.visible = True

    # --- API ---
    def set_text(self, text: str) -> None:
        if text != self.text:
            self.text = text
            self.image = self.font.render(self.text, True, self.color)
            self.rect.size = self.image.get_size()

    def set_font(self, *, font_path: Optional[str] = None, size: Optional[int] = None) -> None:
        if font_path is not None:
            self.font_path = font_path
        if size is not None:
            self.size = size
        self.font = _mkfont(self.font_path, self.size)
        self.image = self.font.render(self.text, True, self.color)
        self.rect.size = self.image.get_size()

    def set_color(self, color: Tuple[int, int, int]) -> None:
        self.color = color
        self.image = self.font.render(self.text, True, self.color)

    def set_visible(self, vis: bool) -> None:
        self.visible = vis

    def set_position(self, topleft: Tuple[int, int]) -> None:
        self.rect.topleft = topleft

    def draw(self, surf: pygame.Surface) -> None:
        if not self.visible:
            return
        if self.bg is not None:
            pygame.draw.rect(surf, self.bg, self.rect)
        surf.blit(self.image, self.rect)


# ---------- Button ----------
class Button:
    def __init__(self, text: str, rect: Union[pygame.Rect, Tuple[int, int, int, int]], *,
                 font_path: Optional[str] = None, size: int = 24, text_color: Tuple[int, int, int] = (0, 0, 0),
                 bg: Optional[Tuple[int, int, int]] = (220, 220, 220),
                 hover_bg: Optional[Tuple[int, int, int]] = (200, 200, 200),
                 pressed_bg: Optional[Tuple[int, int, int]] = (180, 180, 180),
                 disabled_bg: Optional[Tuple[int, int, int]] = (160, 160, 160),
                 border_radius: int = 8,
                 on_click=None,
                 on_hover=None,
                 hover_mode = "enter"):
        """
        Set bg=None for a transparent button (only text).
        on_click: callable with no args; its return value is captured in last_click_result
        """
        self.rect = pygame.Rect(rect)
        self.font_path = font_path
        self.size = size
        self.font = _mkfont(font_path, size)

        self.text = text
        self.text_color = text_color
        self.text_surf = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

        self.bg = bg
        self.hover_bg = hover_bg if hover_bg is not None else bg
        self.pressed_bg = pressed_bg if pressed_bg is not None else self.hover_bg
        self.disabled_bg = disabled_bg if disabled_bg is not None else bg
        self.border_radius = border_radius

        self.enabled = True
        self.visible = True
        self._hover = False
        self._pressed = False
        self.on_click = on_click
        self.last_click_result = None

        self.on_hover = on_hover
        self.last_hover_result = None  # <- new
        self._hover = False
        self._pressed = False
        self._hover_mode = hover_mode
        # <- read/clear this after handle_event

    # --- API ---
    def set_text(self, text: str) -> None:
        self.text = text
        self.text_surf = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def set_font(self, *, font_path: Optional[str] = None, size: Optional[int] = None) -> None:
        if font_path is not None:
            self.font_path = font_path
        if size is not None:
            self.size = size
        self.font = _mkfont(self.font_path, self.size)
        self.set_text(self.text)

    def set_enabled(self, en: bool) -> None:
        self.enabled = en
        if not en:
            self._hover = False
            self._pressed = False

    def set_visible(self, vis: bool) -> None:
        self.visible = vis

    def set_position(self, topleft: Tuple[int, int]) -> None:
        self.rect.topleft = topleft
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    # --- event & draw ---
    def handle_event(self, event):
        if not (self.visible and self.enabled):
            return

        if event.type == pygame.MOUSEMOTION:
            was = self._hover
            self._hover = self.rect.collidepoint(event.pos)

            # fire hover callback (enter-only or continuous)
            if self.on_hover:
                if self._hover_mode == "enter":
                    if self._hover and not was:
                        self.last_hover_result = self.on_hover()
                else:  # "continuous"
                    if self._hover:
                        self.last_hover_result = self.on_hover()

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.last_click_result = self.on_click()
            self._pressed = False

    def draw(self, surf: pygame.Surface) -> None:
        if not self.visible:
            return
        if self.bg is not None:
            if not self.enabled:
                color = self.disabled_bg
            elif self._pressed:
                color = self.pressed_bg
            elif self._hover:
                color = self.hover_bg
            else:
                color = self.bg
            pygame.draw.rect(surf, color, self.rect, border_radius=self.border_radius)
        surf.blit(self.text_surf, self.text_rect)


# ---------- Battle UI (lazy-bind models) ----------
class BattleUI:
    def __init__(self):
        # trainers are bound later to avoid circular imports
        self.user: Optional["pkmn.Trainer"] = None
        self.opponent: Optional["pkmn.Trainer"] = None

        # HUD labels (start as placeholders; filled after bind)
        font = "fonts/PKMN RBYGSC.ttf"  # or None for system font
        self.opponentPKMNName = Label('?', (20, 0), font_path=font, size=24, color=(0, 0, 0))
        self.opponentPKMNLV   = Label(':L?', (85, 27), font_path=font, size=16, color=(0, 0, 0))
        self.PKMNName         = Label('?', (200, 153), font_path=font, size=24, color=(0, 0, 0))
        self.PKMNLV           = Label(':L?', (280, 180), font_path=font, size=16, color=(0, 0, 0))
        self.PKMNHP           = Label('0', (220, 225), font_path=font, size=20, color=(0, 0, 0))
        self.PKMNMAXHP        = Label('0', (300, 225), font_path=font, size=20, color=(0, 0, 0))

        # example menu widgets
        self.Cancel = Button('Cancel', (100, 84, 200, 30), font_path=font, size=16, bg=None,
                             on_click=lambda: "q")
        self.pokeBallCount = Button('PokeBalls', (100, 128, 200, 30), font_path=font, size=16, bg=None,
                                    on_click=lambda: "pokeballs")

        self.Fight = Button('', (201, 300, 92, 40),
                             font_path=font, size=16, on_click=lambda: 1, bg=None)

        self.PkMn = Button('', (320, 300, 62, 30),
                          font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: 2, bg=None)

        self.Bag = Button('', (201,350,92,30),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 3, bg=None )

        self.Run = Button('', (320,350,62,30),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 4,bg=None )

        self.moveType = Label('', (50,220), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
        self.movePP = Label('', (100, 245), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
        self.moveMaxPP = Label('', (165,245), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))

        self._battleWidgets: List[Union[Button, Label]] = [
            self.opponentPKMNName, self.opponentPKMNLV,
            self.PKMNName, self.PKMNLV, self.PKMNHP, self.PKMNMAXHP,
            self.Fight, self.PkMn, self.Bag, self.Run
        ]
        self._selectPkMnWidgets: List[Union[Button, Label]] = []
        self._selectpkMnMoveWidgets: List[Union[Button, Label]] = []# built after bind
        self._menuWidgets: List[Union[Button, Label]]   = [self.opponentPKMNName, self.opponentPKMNLV]

    # Bind the models when you have them (e.g., after collision)
    def bind_trainers(self, user: pkmn.Trainer, opponent: pkmn.Trainer | None = None) -> None:
        self.user = user
        self.opponent = opponent
        self._rebuild_party_widgets()
        self._rebuild_move_widgets()
        self.sync_from_models()
        # fill labels from models

    def _rebuild_party_widgets(self) -> None:
        self._selectPkMnWidgets.clear()
        if not self.user:
            return
        x, y = 20, 15
        for i, mon in enumerate(self.user.party):
            btn = Button(
                f"{i + 1}. {mon.name}",
                (x, y + i * 40, 300, 15),
                on_click=(lambda idx=i: idx) ,
                bg=None# return index on click
            )
            self._selectPkMnWidgets.append(btn)

    def _preview_type(self, idx: int) -> None:
        if not (self.user and self.user.party): return
        mon = self.user.party[0]
        if not (0 <= idx < len(mon.moves)): return
        mv = mon.moves[idx]
        self.moveType.set_text(str(getattr(mv, "type", "?")))
        self.movePP.set_text(str(getattr(mv, "power_points", "?")))
        self.moveMaxPP.set_text(str(getattr(mv, "max_pp", "?")))

    def _rebuild_move_widgets(self) -> None:
        self._selectpkMnMoveWidgets.clear()
        if not (self.user and self.user.party):
            return

        mon = self.user.party[0]
        moves = list(mon.moves)  # MoveSet is iterable

        # 2×2 grid: 1 2 / 3 4
        cols = 2
        gap  = 8
        start_x, start_y = 110, 295
        btn_w, btn_h = 120, 28

        for i, move in enumerate(moves):
            row = i // cols
            col = i %  cols
            x = start_x + col * (btn_w + gap)
            y = start_y + row * (btn_h + gap)

            # Button text = TYPE only
            btn = Button(
                f"{getattr(move, 'name', '?')}",
                (x, y, btn_w, btn_h),
                on_click=(lambda idx=i: idx),  # select by index
                on_hover=(lambda idx=i: self._preview_type(idx)), # update label on hover
                bg=None  # uncomment for transparent buttons
            )
            self._selectpkMnMoveWidgets.append(btn)

        # set an initial preview ONCE (slot 0), not inside the loop
        self._preview_type(0)


    def rebuild_move_widgets(self) -> None:
        self._rebuild_move_widgets()

    def rebuild_party_widgets(self):
        self._rebuild_party_widgets()

    def drawPkMnSwap(self, screen: pygame.Surface, events: List[pygame.event.Event]) -> Optional[int]:
        """Feed events to party buttons, draw them, and return selected index (or None)."""
        result = None

        # handle events first
        for w in self._selectPkMnWidgets:
            if isinstance(w, Button):
                for e in events:
                    w.handle_event(e)
                if w.last_click_result is not None and result is None:
                    result = w.last_click_result
                    w.last_click_result = None  # consume once

        # draw
        for w in self._selectPkMnWidgets:
            w.draw(screen)

        return result

    def drawMovesChoice(self, screen, events):
        result = None
        for b in self._selectpkMnMoveWidgets:
            for e in events:
                b.handle_event(e)
            if b.last_click_result is not None and result is None:
                result = b.last_click_result
                b.last_click_result = None
            b.draw(screen)

        # draw the single type label
        self.moveType.draw(screen)
        self.movePP.draw(screen)
        self.moveMaxPP.draw(screen)
        return result  # clicked move index or None

    def sync_from_models(self) -> None:
        """Update HUD labels from current models. Safe to call every frame."""
        if not (self.user and self.opponent):
            return

        # Local import to avoid circulars at module import-time
        import pokemon as pkmn

        p0 = self.user.party[0]
        e0 = self.opponent.party[0]

        self.PKMNHP.set_text(str(p0.stats["HP"]))
        self.PKMNMAXHP.set_text(str(p0.max_hp))
        self.PKMNName.set_text(p0.name)
        self.PKMNLV.set_text(f':L{pkmn.Pokemon.level_from_xp(p0)}')
        self.opponentPKMNName.set_text(e0.name)
        self.opponentPKMNLV.set_text(f':L{pkmn.Pokemon.level_from_xp(e0)}')

    def drawMainScene(self, screen: pygame.Surface, events: List[pygame.event.Event]) -> Optional[int]:
        result = None

        for w in self._battleWidgets:
            if isinstance(w, Button):
                for e in events:
                    w.handle_event(e)
                if w.last_click_result is not None and result is None:
                    result = w.last_click_result
                    w.last_click_result = None  # consume once

        # draw
        for w in self._battleWidgets:
            w.draw(screen)

        return result

    def drawMenu(self, screen: pygame.Surface) -> None:
        for w in self._menuWidgets:
            w.draw(screen)




# ---------- Intro UI ----------
class IntroUI:
    def __init__(self, opponent_entity):
        """
        opponent_entity: anything that has .trainer with a .name (your NPC, etc.)
        """
        self.b = opponent_entity
        font = "fonts/PKMN RBYGSC.ttf"
        # multi-line label example
        self.opponentName = Label(f'{self.b.trainer.name} wants\n\nto fight', (20, 300),
                                  size=24, color=(0, 0, 0), font_path=font)

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentName.draw(screen)
