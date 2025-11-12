import pygame
from typing import Tuple, Optional, Union

# ==== Big-frame helpers for the ColorPkMn sheet ====
SHEET_PATH = "data/png_Files/sprites/ColorPkMn.png"
FRAME_W = FRAME_H = 65
BAR_H = 35
COLUMNS = 30  # sheet is 1950px wide → 1950/65 = 30

_SS_CACHE = None  # type: Optional["SpriteSheet"]
_SHEET_SURF = None  # lazy-loaded raw sheet (pre/post convert)

ScaleArg = Union[int, float, Tuple[int, int]]





class SpriteSheet:
    def __init__(self, image: pygame.Surface):
        # Do NOT call convert_alpha() here; the loader already handled it safely.
        if not isinstance(image, pygame.Surface):
            raise TypeError("SpriteSheet image must be a pygame.Surface")
        self.sheet = image
        self.w, self.h = self.sheet.get_size()

    @staticmethod
    def _ensure_sheet_loaded() -> pygame.Surface:
        """
        Load the spritesheet once. If a display is active, use convert_alpha
        (fast blits). Otherwise, return as-is (still has per-pixel alpha).
        :rtype: pygame.Surface
        """
        global _SHEET_SURF
        if _SHEET_SURF is None:
            surf = pygame.image.load(SHEET_PATH)
            if pygame.display.get_init() and pygame.display.get_surface():
                surf = surf.convert_alpha()
            _SHEET_SURF = surf
        return _SHEET_SURF

    @staticmethod
    def _scale_dims(w: int, h: int, scale: ScaleArg) -> Tuple[int, int]:
        if isinstance(scale, (int, float)):
            f = max(0.0, float(scale))
            return max(1, int(round(w * f))), max(1, int(round(h * f)))
        if isinstance(scale, (tuple, list)) and len(scale) == 2:
            W, H = int(scale[0]), int(scale[1])
            return max(1, W), max(1, H)
        return w, h

    def _blit_rect(self, x: int, y: int, w: int, h: int, scale: ScaleArg = 1) -> pygame.Surface:
        # Bounds guard (clear error instead of silent garbage)
        if x < 0 or y < 0 or x + w > self.w or y + h > self.h:
            raise IndexError(f"Blit rect out of range: ({x},{y},{w},{h}) on sheet ({self.w}x{self.h})")
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.blit(self.sheet, (0, 0), pygame.Rect(x, y, w, h))
        out_w, out_h = self._scale_dims(w, h, scale)
        if (out_w, out_h) != (w, h):
            # Nearest-neighbor; great for pixel art
            surf = pygame.transform.scale(surf, (out_w, out_h))
        return surf  # already RGBA; caller may convert_alpha() later if desired

    def get_big(self, big_col: int, big_row: int,
                frame_w: int = FRAME_W, frame_h: int = FRAME_H,
                columns: Optional[int] = None, bar_h: int = BAR_H, scale: ScaleArg = 1) -> pygame.Surface:
        """
        big_col/big_row index ONLY the 65x65 frames (bars are skipped).
        Each 'block' is BAR_H + 2*FRAME_H tall. big_row walks the big rows
        (0 = top big row of block 0, 1 = bottom big row of block 0, 2 = top of block 1, ...).
        """
        if columns is None:
            columns = self.w // frame_w
        if not (0 <= big_col < columns):
            raise IndexError(f"big_col out of range: {big_col} (columns={columns})")
        if frame_w <= 0 or frame_h <= 0:
            raise ValueError("frame dimensions must be positive")

        block_h = bar_h + 2 * frame_h          # 35 + 65 + 65 = 165
        block_row = big_row // 2               # which block vertically
        row_in_block = big_row % 2             # 0 (top big row) or 1 (bottom)

        sx = big_col * frame_w
        sy = block_row * block_h + bar_h + row_in_block * frame_h
        return self._blit_rect(sx, sy, frame_w, frame_h, scale=scale)

    def get_big_by_index(self, index: int,
                         frame_w: int = FRAME_W, frame_h: int = FRAME_H,
                         columns: Optional[int] = None, bar_h: int = BAR_H, scale: ScaleArg = 1) -> pygame.Surface:
        """Flat index over big frames (row-major over big rows)."""
        if columns is None:
            columns = self.w // frame_w
        if index < 0:
            raise IndexError(f"index must be >= 0 (got {index})")
        big_col = index % columns
        big_row = index // columns
        return self.get_big(big_col, big_row, frame_w, frame_h, columns, bar_h, scale)


# ---- cached sheet accessor ----
def _get_ss() -> SpriteSheet:
    global _SS_CACHE
    if _SS_CACHE is None:
        _SS_CACHE = SpriteSheet()._ensure_sheet_loaded()
    return _SS_CACHE


# ---- dex → frame mapping helpers ----
def _front_coords_for_dex(dex: int) -> tuple[int, int]:
    """
    dex is 1-based (Bulbasaur=1). Returns (big_col, big_row) for FRONT.
    Assumes each species occupies two big rows under a bar: [front, back].
    """
    if dex <= 0:
        raise ValueError(f"dex must be >= 1 (got {dex})")
    idx0 = dex - 1
    col = idx0 % COLUMNS
    big_row = (idx0 // COLUMNS) * 2  # front row; back row is +1
    return col, big_row

def _back_coords_for_dex(dex: int) -> tuple[int, int]:
    col, big_row_front = _front_coords_for_dex(dex)
    return col, big_row_front + 1


# ---- public helpers ----
def PkMnFrame(index: int,
              scale_to: Optional[Tuple[int, int]] = (180, 180),
              sheet_path: Optional[str] = None,
              use_colorkey: bool = False,
              colorkey: Tuple[int, int, int] = (200, 200, 168)) -> pygame.Surface:
    """
    Returns a 65x65 big frame scaled to `scale_to` from the provided sheet,
    skipping the 35px name bars. Index walks left→right, top→bottom across
    ONLY the big frames.

    - If sheet_path is provided, it loads that path (once), else uses SHEET_PATH.
    - If use_colorkey is True, set the provided colorkey on the returned surface.
    """
    global _SHEET_SURF, _SS_CACHE
    if sheet_path and sheet_path != SHEET_PATH:
        # switch cache to another sheet path (rare)
        # reload only once for the new path
        # NOTE: if you need multiple sheets simultaneously, expand this to a dict cache keyed by path.
        _SHEET_SURF = None
        _SS_CACHE = None
        # override and load
        surf = pygame.image.load(sheet_path)
        if pygame.display.get_init() and pygame.display.get_surface():
            surf = surf.convert_alpha()
        _SHEET_SURF = surf
        _SS_CACHE = SpriteSheet(_SHEET_SURF)

    ss = _get_ss()
    img65 = ss.get_big_by_index(index, frame_w=FRAME_W, frame_h=FRAME_H, bar_h=BAR_H)

    if scale_to:
        img65 = pygame.transform.scale(img65, scale_to)
    if use_colorkey:
        img65.set_colorkey(colorkey)
    return img65


def PkMnFrontByDex(dex: int,
                   scale_to: Optional[Tuple[int, int]] = (180, 180),
                   use_colorkey: bool = True,
                   colorkey: Tuple[int, int, int] = (200, 200, 168)) -> pygame.Surface:
    ss = _get_ss()
    col, row = _front_coords_for_dex(dex)
    surf = ss.get_big(col, row, frame_w=FRAME_W, frame_h=FRAME_H, bar_h=BAR_H)
    if scale_to:
        surf = pygame.transform.scale(surf, scale_to)
    if use_colorkey:
        surf.set_colorkey(colorkey)
    return surf


def PkMnBackByDex(dex: int,
                  scale_to: Optional[Tuple[int, int]] = (180, 180),
                  use_colorkey: bool = True,
                  colorkey: Tuple[int, int, int] = (200, 200, 168)) -> pygame.Surface:
    ss = _get_ss()
    col, row = _back_coords_for_dex(dex)
    surf = ss.get_big(col, row, frame_w=FRAME_W, frame_h=FRAME_H, bar_h=BAR_H)
    if scale_to:
        surf = pygame.transform.scale(surf, scale_to)
    if use_colorkey:
        surf.set_colorkey(colorkey)
    return surf
# ==== end helpers ====
