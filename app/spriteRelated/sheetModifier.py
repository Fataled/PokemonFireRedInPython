# sprite_sheet_helpers.py
import pygame
from typing import Tuple, Union

Number = Union[int, float]
ScaleArg = Union[Number, Tuple[int, int]]

class SpriteSheetModifier:
    """
    Robust spritesheet slicer.

    image   : pygame.Surface (may have per-pixel alpha and/or colorkey)
    tile_w/h: tile size in source sheet
    margin  : pixels before first tile (x/y)
    gap     : pixels between tiles (x/y)
    """
    def __init__(self, image: pygame.Surface, tile_w: int, tile_h: float,
                 margin_x: int = 0, margin_y: int = 0, gap_x: int = 0, gap_y: int = 0):
        if not isinstance(image, pygame.Surface):
            raise TypeError("image must be a pygame.Surface")

        self.image = image
        self.tw, self.th = int(tile_w), int(tile_h)
        self.mx, self.my = int(margin_x), int(margin_y)
        self.gx, self.gy = int(gap_x), int(gap_y)

        sheet_w, sheet_h = image.get_size()

        def cells(total: int, margin: int, size: int, gap: int) -> int:
            usable = total - margin
            if usable <= 0 or size <= 0:
                return 0
            # number of tiles that fit: 1 + floor((usable - size) / (size + gap))
            n = 1 + max(0, (usable - size)) // (size + gap if (size + gap) > 0 else size)
            return max(0, n)

        self.cols = cells(sheet_w, self.mx, self.tw, self.gx)
        self.rows = cells(sheet_h, self.my, self.th, self.gy)

    # ---------- helpers ----------
    @staticmethod
    def _scale_size(src_w: int, src_h: int, scale: ScaleArg) -> Tuple[int, int]:
        """
        scale can be:
          - number (int/float): uniform factor
          - (w, h): absolute output size
        """
        if isinstance(scale, (int, float)):
            fx = fy = float(scale)
            return max(1, int(round(src_w * fx))), max(1, int(round(src_h * fy)))
        if isinstance(scale, (tuple, list)) and len(scale) == 2:
            w, h = int(scale[0]), int(scale[1])
            return max(1, w), max(1, h)
        # default: no scale
        return src_w, src_h

    def _slice_rect(self, col: int, row: int) -> pygame.Rect:
        if not (0 <= col < self.cols) or not (0 <= row < self.rows):
            raise IndexError(f"tile out of range: col={col}, row={row}, cols={self.cols}, rows={self.rows}")
        x = self.mx + col * (self.tw + self.gx)
        y = self.my + row * (self.th + self.gy)
        return pygame.Rect(x, y, self.tw, self.th)

    # ---------- API ----------
    def get_rc(self, col: int, row: int, scale: ScaleArg = 1) -> pygame.Surface:
        """
        Extract a frame at (col,row). Returns a new Surface with per-pixel alpha.
        - scale: number factor or (w,h) target size (nearest-neighbor).
        """
        src_rect = self._slice_rect(col, row)

        # Make an RGBA target and blit the slice; colorkey on source is respected by blit.
        frame = pygame.Surface((self.tw, self.th), flags=pygame.SRCALPHA)
        frame.blit(self.image, (0, 0), src_rect)

        # Scale if requested (nearest neighbor)
        out_w, out_h = self._scale_size(self.tw, self.th, scale)
        if (out_w, out_h) != (self.tw, self.th):
            frame = pygame.transform.scale(frame, (out_w, out_h))

        # Avoid convert_alpha() here: it requires a display mode set; callers can convert later.
        return frame

    def slice_row(self, row: int, count: int | None = None, scale: ScaleArg = 1, start_col: int = 0) -> list[pygame.Surface]:
        if not (0 <= row < self.rows):
            raise IndexError(f"row out of range: {row} (rows={self.rows})")
        max_count = max(0, self.cols - start_col)
        n = max_count if count is None else min(count, max_count)
        return [self.get_rc(c, row, scale=scale) for c in range(start_col, start_col + n)]

    def slice_grid(self, rows: int | None = None, cols: int | None = None, scale: ScaleArg = 1) -> list[list[pygame.Surface]]:
        """
        Slice a full grid (up to given rows/cols). Useful for preloading animations.
        """
        rmax = self.rows if rows is None else min(rows, self.rows)
        cmax = self.cols if cols is None else min(cols, self.cols)
        return [[self.get_rc(c, r, scale=scale) for c in range(cmax)] for r in range(rmax)]
