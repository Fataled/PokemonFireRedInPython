from pathlib import Path
from typing import Union, List

import pygame
from .widgets import Button, Label
from ..game.pokemon import Pokemon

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

CancelImg       = _load_scaled_by(_PNG_DIR / "CancelNotSelected.png", 2, alpha=True)
CancelImg.set_colorkey((0, 128, 0))

CancelSelectedImg = _load_scaled_by(_PNG_DIR / "CancelSelected.png", 2, alpha=True)
CancelSelectedImg.set_colorkey((0, 128, 0))

font = "app/data/fonts/PKMN RBYGSC.ttf"

class LearnNewMoveUI:
    def __init__(self, screen: pygame.Surface, mon: Pokemon):
        self.screen = screen
        self.mon = mon

        self._MoveWidgets = List[Union[Button, Label]]
        
    def _rebuild_MoveSelect_widgets(self) -> None:
        self._MoveWidgets.clear()
        if not self.mon:
            return

        self._MoveWidgets = []

        x, y = 160, 25
        for i, v in enumerate(self.mon.moves or []):
            if not v or not getattr(v, "move", None):
                continue
            btn = Button(
                f"{v.move.name} ({v.move.type}) ({v.move.base_power})",
                (x, y + i * 60, 235, 53),
                on_click=(lambda idx=i: idx+1) ,
                bg=None,
                font_path=font,
                size=12,
                hover_bg= None
                # return index on click
            )
            self._MoveWidgets.append(btn)
        cancel = Button("", (285, 335, 112, 48), bg=CancelImg, on_click=lambda: '0', font_path=font, size=12, hover_bg= CancelSelectedImg)
        self._MoveWidgets.append(cancel)

