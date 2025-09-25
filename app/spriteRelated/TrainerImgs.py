from __future__ import annotations

# === Trainer sheet slicer (FRLG-style, orange 64x64 tiles) ===
import os
from pathlib import Path
from typing import Optional, Tuple, List

import pygame
import numpy as np

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
# Tries both legacy and local paths; override via env TRAINER_SHEET_PATH if you like.
_DEFAULT_SHEET = (
    os.environ.get("TRAINER_SHEET_PATH")
    or (BASE_DIR / "../data/png_Files/Color Char.png").resolve()
)

ORANGE = (255, 127, 39)
TILE = 64


def _display_ready() -> bool:
    try:
        return pygame.display.get_init() and pygame.display.get_surface() is not None
    except Exception:
        return False


def _load_image_safe(path: Path | str) -> pygame.Surface:
    """Load an image and only convert with alpha if a display exists."""
    surf = pygame.image.load(str(path))
    if _display_ready():
        try:
            return surf.convert_alpha()
        except Exception:
            return surf.convert()
    return surf


class TrainerSheet:
    def __init__(self, path: Path | str = _DEFAULT_SHEET, tile: int = TILE,
                 orange: Tuple[int, int, int] = ORANGE, tol: int = 18):
        self.path = str(path)
        self.tile = tile
        self.orange = orange
        self.tol = tol
        self.sheet = _load_image_safe(self.path)
        self._front_rects, self._back_rects = self._scan_rects()
        self._use_front_when_back_missing = (len(self._back_rects) == 0)

    def _scan_rects(self) -> tuple[list[pygame.Rect], list[pygame.Rect]]:
        """Find 64x64 orange-backed tiles; split rows at the largest vertical gap."""
        arr = pygame.surfarray.array3d(self.sheet).transpose(1, 0, 2)  # (H,W,3)
        H, W, _ = arr.shape
        t = self.tile

        r0, g0, b0 = self.orange
        diff = np.abs(arr.astype(np.int16) - np.array([r0, g0, b0], dtype=np.int16))
        mask = (diff[:, :, 0] <= self.tol) & (diff[:, :, 1] <= self.tol) & (diff[:, :, 2] <= self.tol)

        rects: List[pygame.Rect] = []
        for y in range(0, H - t + 1):
            x = 0
            while x < W - t + 1:
                if not mask[y, x] or (x > 0 and mask[y, x - 1]) or (y > 0 and mask[y - 1, x]):
                    x += 1
                    continue
                xx = x
                while xx < W and mask[y, xx]:
                    xx += 1
                yy = y
                while yy < H and mask[yy, x]:
                    yy += 1
                if xx - x == t and yy - y == t:
                    rects.append(pygame.Rect(x, y, t, t))
                    x = xx
                else:
                    x += 1

        if not rects:
            return [], []

        row_ys = sorted({r.y for r in rects})
        rows = []
        for y in row_ys:
            rrow = [r for r in rects if r.y == y]
            rrow.sort(key=lambda R: R.x)
            rows.append((y, rrow))

        if len(rows) >= 2:
            gaps = [(rows[i + 1][0] - rows[i][0], i) for i in range(len(rows) - 1)]
            gaps.sort(reverse=True)
            _, i_split = gaps[0]
            cutoff_y = (rows[i_split][0] + rows[i_split + 1][0]) // 2
        else:
            cutoff_y = H + 1

        front_rows = [rrow for (y, rrow) in rows if y < cutoff_y]
        back_rows = [rrow for (y, rrow) in rows if y >= cutoff_y]

        front = [r for row in front_rows for r in row]
        back = [r for row in back_rows for r in row]
        return front, back

    def _grab(self, rect: pygame.Rect, scale_to: tuple[int, int] | None):
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        surf.blit(self.sheet, (0, 0), rect)
        if scale_to:
            surf = pygame.transform.scale(surf, scale_to)
        surf.set_colorkey(self.orange)
        return surf

    # --- public API ---
    def front(self, index: int, scale_to: tuple[int, int] | None = (160, 160)) -> pygame.Surface:
        if not self._front_rects:
            raise RuntimeError("No trainer fronts detected.")
        index = max(0, min(index, len(self._front_rects) - 1))
        return self._grab(self._front_rects[index], scale_to)

    def back(self, index: int, scale_to: tuple[int, int] | None = (160, 160)) -> pygame.Surface:
        if self._back_rects and 0 <= index < len(self._back_rects):
            return self._grab(self._back_rects[index], scale_to)
        if self._use_front_when_back_missing and self._front_rects:
            if 0 <= index < len(self._front_rects):
                return self._grab(self._front_rects[index], scale_to)
            return self._grab(self._front_rects[0], scale_to)
        if self._front_rects:
            return self._grab(self._front_rects[0], scale_to)
        raise RuntimeError("No trainer sprites detected at all.")

    def back_row(self, row_index: int, scale_to: tuple[int, int] = (160, 160)) -> list[pygame.Surface]:
        ys = sorted({r.y for r in self._back_rects})
        if not ys:
            return []
        y = ys[row_index % len(ys)]
        rects = sorted((r for r in self._back_rects if r.y == y), key=lambda r: r.x)
        return [self._grab(r, scale_to) for r in rects]

    def safe_red_back(self, scale_to: tuple[int, int] = (160, 160)) -> pygame.Surface:
        if self._back_rects:
            return self.back(0, scale_to)
        return self.front(0, scale_to)

    @property
    def count_front(self) -> int:
        return len(self._front_rects)

    @property
    def count_back(self) -> int:
        return len(self._back_rects)


# ---------------------------------------------------------------------------
# Lazy singleton accessor (avoids loading before display is ready)
# ---------------------------------------------------------------------------
_TRAINERS_SINGLETON: Optional[TrainerSheet] = None


def get_trainers(sheet_path: Path | str = _DEFAULT_SHEET) -> TrainerSheet:
    global _TRAINERS_SINGLETON
    if _TRAINERS_SINGLETON is None:
        _TRAINERS_SINGLETON = TrainerSheet(sheet_path)
    return _TRAINERS_SINGLETON


# Friendly indices (optional)
TRAINER_FRONT_IDX = {
    "player_red": 0,
    "player_leaf": 1,
    "rival_early": 2,
    "rival_late": 3,
    "rival_champion": 4,
    "regular_range": (5, 49),
    "gym_range": (49, 61),
    "elite_range": (61, 65),
    "rse_link_range": (65, 67),
}

TRAINER_BACK_IDX = {
    "red": 0,
    "leaf": 1,
    "old_man": 2,
    "primo": 3,
    "brendan": 4,
    "may_variants": [5, 6, 7, 8, 9],
}
