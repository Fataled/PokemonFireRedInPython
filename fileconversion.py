# make_collision_layer.py made with lots of AI help
import colorsys
import csv
import xml.etree.ElementTree as Et
from pathlib import Path

import numpy as np
from PIL import Image

# --- config ---
MAP_PATH   = "png_Files/Oak's Lab.png"
map_name = "Oak's Lab"# your map image
TILE       = 16             # tile size in px
OUT_BASENAME = f"walkable_{map_name}"   # outputs: walkable.csv/.tmx/.tsx/.png

# Path detector (tweak these two thresholds if needed)
H_MIN, H_MAX = 0.60, 0.74   # narrow band around ~0.667
SAT_MAX      = 0.06         # very low saturation
VAL_MIN      = 0.93         # very bright tiles only


# Pallet : H_MIN, H_MAX = 0.38, 0.46; SAT_MAX = 0.35; VAL_MIN = 0.88
# Pewter : HMIN, H_MAX = 0.0, 1.0 SAT_MAX = 0.16 VAL_MIN = 0.82
# Route01: H_MIN, H_MAX = 0.0, 1.0 SAT_MAX = 0.18 VAL_MIN = 0.89
# how bright (paths are usually bright)

 # your tile size

def rgb_to_hsv01(r, g, b):
    return colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)

def tile_is_path(tile_img):
    # sample a 4x4 patch around tile center
    w, h = tile_img.size
    x0, y0 = w//2 - 2, h//2 - 2
    patch = np.array(tile_img.crop((x0, y0, x0+4, y0+4)).convert("RGB")).reshape(-1, 3)
    hsv = np.array([rgb_to_hsv01(*px) for px in patch])
    h, s, v = hsv[:,0], hsv[:,1], hsv[:,2]
    return (h >= H_MIN).mean() > 0.5 and (h <= H_MAX).mean() > 0.5 and s.mean() <= SAT_MAX and v.mean() >= VAL_MIN

# --- load & grid ---
img = Image.open(MAP_PATH).convert("RGBA")
W,H = img.size
cols, rows = W//TILE, H//TILE

grid = []
for ty in range(rows):
    row = []
    for tx in range(cols):
        tile = img.crop((tx*TILE, ty*TILE, (tx+1)*TILE, (ty+1)*TILE))
        row.append(tile_is_path(tile))
    grid.append(row)

# --- write CSV (row-major) ---
csv_path = Path(f"{OUT_BASENAME}.csv")
with csv_path.open("w", newline="") as f:
    writer = csv.writer(f)
    for r in grid:
        writer.writerow(r)

# --- make a tiny tileset image (tile id 1 = walkable)
from PIL import ImageDraw
ts_img = Image.new("RGBA", (TILE, TILE), (0,0,0,0))
draw = ImageDraw.Draw(ts_img)
draw.rectangle([0,0,TILE-1,TILE-1], outline=(0,255,0,255))  # green outline box
ts_img_path = Path(f"{OUT_BASENAME}_tile.png")
ts_img.save(ts_img_path)

# --- TSX tileset (1 tile)
tsx = Et.Element("tileset", version="1.10", tiledversion="1.10.2",
                 name=f"{OUT_BASENAME}", tilewidth=str(TILE), tileheight=str(TILE), tilecount="1", columns="1")
Et.SubElement(tsx, "image", source=str(ts_img_path), width=str(TILE), height=str(TILE))
Et.ElementTree(tsx).write(f"{OUT_BASENAME}.tsx", encoding="utf-8", xml_declaration=True)

# --- TMX map with CSV layer referencing the tileset (gid 0/1)
tmx = Et.Element("map", version="1.10", tiledversion="1.10.2",
                 orientation="orthogonal", renderorder="right-down",
                 width=str(cols), height=str(rows), tilewidth=str(TILE), tileheight=str(TILE))
Et.SubElement(tmx, "tileset", firstgid="1", source=f"{OUT_BASENAME}.tsx")
layer = Et.SubElement(tmx, "layer", name="walkable", width=str(cols), height=str(rows))
data = Et.SubElement(layer, "data", encoding="csv")
# flatten CSV into TMX data
flat = []
for r in grid:
    flat.extend(r)  # 0 or 1
data.text = ",".join(str(v) for v in flat)
Et.ElementTree(tmx).write(f"{OUT_BASENAME}.tmx", encoding="utf-8", xml_declaration=True)

print(f"Done:\n - {csv_path}\n - {OUT_BASENAME}.tsx\n - {OUT_BASENAME}_tile.png\n - {OUT_BASENAME}.tmx")

inp = f"{OUT_BASENAME}.csv"
out = f"{OUT_BASENAME}_int.csv"

def to01(s: str) -> str:
    t = s.strip().lower()
    return "1" if t in ("1","true","t","yes","y") else "0"

with open(inp, newline="") as f, open(out, "w", newline="") as g:
    w = csv.writer(g)
    for row in csv.reader(f):
        if row:
            w.writerow([to01(x) for x in row])

print("Wrote", out)