# make_collision_layer_csv_only.py
# Generates ONLY CSVs. Classifies tiles via HSV sampling of the center patch.
# Rule: green/beige = 1 (walkable), everything else = 0. White rails forced to 0.

import colorsys
import csv
from pathlib import Path

import numpy as np
from PIL import Image

# --- config ---
MAP_PATH = Path("/home/brume/PycharmProjects/PyGame/app/data/png_Files/Route01Color.png")  # your absolute path
map_name = "Route01Color"
TILE = 16
OUT_BASENAME = f"walkable_{map_name}"

# Hue bands (0..1)
# Greens you want walkable
H_GREEN_MIN, H_GREEN_MAX = 0.26, 0.42
# Beige/tan you want walkable (paths/ground)
H_BEIGE_MIN, H_BEIGE_MAX = 0.09, 0.20

# White rails detector: very low saturation + very high value
WHITE_S_MAX, WHITE_V_MIN = 0.08, 0.90

# Minimal saturation to count as “colored” (filters near-white noise)
COLOR_S_MIN = 0.15

# Center patch sample size (odd numbers best)
PATCH_HALF = 3  # 3 → 6x6 sample; use 2 for 4x4 like original, or 4 for 8x8


def rgb_to_hsv01(r, g, b):
    return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)


def tile_is_path(tile_img) -> bool:
    """
    Returns True (1) if tile should be walkable:
      - majority colored pixels are green OR beige/tan
    Returns False (0) if:
      - white rails (low S, high V), or
      - not predominantly green/beige
    """
    w, h = tile_img.size
    x0 = max(0, w//2 - PATCH_HALF)
    y0 = max(0, h//2 - PATCH_HALF)
    x1 = min(w, x0 + 2*PATCH_HALF)   # 6x6 if PATCH_HALF=3
    y1 = min(h, y0 + 2*PATCH_HALF)

    patch = (tile_img
             .crop((x0, y0, x1, y1))
             .convert("RGB"))
    arr = np.array(patch, dtype=np.uint8).reshape(-1, 3)

    hsv = np.array([rgb_to_hsv01(*px) for px in arr], dtype=float)
    h_arr, s_arr, v_arr = hsv[:, 0], hsv[:, 1], hsv[:, 2]

    # (1) White rails → block (strong signal)
    if (s_arr <= WHITE_S_MAX).mean() > 0.6 and (v_arr >= WHITE_V_MIN).mean() > 0.6:
        return False

    # (2) Focus on colored pixels only
    color_mask = s_arr >= COLOR_S_MIN
    if color_mask.mean() < 0.30:
        # mostly near-white → probably rails/edge → block
        return False

    h_col = h_arr[color_mask]

    # (3) Green or beige majority among colored pixels → walkable
    is_green = ((h_col >= H_GREEN_MIN) & (h_col <= H_GREEN_MAX)).mean() > 0.5
    is_beige = ((h_col >= H_BEIGE_MIN) & (h_col <= H_BEIGE_MAX)).mean() > 0.5

    return bool(is_green or is_beige)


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
        row.append(1 if tile_is_path(tile) else 0)
    grid.append(row)

# --- write CSVs ---
csv_path = Path(f"{OUT_BASENAME}.csv")
with csv_path.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(grid)
print("Wrote", csv_path)

# *_int.csv (kept for compatibility with your loader; values are already ints 0/1)
out_int = Path(f"{OUT_BASENAME}_int.csv")
with out_int.open("w", newline="") as g:
    w = csv.writer(g)
    for r in grid:
        w.writerow(r)
print("Wrote", out_int)
