from __future__ import annotations

import math
from pathlib import Path
from typing import List, Optional, Union

import pygame

# External game modules expected by existing codebase
from app.game.pokemon import Pokemon, Trainer
from .widgets import Label, Button

# Base folders resolved from this file's location
_UI_DIR   = Path(__file__).resolve().parent          # app/ui
_APP_DIR  = _UI_DIR.parent                            # app
_DATA_DIR = _APP_DIR / "data"                         # app/data
_PNG_DIR  = _DATA_DIR / "png_Files"                   # app/data/png_Files
_UI_PNG   = _PNG_DIR / "ui_files"                     # app/data/png_Files/ui_files
_FONTS    = _DATA_DIR / "fonts"                       # app/data/fonts

def _load(path: Path, *, alpha=True):
    surf = pygame.image.load(str(path))
    return surf

def _load_scaled(path: Path, size, *, alpha=True):
    img = _load(path, alpha=alpha)
    return pygame.transform.scale(img, size)

def _load_scaled_by(path: Path, factor, *, alpha=True):
    img = _load(path, alpha=alpha)
    return pygame.transform.scale_by(img, factor)

partyslot0N = _load(_PNG_DIR / "PkMnSlot0N.png")
partyslot0N = pygame.transform.scale(partyslot0N, (150, 150))
partyslot0S = _load(_PNG_DIR / "PkMnSlot0S.png")
partyslot0S = pygame.transform.scale(partyslot0S, (150, 150))


arrowrightoldIG = _load(_UI_PNG / "_arrowPointerRight.png")
arrow           = pygame.transform.scale(arrowrightoldIG, (20, 20))

pokeball        = _load(_PNG_DIR / "pokeballNew.png")

Ad              = _load(_UI_PNG / "_arrowPointerDown.png")
arrowDown       = pygame.transform.scale(Ad, (20, 20))
arrowUp         = pygame.transform.rotate(arrowDown, 180)
arrowLeft       = pygame.transform.rotate(arrowUp, 90)

selectImg       = _load(_PNG_DIR / "PokemonNotSelected.png", alpha=True)
selectImg       = pygame.transform.scale(selectImg, (245, 53))
selectImg.set_colorkey((0, 128, 0))

selectedImg     = _load(_PNG_DIR / "PokemonSelectedButton.png", alpha=True)
selectedImg     = pygame.transform.scale(selectedImg, (245, 53))
selectedImg.set_colorkey((0, 128, 0))

CancelImg       = _load_scaled_by(_PNG_DIR / "CancelNotSelected.png", 2, alpha=True)
CancelImg.set_colorkey((0, 128, 0))

CancelSelectedImg = _load_scaled_by(_PNG_DIR / "CancelSelected.png", 2, alpha=True)
CancelSelectedImg.set_colorkey((0, 128, 0))

PlayerHPBar     = _load_scaled_by(_PNG_DIR / "PlayerHealthBar.png", 2, alpha=True)

EnemyHPBAR      = _load_scaled_by(_PNG_DIR / "EnemyHPBar.png", 2, alpha=True)

PAGE_SIZE = 5

class BattleUI:
    def __init__(self):
        # trainers are bound later to avoid circular imports
        self.user: Optional[Trainer] = None
        self.opponent: Optional[Trainer | Pokemon] = None
        self._item_page = 0

        # HUD labels (start as placeholders; filled after bind)
        font = "app/data/fonts/PKMN RBYGSC.ttf"  # or None for system font
        self.opponentPKMNName = Label('?', (29, 26), font_path=font, size=14, color=(0, 0, 0))
        self.opponentPKMNLV   = Label('Lv?', (140, 26), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNName         = Label('?', (219, 225), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNLV           = Label('Lv?', (320, 225), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNHP           = Label('0', (230, 265), font_path=font, size=14, color=(0, 0, 0))
        self.PKMNMAXHP        = Label('0', (270, 265), font_path=font, size=14, color=(0, 0, 0))
        self.opponentNameBegin = Label(
            self.opponent.name if self.opponent else "?",
            (20, 310), font_path=font, size=14, color=(0, 0, 0)
        )

        # example menu widgets
        self.Fight = Button('', (200, 310, 90, 30),
                             font_path=font, size=16, bg= None ,on_click=lambda: 1,
                            on_hover=lambda: self.Fight.set_text(arrow, alignPos="midleft", container=self.Fight.rect, margin=0),
                            hover_mode="continuous", on_leave=lambda: self.Fight.set_text(""), hover_bg=None)

        self.PkMn = Button('', (200, 350, 90, 30),
                           font_path="app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda: 2, bg=None,
                           on_hover=lambda: self.PkMn.set_text(arrow, alignPos="midleft", container=self.PkMn.rect, margin=0),
                           hover_mode="continuous", on_leave=lambda: self.PkMn.set_text(""), hover_bg=None)

        self.Bag = Button('', (300, 310, 90, 30),
                          font_path="app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 3, bg=None,
                          on_hover=lambda: self.Bag.set_text(arrow, alignPos="midleft", container=self.Bag.rect, margin=0),
                          hover_mode="continuous", on_leave=lambda: self.Bag.set_text(""), hover_bg=None)

        self.Run = Button('', (300, 350, 90, 30),
                          font_path="app/data/fonts/PKMN RBYGSC.ttf", size=16, on_click=lambda : 4, bg=None,
                          on_hover=lambda: self.Run.set_text(arrow, alignPos="midleft", container=self.Run.rect, margin=0),
                          hover_mode="continuous", on_leave=lambda: self.Run.set_text(""), hover_bg=None)

        self.pp = Label("PP         /", (280, 322), font_path="app/data/fonts/PKMN RBYGSC.ttf", size=12, color=(0, 0, 0))
        self.moveType = Label('', (320,362), font_path="app/data/fonts/PKMN RBYGSC.ttf", size=12, color=(0, 0, 0))
        self.movePP = Label('', (310,322), font_path="app/data/fonts/PKMN RBYGSC.ttf", size=10, color=(0, 0, 0))
        self.moveMaxPP = Label('', (360,322), font_path="app/data/fonts/PKMN RBYGSC.ttf", size=10, color=(0, 0, 0))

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
    def bind_trainers(self, user: Trainer, opponent: Trainer| Pokemon | None = None) -> None:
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

        p0 = self.user.party[0]

        if isinstance(self.opponent, Pokemon):
            e0 = self.opponent
        elif isinstance(self.opponent, Trainer):
            e0 = self.opponent.party[0]
        else:
            return

        self.PKMNHP.set_text(str(p0.stats["HP"]))
        self.PKMNMAXHP.set_text("/" +str(p0.max_hp))
        self.PKMNName.set_text(p0.nickname if p0.nickname else p0.name)
        self.PKMNLV.set_text(f'Lv{Pokemon.level_from_xp(p0)}')
        self.opponentPKMNName.set_text(e0.name)
        self.opponentPKMNLV.set_text(f'Lv{Pokemon.level_from_xp(e0)}')

    def _total_pages(self) -> int:
        n = len(self.user.bag)  # dict like {Item: qty}
        return max(1, math.ceil(n / PAGE_SIZE))

    def _nav_items(self, delta: int) -> None:
        """delta = -1 for prev, +1 for next"""
        tp = self._total_pages()
        self._item_page = max(0, min(self._item_page + delta, tp - 1))
        self._rebuild_item_widgets()

    def drawIntro(self, screen: pygame.Surface) -> None:
        self.opponentNameBegin.draw(screen)


    def drawContinuousStats(self, screen: pygame.Surface) -> None:
        screen.blit(PlayerHPBar, (190, 220))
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
                font_path="app/data/fonts/PKMN RBYGSC.ttf",
                size=14
            )
            lbl = Label(f"x{qty}",
                        (300,90 + i * row_h),
                        font_path="app/data/fonts/PKMN RBYGSC.ttf",
                        size=12
                        )
            self._itemWidgets.append(btn)
            self._itemWidgets.append(lbl)

        cancel = Button("", (285, 335, 112, 48), bg=CancelImg, on_click=lambda: 'cancel',
                        font_path="app/data/fonts/PKMN RBYGSC.ttf", size=12, hover_bg=CancelSelectedImg)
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

        party = self.user.party
        if not party:
            return

        # --- Active slot (index 0) ---
        mon0 = party[0]
        activePkMn = Button(
            f"{mon0.nickname or mon0.name}",
            (3, 15, 150, 150),
            on_click=(lambda idx=0: idx),
            bg=partyslot0N,
            font_path="app/data/fonts/PKMN RBYGSC.ttf",
            size=12,
            hover_bg=partyslot0S
        )
        activePkMn.set_text(mon0.nickname or mon0.name, alignPos="midtop", container=activePkMn.rect, offset=30)
        activeMonHP = Label(f"{mon0.stats['HP']}/{mon0.max_hp}",
                            (55,115),font_path="app/data/fonts/PKMN RBYGSC.ttf",size=12)
        activeMonLv = Label(f"Lv {mon0.level_from_xp()}",
                            (75, 90), font_path=f"app/data/fonts/PKMN RBYGSC.ttf", size=14)
        self._selectPkMnWidgets.append(activePkMn)
        self._selectPkMnWidgets.append(activeMonHP)
        self._selectPkMnWidgets.append(activeMonLv)

        # --- Bench slots (indexes 1..5) ---
        x, y = 160, 25
        # row = 0..4 for spacing, idx = original party index 1..min(5, len-1)
        for row, idx in enumerate(range(1, min(6, len(party)))):
            mon = party[idx]
            y_row = y + row * 60

            btn = Button(
                f"{mon.nickname or mon.name}",
                (x, y_row, 235, 53),
                on_click=(lambda idx=idx: idx),  # return original party index (1..5)
                bg=selectImg,
                font_path="app/data/fonts/PKMN RBYGSC.ttf",
                size=12,
                hover_bg=selectedImg
            )
            btn.set_text(mon.nickname or mon.name, alignPos="midleft", container=btn.rect, margin=35)

            hpLbl = Label(
                f"{mon.stats['HP']}/{mon.max_hp}",
                (x + 145, y_row + 35),
                font_path="app/data/fonts/PKMN RBYGSC.ttf",
                size=12
            )
            lvLbl = Label(
                f"Lv {mon.level_from_xp()}",
                (x + 55, y_row + 35),
                font_path="app/data/fonts/PKMN RBYGSC.ttf",
                size=12
            )

            self._selectPkMnWidgets.extend([btn, hpLbl, lvLbl])

        # --- Cancel button ---
        cancel = Button(
            "",
            (285, 335, 112, 48),
            bg=CancelImg,
            on_click=lambda: "cancel",
            font_path="app/data/fonts/PKMN RBYGSC.ttf",
            size=12,
            hover_bg=CancelSelectedImg
        )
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
                font_path="app/data/fonts/PKMN RBYGSC.ttf",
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
