# make_collision_layer_csv_only_teal.py
# Walkable = teal floor only (1). Everything else (walls, rails, etc.) = 0.

import colorsys
import csv
from pathlib import Path

import numpy as np
from PIL import Image

# --- config ---
MAP_PATH = Path("data/png_Files/overworld/PewterCityGym.png")  # <-- set yours
map_name = "PewterCityGym"
TILE = 16
OUT_BASENAME = f"walkable_{map_name}_int"

# HSV helpers (Hue in 0..1)
def rgb_to_hsv01(r, g, b):
    return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)

# Teal band (≈ 170–205°). Tweak if needed.
H_TEAL_MIN, H_TEAL_MAX = 0.47, 0.57   # ~[170°, 205°]
S_TEAL_MIN = 0.25                      # teal should be reasonably saturated
V_TEAL_MIN = 0.35                      # not too dark

# White rails detector: very low saturation + very high value
WHITE_S_MAX, WHITE_V_MIN = 0.08, 0.90

# Minimal saturation to consider a pixel “colored”
COLOR_S_MIN = 0.12

# Center patch sample size (odd numbers best)
PATCH_HALF = 3  # 3 → 6x6 sample (cropped around center)

def tile_is_teal(tile_img) -> bool:
    """
    Returns True (1) if the tile's colored center pixels are predominantly teal.
    Otherwise False (0). Walls/others fall to 0 by default.
    """
    w, h = tile_img.size
    x0 = max(0, w//2 - PATCH_HALF)
    y0 = max(0, h//2 - PATCH_HALF)
    x1 = min(w, x0 + 2*PATCH_HALF)
    y1 = min(h, y0 + 2*PATCH_HALF)

    patch = tile_img.crop((x0, y0, x1, y1)).convert("RGB")
    arr = np.array(patch, dtype=np.uint8).reshape(-1, 3)

    hsv = np.array([rgb_to_hsv01(*px) for px in arr], dtype=float)
    h_arr, s_arr, v_arr = hsv[:, 0], hsv[:, 1], hsv[:, 2]

    # (1) White rails → hard block
    if (s_arr <= WHITE_S_MAX).mean() > 0.6 and (v_arr >= WHITE_V_MIN).mean() > 0.6:
        return False

    # (2) Colored pixels only
    color_mask = s_arr >= COLOR_S_MIN
    if color_mask.mean() < 0.30:
        return False

    h_col = h_arr[color_mask]
    s_col = s_arr[color_mask]
    v_col = v_arr[color_mask]

    # (3) Teal majority among colored pixels
    is_teal = (
        ((h_col >= H_TEAL_MIN) & (h_col <= H_TEAL_MAX) &
         (s_col >= S_TEAL_MIN) & (v_col >= V_TEAL_MIN))
        .mean() > 0.5
    )
    return bool(is_teal)

# --- load & grid ---
if not MAP_PATH.exists():
    raise FileNotFoundError(f"Image not found: {MAP_PATH}")

img = Image.open(MAP_PATH).convert("RGBA")
W, H = img.size
cols, rows = W // TILE, H // TILE

grid = []
for ty in range(rows):
    row = []
    for tx in range(cols):
        tile = img.crop((tx*TILE, ty*TILE, (tx+1)*TILE, (ty+1)*TILE))
        row.append(1 if tile_is_teal(tile) else 0)
    grid.append(row)

# --- write CSVs ---
csv_path = Path(f"{OUT_BASENAME}.csv")
with csv_path.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(grid)
print("Wrote", csv_path)

out_int = Path(f"{OUT_BASENAME}_int.csv")
with out_int.open("w", newline="") as g:
    w = csv.writer(g)
    for r in grid:
        w.writerow(r)
print("Wrote", out_int)
