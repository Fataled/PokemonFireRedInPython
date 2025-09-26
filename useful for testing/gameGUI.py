# gameGUI.py
from __future__ import annotations

import math
from typing import Optional, List, Tuple, Union
import pygame

from app.game import pokemon, pokemon as pkmn


arrowrightoldIG = pygame.image.load('../app/data/png_Files/ui_files/_arrowPointerRight.png')
arrow = pygame.transform.scale(arrowrightoldIG, (20, 20))
pokeball = pygame.image.load('../app/data/png_Files/pokeballNew.png')

Ad = pygame.image.load('../app/data/png_Files/ui_files/_arrowPointerDown.png')
arrowDown = pygame.transform.scale(Ad, (20, 20))
arrowUp = pygame.transform.rotate(arrowDown, 180)
arrowLeft = pygame.transform.rotate(arrowUp, 90)

selectImg = pygame.image.load("../app/data/png_Files/PokemonNotSelected.png")
selectImg = pygame.transform.scale(selectImg, (245,53))
selectImg.set_colorkey((0,128,0))

selectedImg = pygame.image.load("../app/data/png_Files/PokemonSelectedButton.png")
selectedImg = pygame.transform.scale(selectedImg, (245,53))
selectedImg.set_colorkey((0,128,0))

CancelImg = pygame.image.load("../app/data/png_Files/CancelNotSelected.png")
CancelImg = pygame.transform.scale_by(CancelImg, 2)
CancelImg.set_colorkey((0,128,0))

CancelSelectedImg = pygame.image.load("../app/data/png_Files/CancelSelected.png")
CancelSelectedImg = pygame.transform.scale_by(CancelSelectedImg, 2)
CancelSelectedImg.set_colorkey((0,128,0))

arrowrightoldIG = pygame.image.load("../app/data/png_Files/PlayerHealthBar.png")
arrowrightoldIG = pygame.transform.scale_by(arrowrightoldIG, 2)

EnemyHPBAR = pygame.image.load("../app/data/png_Files/EnemyHPBar.png")
EnemyHPBAR = pygame.transform.scale_by(EnemyHPBAR, 2)

_VALID_ANCHORS = {
    "topleft","topright","bottomleft","bottomright",
    "midleft","midright","midtop","midbottom","center"
}
PAGE_SIZE = 5
# ---------- helpers ----------
def _mkfont(font_path: Optional[str], size: int) -> pygame.font.Font:
    # font_path=None uses a system default
    return pygame.font.Font(font_path, size)

def align(surf: pygame.Surface, container: pygame.Rect, where: str) -> pygame.Rect:
    r = surf.get_rect()
    return {
        "topleft": r.copy().move(container.topleft),
        "topright": r.copy().move(container.topright[0] - r.w, container.topright[1]),
        "bottomleft": r.copy().move(container.bottomleft[0], container.bottomleft[1] - r.h),
        "bottomright": r.copy().move(container.bottomright[0] - r.w, container.bottomright[1] - r.h),
        "center": surf.get_rect(center=container.center),
        "midleft": surf.get_rect(midleft=container.midleft),
        "midright": surf.get_rect(midright=container.midright),
        "midtop": surf.get_rect(midtop=container.midtop),
        "midbottom": surf.get_rect(midbottom=container.midbottom),
    }[where]

def make_icon_label(icon_surf: pygame.Surface,
                    text: str,
                    font_path,
                    size,
                    color=(0,0,0),
                    gap: int = 8,
                    pad_y: int = 0) -> pygame.Surface:
    """Return a single Surface that draws [icon][gap][text] on one row."""
    font = _mkfont(font_path, size)
    text_surf = font.render(text, True, color)

    ih, th = icon_surf.get_height(), text_surf.get_height()
    h = max(ih, th) + 2*pad_y
    w = icon_surf.get_width() + gap + text_surf.get_width()

    out = pygame.Surface((w, h), pygame.SRCALPHA)
    # vertically center both
    out.blit(icon_surf, (0, (h - ih)//2))
    out.blit(text_surf, (icon_surf.get_width() + gap, (h - th)//2))
    return out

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

class AnimatedLabel:
    def __init__(self, text: str, pos: Tuple[int, int], *,
                 font_path: Optional[str] = None, size: int = 24,
                 color: Tuple[int, int, int] = (0, 0, 0), bg: Optional[Tuple[int, int, int, int]] = None,
                 reveal_time: int = 50):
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
        self.cover = pygame.draw.rect()
        self.reveal_time = reveal_time
        self.next_fire_ms = 0
        self.revealed_pixels = 0
        self.done = False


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

    def animateText(self, surf, now_ms) -> bool:
        """
        Typewriter reveal using a cover-rect. Assumes:
          - self.rect: pygame.Rect bounding the text
          - self.bg:   background color to use as the 'cover'
          - self.reveal_time: interval in ms (e.g., 50)
          - self.next_fire_ms: next reveal timestamp (init once: now+reveal_time)
          - self.revealed_pixels: starts at 0
          - self.done: False at start; becomes True when fully revealed
          - self.draw(surf): draws the FULL text inside self.rect
        """

        # --- 1) UPDATE (advance progress before drawing) ---
        if not self.done:
            # optional catch-up if a frame stalls; cap to avoid long blocking
            steps = 0
            while now_ms >= self.next_fire_ms and steps < 4:
                self.revealed_pixels = min(self.revealed_pixels + 1, self.rect.width)
                self.next_fire_ms += self.reveal_time
                steps += 1
                if self.revealed_pixels >= self.rect.width:
                    self.done = True
                    break

        # --- 2) DRAW (background → full text → cover of unrevealed part) ---
        # clear the widget region so we don't get ghosting artifacts
        surf.fill(self.bg, self.rect)

        # draw the full text (we hide the unrevealed portion with the cover)
        self.draw(surf)

        # compute cover rect to hide the RIGHT side (unrevealed) for L→R reveal
        revealed = self.revealed_pixels
        unrevealed = self.rect.width - revealed
        if unrevealed > 0:
            cover_left = self.rect.left + revealed
            cover_rect = (cover_left, self.rect.top, unrevealed, self.rect.height)
            pygame.draw.rect(surf, self.bg, cover_rect)

        return self.done

# ---------- Button ----------
class Button:
    def __init__(self,
                 text: Union[str, pygame.Surface],  # allow Surface for label
                 rect: Union[pygame.Rect, Tuple[int, int, int, int]], *,
                 font_path: Optional[str] = None, size: int = 24,
                 text_color: Tuple[int, int, int] = (0, 0, 0),
                 bg: Optional[Union[Tuple[int, int, int], pygame.Surface]] = (220, 220, 220),
                 hover_bg: Optional[Union[Tuple[int, int, int], pygame.Surface]] = (200, 200, 200),
                 pressed_bg: Optional[Union[Tuple[int, int, int], pygame.Surface]] = (180, 180, 180),
                 disabled_bg: Optional[Union[Tuple[int, int, int], pygame.Surface]] = (160, 160, 160),
                 border_radius: int = 8,
                 on_click=None,
                 on_hover=None,
                 hover_mode="enter",
                 on_leave=None):
        """
        Set bg=None for a transparent button (only text).
        bg / hover_bg / pressed_bg / disabled_bg can be either an RGB tuple or a pygame.Surface.
        on_click: callable with no args; its return value is captured in last_click_result
        """

        self.rect = pygame.Rect(rect)
        self.font_path = font_path
        self.size = size
        self.font = _mkfont(font_path, size)

        self.text_color = text_color
        self.text = text  # keep original for set_font()
        if isinstance(text, pygame.Surface):
            self.text_surf = text.convert_alpha()
        else:
            self.text_surf = self.font.render(str(text), True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

        # backgrounds can be color tuple or Surface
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
        self.last_hover_result = None
        self.on_leave = on_leave
        self._hover_mode = hover_mode

        # cache for scaled bg surfaces: {(id(surf), w, h): scaled_surface}
        self._scale_cache: dict[tuple[int, int, int], pygame.Surface] = {}

    # --- helpers ---
    def _blit_bg(self, surf: pygame.Surface, bg_any) -> None:
        """Draw a color or a Surface as the background of the button."""
        if bg_any is None:
            return
        # Color tuple: fill rect rounded if radius > 0
        if isinstance(bg_any, tuple):
            if self.border_radius:
                pygame.draw.rect(surf, bg_any, self.rect, border_radius=self.border_radius)
            else:
                surf.fill(bg_any, self.rect)
            return
        # Surface: scale to button size (stretch), cached
        if isinstance(bg_any, pygame.Surface):
            key = (id(bg_any), self.rect.w, self.rect.h)
            scaled = self._scale_cache.get(key)
            if scaled is None:
                # smoothscale then preserve alpha
                scaled = pygame.transform.smoothscale(bg_any, (self.rect.w, self.rect.h)).convert_alpha()
                self._scale_cache[key] = scaled
            surf.blit(scaled, self.rect.topleft)

    # --- API ---
    def set_text(self, text: Union[str, pygame.Surface], alignPos: str = "center",
                 container: Optional[pygame.Rect] = None, margin: int = 0) -> None:
        self.text = text
        if isinstance(text, pygame.Surface):
            self.text_surf = text.convert_alpha()
        else:
            self.text_surf = self.font.render(str(text), True, self.text_color)

        anchor_source = container if container is not None else self.text_rect
        if alignPos not in _VALID_ANCHORS:
            alignPos = "center"

        pt = getattr(anchor_source, alignPos)
        if alignPos.endswith("left"):
            pt = (pt[0] + margin, pt[1])
        elif alignPos.endswith("right"):
            pt = (pt[0] - margin, pt[1])

        self.text_rect = self.text_surf.get_rect(**{alignPos: pt})

    def set_font(self, *, font_path: Optional[str] = None, size: Optional[int] = None) -> None:
        if font_path is not None:
            self.font_path = font_path
        if size is not None:
            self.size = size
        self.font = _mkfont(self.font_path, self.size)
        self.set_text(self.text)

    def set_visible(self, vis: bool) -> None:
        self.visible = vis

    def set_position(self, topleft: Tuple[int, int]) -> None:
        self.rect.topleft = topleft
        # re-center text in the button after moving
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def tick_hover(self):
        was = self._hover
        self._hover = self.rect.collidepoint(pygame.mouse.get_pos())
        if not self._hover and was:
            self.last_hover_result = None
            if getattr(self, "on_leave", None):
                try:
                    self.on_leave()
                except TypeError:
                    self.on_leave(self)

    def set_enabled(self, enabled: bool) -> None:
        if self.enabled == enabled:
            return
        self.enabled = enabled
        if not enabled:
            if self._hover:
                self._hover = False
                self.last_hover_result = None
                if getattr(self, "on_leave", None):
                    try:
                        self.on_leave()
                    except TypeError:
                        self.on_leave(self)
            self._pressed = False

    # --- event & draw ---
    def handle_event(self, event):
        if not self.enabled:
            return

        if event.type == pygame.MOUSEMOTION:
            was = self._hover
            self._hover = self.rect.collidepoint(event.pos)

            # ENTER
            if self._hover and not was and self.on_hover and self._hover_mode == "enter":
                self.last_hover_result = self.on_hover()

            # CONTINUOUS
            if self._hover and self.on_hover and self._hover_mode != "enter":
                self.last_hover_result = self.on_hover()

            # LEAVE
            if not self._hover and was:
                self.last_hover_result = None
                if getattr(self, "on_leave", None):
                    try:
                        self.on_leave()
                    except TypeError:
                        self.on_leave(self)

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

        # choose state bg (color or Surface)
        bg_any = self.bg
        if not self.enabled:
            bg_any = self.disabled_bg
        elif self._pressed:
            bg_any = self.pressed_bg
        elif self._hover:
            bg_any = self.hover_bg

        # draw background if provided
        self._blit_bg(surf, bg_any)

        # draw text/label on top
        surf.blit(self.text_surf, self.text_rect)

# ---------- Battle UI (lazy-bind models) ----------
class BattleUI:
    def __init__(self):
        # trainers are bound later to avoid circular imports
        self.user: Optional["pkmn.Trainer"] = None
        self.opponent: Optional[pkmn.Trainer | pkmn.Pokemon] = None
        self._item_page = 0

        # HUD labels (start as placeholders; filled after bind)
        font = "app/data/fonts/PKMN RBYGSC.ttf"  # or None for system font
        self.opponentPKMNName = Label('?', (29, 26), font_path=font, size=14, color=(0, 0, 0))
        self.opponentPKMNLV   = Label('Lv?', (140, 26), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNName         = Label('?', (219, 225), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNLV           = Label('Lv?', (320, 225), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNHP           = Label('0', (230, 265), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNMAXHP        = Label('0', (270, 265), font_path=font, size=14, color=(0, 0, 0))

        # example menu widgets
        self.Fight = Button('', (200, 310, 90, 30),
                             font_path=font, size=16, bg= None ,on_click=lambda: 1,
                            on_hover=lambda: self.Fight.set_text(arrow, alignPos="midleft", container=self.Fight.rect, margin=0),
                            hover_mode="continuous", on_leave=lambda: self.Fight.set_text(""), hover_bg=None)

        self.PkMn = Button('', (200, 350, 90, 30),
                           font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: 2, bg=None,
                           on_hover=lambda: self.PkMn.set_text(arrow, alignPos="midleft", container=self.PkMn.rect, margin=0),
                           hover_mode="continuous", on_leave=lambda: self.PkMn.set_text(""), hover_bg=None)

        self.Bag = Button('', (300, 310, 90, 30),
                          font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 3, bg=None,
                          on_hover=lambda: self.Bag.set_text(arrow, alignPos="midleft", container=self.Bag.rect, margin=0),
                          hover_mode="continuous", on_leave=lambda: self.Bag.set_text(""), hover_bg=None)

        self.Run = Button('', (300, 350, 90, 30),
                          font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 4, bg=None,
                          on_hover=lambda: self.Run.set_text(arrow, alignPos="midleft", container=self.Run.rect, margin=0),
                          hover_mode="continuous", on_leave=lambda: self.Run.set_text(""), hover_bg=None)

        self.pp = Label("PP         /", (280, 322), font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=12, color=(0, 0, 0))
        self.moveType = Label('', (320,362), font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=12, color=(0, 0, 0))
        self.movePP = Label('', (310,322), font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=10, color=(0, 0, 0))
        self.moveMaxPP = Label('', (360,322), font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=10, color=(0, 0, 0))

        self._battleWidgets: List[Union[Button, Label]] = [
            self.opponentPKMNName, self.opponentPKMNLV,
            self.PKMNName, self.PKMNLV, self.PKMNHP, self.PKMNMAXHP,
            self.Fight, self.PkMn, self.Bag, self.Run
        ]
        self._itemWidgets: List[Union[Button, Label]] = []
        self._selectPkMnWidgets: List[Union[Button, Label]] = []
        self._selectpkMnMoveWidgets: List[Union[Button, Label]] = []# built after bindV]
        self._usefulWidgets: List[Union[Button, Label]] = [self.opponentPKMNName, self.opponentPKMNLV, self.PKMNName, self.PKMNLV, self.PKMNHP, self.PKMNMAXHP]

    def selectPkMnLen(self):
        return len(self._selectPkMnWidgets)

    # Bind the models when you have them (e.g., after collision)
    def bind_trainers(self, user: pkmn.Trainer, opponent: pkmn.Trainer| pkmn.Pokemon | None = None) -> None:
        self.user = user
        self.opponent = opponent
        self._rebuild_party_widgets()
        self._rebuild_move_widgets()
        self._rebuild_item_widgets()
        self.sync_from_models()
        # fill labels from models

    def sync_from_models(self) -> None:
        """Update HUD labels from current models. Safe to call every frame."""
        if not (self.user and self.opponent):
            return

        # Local import to avoid circulars at module import-time
        import app.game.pokemon as pkmn

        p0 = self.user.party[0]

        if isinstance(self.opponent, pokemon.Pokemon):
            e0 = self.opponent
        elif isinstance(self.opponent, pokemon.Trainer):
            e0 = self.opponent.party[0]
        else:
            return

        self.PKMNHP.set_text(str(p0.stats["HP"]))
        self.PKMNMAXHP.set_text("/" +str(p0.max_hp))
        self.PKMNName.set_text(p0.nickname if p0.nickname else p0.name)
        self.PKMNLV.set_text(f'Lv{pkmn.Pokemon.level_from_xp(p0)}')
        self.opponentPKMNName.set_text(e0.name)
        self.opponentPKMNLV.set_text(f'Lv{pkmn.Pokemon.level_from_xp(e0)}')

    def _total_pages(self) -> int:
        n = len(self.user.bag)  # dict like {Item: qty}
        return max(1, math.ceil(n / PAGE_SIZE))

    def _nav_items(self, delta: int) -> None:
        """delta = -1 for prev, +1 for next"""
        tp = self._total_pages()
        self._item_page = max(0, min(self._item_page + delta, tp - 1))
        self._rebuild_item_widgets()

    def drawContinuousStats(self, screen: pygame.Surface) -> None:
        screen.blit(arrowrightoldIG, (190, 220))
        screen.blit(EnemyHPBAR, (20, 20))
        for w in self._usefulWidgets:
            w.draw(screen)

    def clearSelectPkMn(self):
        self._selectPkMnWidgets.clear()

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

    def drawMovesChoice(self, screen, events):
        result = None

        for b in self._selectpkMnMoveWidgets:
            if isinstance(b, Button):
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
        self.pp.draw(screen)
        return result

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

    def drawItemChoice(self, screen: pygame.Surface, events: List[pygame.event.Event]) -> Optional[int]:
        result = None

        for w in self._itemWidgets:
            if isinstance(w, Button):
                for e in events:
                    w.handle_event(e)
                if w.last_click_result is not None and result is None:
                    result = w.last_click_result
                    w.last_click_result = None

        for w in self._itemWidgets:
            w.draw(screen)

        return result

    def _preview_type(self, idx: int) -> None:
        mon = self.user.party[0]
        if 0 <= idx < len(mon.moves):
            slot = mon.moves[idx]
            mv, cur_pp, max_pp = _ui_move_parts(slot)
            typ = getattr(mv, "type", "—")


            self.moveType.set_text(str(typ))
            self.pp.set_text(f"PP {cur_pp} / {max_pp}")
            for lab in (self.moveType, self.pp):
                if hasattr(lab, "render"): lab.render()

    #--- Extra API ---


    def _rebuild_item_widgets(self) -> None:
        self._itemWidgets.clear()
        if not self.user:
            return

        # stable list of (item, qty); sort by name if you want consistent order
        items_list = list(self.user.bag.items())
        # items_list = sorted(self.user.bag.items(), key=lambda kv: kv[0].name.lower())

        tp = self._total_pages()
        page = self._item_page

        start = page * PAGE_SIZE
        end = start + PAGE_SIZE
        slice_ = items_list[start:end]

        x, y = 70, 90
        row_h = 45

        # Build item buttons for the current page
        for i, (item, qty) in enumerate(slice_):
            btn = Button(
                f"{item.name}                                        ",
                (x, y + i * row_h, 270, 25),
                on_click=(lambda it=item: it),  # return the item object
                bg=None,
                font_path="../app/data/fonts/PKMN RBYGSC.ttf",
                size=14
            )
            lbl = Label(f"x{qty}",
                        (300,90 + i * row_h),
                        font_path="../app/data/fonts/PKMN RBYGSC.ttf",
                        size=12
                        )
            self._itemWidgets.append(btn)
            self._itemWidgets.append(lbl)

        cancel = Button("", (285, 335, 112, 48), bg=CancelImg, on_click=lambda: 'cancel',
                        font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=12, hover_bg=CancelSelectedImg)
        self._itemWidgets.append(cancel)
        # --- Nav buttons + page indicator ---
        # positions under the list
        nav_y = y + PAGE_SIZE * row_h + 8

        # Prev (disable if on first page)
        if page > 0:
            prev_btn = Button(
                "",
                (x+200, nav_y, 20, 20),
                on_click=(lambda: self._nav_items(-1)),
                bg=None,
            )
            prev_btn.set_text(arrowDown)
            self._itemWidgets.append(prev_btn)

        # Next (disable if on last page)
        if page < tp - 1:
            next_btn = Button(
                "→",
                (x + 240, nav_y, 20, 20),
                on_click=(lambda: self._nav_items(1)),
                bg=None,
            )
            next_btn.set_text(arrowUp)
            self._itemWidgets.append(next_btn)

    def _rebuild_party_widgets(self) -> None:
        self._selectPkMnWidgets.clear()
        if not self.user:
            return
        x, y = 160, 25
        for i, mon in enumerate(self.user.party):
            btn = Button(
                f"{mon.nickname if mon.nickname else mon.name}",
                (x, y + i * 60, 235, 53),
                on_click=(lambda idx=i: idx) ,
                bg=selectImg,
                font_path="../app/data/fonts/PKMN RBYGSC.ttf",
                size=12,
                hover_bg= selectedImg
                # return index on click
            )
            hpLbL = Label(
                f"{mon.stats['HP']}/{mon.max_hp}",
                (x+145, (y+35) + i * 60),
                font_path='../app/data/fonts/PKMN RBYGSC.ttf',
                size=12
            )
            lvLbL = Label(
                f"Lv {mon.level_from_xp()}",
            (x+55, (y+35) + i * 60),
                font_path="../app/data/fonts/PKMN RBYGSC.ttf",
                size=12
            )
            btn.set_text(mon.nickname if mon.nickname else mon.name, alignPos="midleft", container=btn.rect, margin=35)
            self._selectPkMnWidgets.append(btn)
            self._selectPkMnWidgets.append(hpLbL)
            self._selectPkMnWidgets.append(lvLbL)
        cancel = Button("", (285, 335, 112, 48), bg=CancelImg, on_click=lambda: 'cancel', font_path="../app/data/fonts/PKMN RBYGSC.ttf", size=12, hover_bg= CancelSelectedImg)
        self._selectPkMnWidgets.append(cancel)

    def _rebuild_move_widgets(self) -> None:
        self._selectpkMnMoveWidgets.clear()
        if not (self.user and self.user.party):
            return

        mon = self.user.party[0]
        moves = list(getattr(mon, "moves", ()))[:4]

        cols, gap = 2, 10
        start_x, start_y = 15, 310
        btn_w, btn_h = 100, 36

        for i, slot in enumerate(moves):
            row, col = divmod(i, cols)
            x = start_x + col * (btn_w + gap)
            y = start_y + row * (btn_h + gap)

            mv, cur_pp, max_pp = _ui_move_parts(slot)
            name = getattr(mv, "name", "—")
            text = f"{name}"

            btn = Button(
                text, (x, y, btn_w, btn_h),
                font_path="../app/data/fonts/PKMN RBYGSC.ttf",
                size=12,
                on_click=(lambda idx=i: idx),
                on_hover=(lambda idx=i: self._preview_type(idx)),
                bg=None, hover_bg=None
            )
            # keep the ORIGINAL slot (wrapper) so click/PP logic is accurate
            btn.userdata = slot
            self._selectpkMnMoveWidgets.append(btn)

            if hasattr(btn, "rebuild"): btn.rebuild()

        if moves:
            self._preview_type(0)

    def rebuild_move_widgets(self) -> None:
        self._rebuild_move_widgets()

    def rebuild_party_widgets(self):
        self._rebuild_party_widgets()

    def rebuild_item_widgets(self):
        self._rebuild_item_widgets()





# ---------- Intro UI ----------
class IntroUI:
    def __init__(self, opponent_entity):
        """
        opponent_entity: anything that has .trainer with a .name (your NPC, etc.)
        """
        self.b = opponent_entity
        font = "app/data/fonts/PKMN RBYGSC.ttf"
        # multi-line label example
        self.opponentName = Label(f'{self.b.name if pkmn.Trainer else self.b.name()} wants\nto fight', (20, 310),
                                  size=24, color=(0, 0, 0), font_path=font)

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentName.draw(screen)

# helpers (place near your UI code)
def _ui_move_parts(slot):
    """
    Accepts either a PokemonMove or a LearnedMove.
    Returns (move_obj, cur_pp, max_pp)
    """
    # wrapper from your screenshot: LearnedMove(move=PokemonMove(...), pp=..., max_pp=...)
    if hasattr(slot, "move"):
        mv = slot.move
        cur_pp = getattr(slot, "pp", getattr(mv, "current_pp", getattr(mv, "max_pp", 0)))
        max_pp = getattr(slot, "max_pp", getattr(mv, "max_pp", cur_pp))
        return mv, cur_pp, max_pp
    else:
        mv = slot
        cur_pp = getattr(mv, "current_pp", getattr(mv, "max_pp", 0))
        max_pp = getattr(mv, "max_pp", cur_pp)
        return mv, cur_pp, max_pp
