# gameGUI.py
from __future__ import annotations

import math
from typing import Optional, List, Tuple, Union
import pygame

import pokemon
import pokemon as pkmn

img = pygame.image.load('png_Files/ui_files/_arrowPointerRight.png')
arrow = pygame.transform.scale(img, (20, 20))
pokeball = pygame.image.load('png_Files/ui_files/pokeball.png').convert_alpha()
scaledPokeball = pygame.transform.scale(pokeball, (20, 20))
scaledPokeball.set_colorkey((255, 127, 39))

Ad = pygame.image.load('png_Files/ui_files/_arrowPointerDown.png')
arrowDown = pygame.transform.scale(Ad, (20, 20))
arrowUp = pygame.transform.rotate(arrowDown, 180)
arrowLeft = pygame.transform.rotate(arrowUp, 90)


_VALID_ANCHORS = {
    "topleft","topright","bottomleft","bottomright",
    "midleft","midright","midtop","midbottom","center"
}
PAGE_SIZE = 3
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


# ---------- Button ----------
class Button:
    def __init__(self,
                 text: str | pygame.Surface,  # <- allow Surface
                 rect: Union[pygame.Rect, Tuple[int, int, int, int]], *,
                 font_path: Optional[str] = None, size: int = 24,
                 text_color: Tuple[int, int, int] = (0, 0, 0),
                 bg: Optional[Tuple[int, int, int]] = (220, 220, 220),
                 hover_bg: Optional[Tuple[int, int, int]] = (200, 200, 200),
                 pressed_bg: Optional[Tuple[int, int, int]] = (180, 180, 180),
                 disabled_bg: Optional[Tuple[int, int, int]] = (160, 160, 160),
                 border_radius: int = 8,
                 on_click=None,
                 on_hover=None,
                 hover_mode="enter",
                 on_leave=None):
        """
        Set bg=None for a transparent button (only text).
        on_click: callable with no args; its return value is captured in last_click_result
        """

        self.text = text
        self.text_color = text_color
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
        self.on_leave = on_leave
        self._hover_mode = hover_mode
        # render-or-accept surface (exactly like set_text does)
        if isinstance(text, pygame.Surface):
            self.text_surf = text.convert_alpha()
        else:
            self.text_surf = self.font.render(str(text), True, self.text_color)

        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

        # <- read/clear this after handle_event
    # --- API ---
    def set_text(self, text: str | pygame.Surface, alignPos: str = "center",
                 container: pygame.Rect | None = None, margin: int = 0) -> None:
        # 1) render
        if isinstance(text, pygame.Surface):
            self.text_surf = text.convert_alpha()
        else:
            self.text_surf = self.font.render(str(text), True, self.text_color)

        # 2) choose anchor source: container (preferred) or previous rect
        anchor_source = container if container is not None else self.text_rect
        if alignPos not in _VALID_ANCHORS:
            alignPos = "center"

        # 3) get anchor point, apply margin if aligning to left/right
        pt = getattr(anchor_source, alignPos)

        # horizontal margins for left/right variants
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
            # force clear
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

        if self.enabled:
            if event.type == pygame.MOUSEMOTION:
                was = self._hover
                self._hover = self.rect.collidepoint(event.pos)

                # --- ENTER ---
                if self._hover and not was and self.on_hover and self._hover_mode == "enter":
                    self.last_hover_result = self.on_hover()

                # --- CONTINUOUS ---
                if self._hover and self.on_hover and self._hover_mode != "enter":
                    self.last_hover_result = self.on_hover()

                # --- LEAVE (important!) ---
                if not self._hover and was:
                    self.last_hover_result = None  # clear any hover-only data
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
        self.opponent: Optional[pkmn.Trainer | pkmn.Pokemon] = None
        self._item_page = 0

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

        self.Fight = Button('', (175, 302, 125, 30),
                             font_path=font, size=16, bg= None ,on_click=lambda: 1,
                            on_hover=lambda: self.Fight.set_text(arrow, alignPos="bottomleft", container=self.Fight.rect, margin=5),
                            hover_mode="continuous", on_leave=lambda: self.Fight.set_text(""))

        self.PkMn = Button('', (300, 305, 75, 30),
                          font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: 2, bg=None,
                           on_hover=lambda: self.PkMn.set_text(arrow, alignPos="midleft", container=self.PkMn.rect, margin=2),
                           hover_mode="continuous", on_leave=lambda: self.PkMn.set_text(""))

        self.Bag = Button('', (175,350,125,30),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 3, bg=None,
                          on_hover=lambda: self.Bag.set_text(arrow, alignPos="midleft", container=self.Bag.rect, margin=5),
                          hover_mode="continuous", on_leave=lambda: self.Bag.set_text(""))

        self.Run = Button('', (300,350,75,30),
                    font_path="fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 4,bg=None,
                          on_hover=lambda: self.Run.set_text(arrow, alignPos="midleft", container=self.Run.rect, margin=2),
                          hover_mode="continuous", on_leave=lambda: self.Run.set_text(""))

        self.moveType = Label('', (50,220), font_path="fonts/PKMN RBYGSC.ttf", size=24, color=(0, 0, 0))
        self.movePP = Label('', (100, 245), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))
        self.moveMaxPP = Label('', (165,245), font_path="fonts/PKMN RBYGSC.ttf", size=20, color=(0, 0, 0))

        self._battleWidgets: List[Union[Button, Label]] = [
            self.opponentPKMNName, self.opponentPKMNLV,
            self.PKMNName, self.PKMNLV, self.PKMNHP, self.PKMNMAXHP,
            self.Fight, self.PkMn, self.Bag, self.Run
        ]
        self._itemWidgets: List[Union[Button, Label]] = []
        self._selectPkMnWidgets: List[Union[Button, Label]] = []
        self._selectpkMnMoveWidgets: List[Union[Button, Label]] = []# built after bind
        self._menuWidgets: List[Union[Button, Label]]   = [self.opponentPKMNName, self.opponentPKMNLV]
        self._usefulWidgets: List[Union[Button, Label]] = [self.opponentPKMNName, self.opponentPKMNLV, self.PKMNName, self.PKMNLV, self.PKMNHP, self.PKMNMAXHP]

    # Bind the models when you have them (e.g., after collision)
    def bind_trainers(self, user: pkmn.Trainer, opponent: pkmn.Trainer| pkmn.Pokemon | None = None) -> None:
        self.user = user
        self.opponent = opponent
        self._rebuild_party_widgets()
        self._rebuild_move_widgets()
        self.sync_from_models()
        # fill labels from models

    def sync_from_models(self) -> None:
        """Update HUD labels from current models. Safe to call every frame."""
        if not (self.user and self.opponent):
            return

        # Local import to avoid circulars at module import-time
        import pokemon as pkmn

        p0 = self.user.party[0]

        if isinstance(self.opponent, pokemon.Pokemon):
            e0 = self.opponent
        elif isinstance(self.opponent, pokemon.Trainer):
            e0 = self.opponent.party[0]
        else:
            return

        self.PKMNHP.set_text(str(p0.stats["HP"]))
        self.PKMNMAXHP.set_text(str(p0.max_hp))
        self.PKMNName.set_text(p0.nickname if p0.nickname else p0.name)
        self.PKMNLV.set_text(f':L{pkmn.Pokemon.level_from_xp(p0)}')
        self.opponentPKMNName.set_text(e0.name)
        self.opponentPKMNLV.set_text(f':L{pkmn.Pokemon.level_from_xp(e0)}')

    def _total_pages(self) -> int:
        n = len(self.user.bag)  # dict like {Item: qty}
        return max(1, math.ceil(n / PAGE_SIZE))

    def _nav_items(self, delta: int) -> None:
        """delta = -1 for prev, +1 for next"""
        tp = self._total_pages()
        self._item_page = max(0, min(self._item_page + delta, tp - 1))
        self._rebuild_item_widgets()



    def drawContinuousStats(self, screen: pygame.Surface) -> None:
        for w in self._usefulWidgets:
            w.draw(screen)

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


    def drawMenu(self, screen: pygame.Surface) -> None:
        for w in self._menuWidgets:
            w.draw(screen)

    def _preview_type(self, idx: int) -> None:
        if not (self.user and self.user.party): return
        mon = self.user.party[0]
        if not (0 <= idx < len(mon.moves)): return
        mv = mon.moves[idx]
        self.moveType.set_text(str(getattr(mv, "type", "?")))
        self.movePP.set_text(str(getattr(mv, "power_points", "?")))
        self.moveMaxPP.set_text(str(getattr(mv, "max_pp", "?")))

    #--- Extra API ---
    def disable_battle_widgets(self):
        for w in self._battleWidgets:
            if isinstance(w, Button):
                w.set_enabled(False)  # uses the method above

    def enable_battle_widgets(self):
        for w in self._battleWidgets:
            if isinstance(w, Button):
                w.set_enabled(True)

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

        x, y = 100, 90
        row_h = 45

        # Build item buttons for the current page
        for i, (item, qty) in enumerate(slice_):
            btn = Button(
                f"{item.name}                                        ",
                (x, y + i * row_h, 270, 25),
                on_click=(lambda it=item: it),  # return the item object
                bg=None,
                font_path="fonts/PKMN RBYGSC.ttf",
                size=14
            )
            lbl = Label(f"x{qty}",
                        (300,90 + i * row_h),
                        font_path="fonts/PKMN RBYGSC.ttf",
                        size=12
            )
            self._itemWidgets.append(btn)
            self._itemWidgets.append(lbl)

        cancel = Button("cancel", (100,220, 190,25),bg=None, on_click=lambda: 'cancel')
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
        x, y = 20, 15
        for i, mon in enumerate(self.user.party):
            btn = Button(
                f"{mon.nickname if mon.nickname else mon.name}",
                (x, y + i * 40, 300, 15),
                on_click=(lambda idx=i: idx) ,
                bg=None,
                font_path="fonts/PKMN RBYGSC.ttf",
                size=12
                # return index on click
            )
            label = mon.nickname if mon.nickname else mon.name
            combo = make_icon_label(scaledPokeball, label, font_path="fonts/PKMN RBYGSC.ttf", size=12)
            btn.set_text(combo)
            self._selectPkMnWidgets.append(btn)
        cancel = Button("cancel", (100,240, 200,25),bg=None, on_click=lambda: 'cancel',font_path="fonts/PKMN RBYGSC.ttf",size=12)
        self._selectPkMnWidgets.append(cancel)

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
                font_path='fonts/PKMN RBYGSC.ttf',
                size=14,
                on_click=(lambda idx=i: idx),  # select by index
                on_hover=(lambda idx=i: self._preview_type(idx)), # update label on hover
                bg=None  # uncomment for transparent buttons
            )
            self._selectpkMnMoveWidgets.append(btn)

        cancel = Button("cancel", (10,290, 80,100), bg=None, on_click=lambda: 'cancel')
        cancel.set_text(arrowLeft)
        self._selectpkMnMoveWidgets.append(cancel)

        # set an initial preview ONCE (slot 0), not inside the loop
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
        font = "fonts/PKMN RBYGSC.ttf"
        # multi-line label example
        self.opponentName = Label(f'{self.b.trainer.name if pkmn.Trainer else self.b.name()} wants\n\nto fight', (20, 300),
                                  size=24, color=(0, 0, 0), font_path=font)

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentName.draw(screen)
