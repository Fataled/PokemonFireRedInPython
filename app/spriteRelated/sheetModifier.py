# sprite_sheet_helpers.py (no bump version)
import pygame

class SpriteSheetModifier:
    def __init__(self, image, tile_w, tile_h, margin_x=0, margin_y=0, gap_x=0, gap_y=0):
        self.image = image               # image should already have set_colorkey(...)
        self.tw, self.th = tile_w, tile_h
        self.mx, self.my = margin_x, margin_y
        self.gx, self.gy = gap_x, gap_y
        sheet_w, _ = image.get_size()
        self.cols = max(1, (sheet_w - self.mx + self.gx) // (self.tw + self.gx))

    def get_rc(self, col, row, scale=1):
        x = self.mx + col * (self.tw + self.gx)
        y = self.my + row * (self.th + self.gy)

        # slice onto an alpha surface so colorkeyed pixels don't copy over
        frame = pygame.Surface((self.tw, self.th), pygame.SRCALPHA)
        frame.blit(self.image, (0, 0), pygame.Rect(x, y, self.tw, self.th))

        if scale != 1:
            frame = pygame.transform.scale(frame, (self.tw * scale, self.th * scale))  # nearest-neighbor
        return frame.convert_alpha()

    def slice_row(self, row, count=None, scale=1, start_col=0):
        n = (self.cols - start_col) if count is None else count
        return [self.get_rc(c, row, scale=scale) for c in range(start_col, start_col + n)]
