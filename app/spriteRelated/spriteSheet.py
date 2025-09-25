import pygame

# ==== Big-frame helpers for the ColorPkMn sheet ====
SHEET_PATH = "app/data/png_Files/ColorPkMn.png"
FRAME_W = FRAME_H = 65
BAR_H = 35
COLUMNS = 30  # sheet is 1950px wide → 1950/65 = 30

_SS_CACHE = None

# ---- SpriteSheet ----
class SpriteSheet:
    def __init__(self, image: pygame.Surface):
        self.sheet = image.convert_alpha()
        self.w = self.sheet.get_width()
        self.h = self.sheet.get_height()

    def _blit_rect(self, x, y, w, h, scale=1):
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.blit(self.sheet, (0, 0), pygame.Rect(x, y, w, h))
        if scale != 1:
            surf = pygame.transform.scale(surf, (int(w*scale), int(h*scale)))
        return surf

    def get_big(self, big_col, big_row, frame_w=65, frame_h=65,
                columns=None, bar_h=35, scale=1):
        """
        big_col/big_row index ONLY the 65x65 frames (bars are skipped).
        big_row counts across all 'big-only' rows, top to bottom.

        - frame_w, frame_h: size of big tiles (65x65 for this sheet)
        - bar_h: height of the grey name bar (35)
        - columns: number of 65px columns (defaults to sheet_w // 65)
        """
        if columns is None:
            columns = self.w // frame_w

        block_h = bar_h + 2 * frame_h          # 35 + 65 + 65 = 165
        block_row = big_row // 2               # which block vertically
        row_in_block = big_row % 2             # 0 (top big row) or 1 (bottom)

        sx = big_col * frame_w
        sy = block_row * block_h + bar_h + row_in_block * frame_h
        return self._blit_rect(sx, sy, frame_w, frame_h, scale=scale)

    def get_big_by_index(self, index, frame_w=65, frame_h=65,
                         columns=None, bar_h=35, scale=1):
        """Flat index over big frames (row-major over big rows)."""
        if columns is None:
            columns = self.w // frame_w
        big_col = index % columns
        big_row = index // columns
        return self.get_big(big_col, big_row, frame_w, frame_h, columns, bar_h, scale)

# ---- Convenience wrapper for your usage ----
def PkMnFrame(index: int, scale_to=(180, 180), sheet_path="png_Files/ColorPkMn.png"):
    """
    Returns a 65x65 big frame scaled to `scale_to` from the provided sheet,
    skipping the 35px name bars. Index walks left→right, top→bottom across
    ONLY the big frames.
    """
    sheet_img = pygame.image.load(sheet_path).convert_alpha()
    ss = SpriteSheet(sheet_img)

    # grab the big frame by flat index
    img65 = ss.get_big_by_index(index, frame_w=65, frame_h=65, bar_h=35)

    # final scale (keep alpha; no colorkey needed unless you want one)
    if scale_to:
        img65 = pygame.transform.scale(img65, scale_to)

    return img65

def _get_ss() -> SpriteSheet:
    global _SS_CACHE
    if _SS_CACHE is None:
        img = pygame.image.load(SHEET_PATH)
        # convert_alpha only if a display surface exists
        if pygame.display.get_init() and pygame.display.get_surface():
            img = img.convert_alpha()
        _SS_CACHE = SpriteSheet(img)
    return _SS_CACHE

def _front_coords_for_dex(dex: int) -> tuple[int,int]:
    """dex is 1-based (Bulbasaur=1). Returns (big_col, big_row) for FRONT."""
    idx0 = dex - 1
    col = idx0 % COLUMNS
    big_row = (idx0 // COLUMNS) * 2  # each block has 2 big rows under the bar
    return col, big_row

def _back_coords_for_dex(dex: int) -> tuple[int,int]:
    col, big_row_front = _front_coords_for_dex(dex)
    return col, big_row_front + 1

def PkMnFrontByDex(dex: int, scale_to: tuple[int,int] | None = (180,180)) -> pygame.Surface:
    ss = _get_ss()
    col, row = _front_coords_for_dex(dex)
    surf = ss.get_big(col, row, frame_w=FRAME_W, frame_h=FRAME_H, bar_h=BAR_H)
    if scale_to:
        surf = pygame.transform.scale(surf, scale_to)
    surf.set_colorkey((200,200,168))
    return surf

def PkMnBackByDex(dex: int, scale_to: tuple[int,int] | None = (180,180)) -> pygame.Surface:
    ss = _get_ss()
    col, row = _back_coords_for_dex(dex)
    surf = ss.get_big(col, row, frame_w=FRAME_W, frame_h=FRAME_H, bar_h=BAR_H)
    if scale_to:
        surf = pygame.transform.scale(surf, scale_to)
    surf.set_colorkey((200, 200, 168))
    return surf
# ==== end helpers ====

