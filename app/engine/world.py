from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Optional

import pygame

from app.game import roster as bnk, pokemon as pkmn
from app.spriteRelated.sheetModifier import SpriteSheetModifier
from app.tools.characterCreator import Character, ALL_CHARACTERS
from app.tools.characterCreator import build_anim_surfs

# =============================================================================
# Paths & constants
# =============================================================================
DATA_DIR = Path("data").resolve()
PNG_DIR = DATA_DIR / "png_Files"
CSV_DIR = DATA_DIR / "csv_Files"
OW_DIR = PNG_DIR/ "overworld"
BATTLE_DIR = PNG_DIR / "battle"

# Logical map ids (keep your strings if other code relies on them)
MAP_IDS = [
    "PalletTown",     # 0
    "Route01",        # 1
    "ViridianCity",   # 2
    "OakLab",         # 3
    "HomeF1",         # 4 (Your House F1)
    "HomeF2",         # 5 (Your House F2)
    "PokeCentre",     # 6
    "Route02",        # 7
    'Route02Gate',    # 8
    "ViridianForest", # 9
    "PewterCity",     # 10
    "PewterCityGym"   # 11
]

# (Image) Backgrounds by index matching MAP_IDS
MAP_FILES = [
    OW_DIR / "PalletTownAlone.png",
    OW_DIR / "Route01Color.png",
    OW_DIR / "ViridianCity.png",
    OW_DIR / "Oak's Lab.png",
    OW_DIR / "YourHouseF1.png",
    OW_DIR / "YourHouseF2.png",
    OW_DIR / "PokeCentre.png",
    OW_DIR / "Route02.png",
    OW_DIR / "Route02Gate.png",
    OW_DIR / "ViridianForest.png",
    OW_DIR / "PewterCityAlone.png",
    OW_DIR / "PewterCityGym.png",
]

# Battle backdrops (scaled to 400x400 later)
BATTLE_FILES = [
    BATTLE_DIR / "BattleBGEveryStage.png",
    BATTLE_DIR / "BattleBGMAIN.png",
    BATTLE_DIR / "PokemonSelectMenu.png",
    BATTLE_DIR / "BattleBGBAG.png",
    BATTLE_DIR / "BattleBGMove.png",
]

# Walkability CSVs matching MAP_IDS
CSV_FILES = [
    CSV_DIR / "walkable_Pallet_Town_int.csv",
    CSV_DIR / "walkable_Route01_int.csv",
    CSV_DIR / "walkable_ViridianCity_int.csv",
    CSV_DIR / "walkable_Oak's Lab_int.csv",
    CSV_DIR / "walkable_Your HouseF1_int.csv",
    CSV_DIR / "walkable_Your HouseF2_int.csv",
    CSV_DIR / "walkable_PokeCentre_int.csv",
    CSV_DIR / "walkable_Route02_int.csv",
    CSV_DIR / "walkable_Route02Gate_int.csv",
    CSV_DIR / "walkable_ViridianForest_int.csv",
    CSV_DIR / "walkable_PewterCity_int.csv",
    CSV_DIR / "walkable_PewterCityGym_int.csv"
]

# Tiles considered walkable/triggerable under the player's feet
WALK_OK_VALUES = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25}
TILE = 16

# Wild encounter table (simple placeholder)
ROUTE01_WILDS = ("Pidgey", "Rattata")
VIRIDIANFOREST_WILDS = ('Caterpie', 'Metapod', 'Weedle', 'Kakuna', 'Pikachu' )
ROUTE02_WILDS = ("Pidgey", "Rattata", "Caterpie", "Weedle")
ENCOUNTER_TILE = 10
ENCOUNTER_RATE_256 = 25  # out of 256

# Camera
useCamera = True
camera = pygame.Vector2(0, 0)
zoom = 2

# Animation ranges (inclusive)
Animations = {
    "down": (0, 2),
    "up": (3, 5),
    "left": (6, 8),
    "right": (9, 11),
}


# =============================================================================
# Globals initialized after display is ready
# =============================================================================
BG: Optional[pygame.Surface] = None
prevMap: Optional[pygame.Surface] = None
MAPS_SURFACES: list[pygame.Surface] = []
BATTLE_SURFACES: list[pygame.Surface] = []
walkable: list[list[int]] = []
WORLD_W = WORLD_H = 0
world_Rect = pygame.Rect(0, 0, 0, 0)
Map_Link = {}

# State
gameState = "overworld"
currMap = MAP_IDS[0]
track = currMap
paused = False
# Cooldowns
PORTAL_COOLDOWN_MS = 1000
BATTLE_COOLDOWN_MS = 10_000
WILD_COOLDOWN_MS = 10_000
last_portal_time = 0
last_battle_at = -10_000
last_wild_at = -10_000

clock = pygame.time.Clock()

# Value → (map_index, spawn_xy)
PORTAL_MAP = {
    2: (1, (195, 562)),       # to Route01
    3: (3, (95, 170)),        # to OakLab
    4: (5, (385, 40)),        # to HomeF2
    5: (2, (365, 600)),       # to ViridianCity
    6: (0, (240, 215)),       # back to PalletTown
    7: (4, (100, 100)),       # to HomeF1
    8: (0, (102, 130)),       # back to PalletTown (alt)
    9: (4, (300, 30)),        # to HomeF1 (alt)
    11: (6,(122,121)),        # To PokeCentre
    12: (2,(424, 451)),       # ViridianCity
    13: (7,(170,1244)),       # Route02
    14: (8,(119,141)),        # Route02Gate
    15: (7,(94,850)),         # Back to Route02
    16: (2,(334, 39)),        # Route02 - ViridianCity
    17: (9, (471, 962)),      # Gate - ViridianForest
    18: (10,(360,590)),       # Viridian Forest - Pewter
    19: (9, (92, 168)),       # Pewter - Viridian Forest
    20: (1, (190, 32)),
    21: (11, (280, 320)),
    22: (10, (247, 275))
}

MapToRoute ={
    "Route01": ROUTE01_WILDS,
    "Route02": ROUTE02_WILDS,
    "ViridianForest": VIRIDIANFOREST_WILDS,
}

# =============================================================================
# Helpers
# =============================================================================
def _display_ready() -> bool:
    return pygame.display.get_init() and pygame.display.get_surface() is not None


def fit_surface(surf: pygame.Surface, w: int, h: int) -> pygame.Surface:
    return pygame.transform.scale(surf, (w, h))

def pauseGame(gs):
    global paused
    overlay = pygame.Surface(gs.screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 250))
    gs.screen.blit(overlay, (0, 0))


def camera_rect_centered_on(center, world_rect, screen_w, screen_h, zoom):
    """Helps center the camera on the screen."""
    vw_nom = int(screen_w / zoom)
    vh_nom = int(screen_h / zoom)
    vw = min(vw_nom, world_rect.w)
    vh = min(vh_nom, world_rect.h)
    cam = pygame.Rect(0, 0, vw, vh)
    cam.center = center
    cam.clamp_ip(world_rect)
    return cam


def load_collision_csv(path: Path):
    """The name..."""
    with open(path) as f:
        grid = [[int(x) for x in row] for row in csv.reader(f)]
    rows, cols = len(grid), len(grid[0])
    world_w, world_h = cols * TILE, rows * TILE
    return grid, world_w, world_h


def feet_tiles_ok(rect: pygame.Rect) -> bool:
    """Checks whether the tile you want to walk onto is allowed"""
    foot_y = rect.bottom - 2
    xs = (rect.left + 3, rect.centerx, rect.right - 3)
    rows, cols = len(walkable), len(walkable[0])
    for x in xs:
        tx, ty = x // TILE, foot_y // TILE
        if not (0 <= tx < cols and 0 <= ty < rows):
            return False
        if walkable[ty][tx] not in WALK_OK_VALUES:
            return False
    return True

# =============================================================================
# Sprite sheet helpers
# =============================================================================

def row_frames(i: int):
    """uses sheet_img to get sprites then animate them by drawing different frames"""
    TILE_W, TILE_H = 17, 25 + 0.02 * i
    SCALE = 1
    sheet_img = pygame.image.load(str(PNG_DIR / "sprites/ColorPlayableandUnplayable.png"))
    sheet_img.set_colorkey((255, 127, 39))
    sheet = SpriteSheetModifier(sheet_img, tile_w=TILE_W, tile_h=TILE_H)
    return sheet.slice_row(row=i, start_col=0, count=None, scale=SCALE)


# =============================================================================
# Init after display
# =============================================================================

def init_after_display():
    """Must be called after pygame display is set. Loads & converts big surfaces."""
    global BG, prevMap, WORLD_W, WORLD_H, world_Rect
    global MAPS_SURFACES, BATTLE_SURFACES, walkable, Map_Link

    assert _display_ready(), "Call init_after_display() after setting the display mode."

    # Load/convert maps
    MAPS_SURFACES = [pygame.image.load(str(p)).convert() for p in MAP_FILES]
    BATTLE_SURFACES = [fit_surface(pygame.image.load(str(p)).convert(), 400, 400) for p in BATTLE_FILES]

    # MapID to map
    Map_Link = {
        "PalletTown": MAPS_SURFACES[0],
        "Route01": MAPS_SURFACES[1],
        "ViridianCity": MAPS_SURFACES[2],
        "OakLab": MAPS_SURFACES[3],
        "HomeF1": MAPS_SURFACES[4],
        "HomeF2": MAPS_SURFACES[5],
        "PokeCentre": MAPS_SURFACES[6],
        "Route02": MAPS_SURFACES[7],
        "Route02Gate": MAPS_SURFACES[8],
        "ViridianForest": MAPS_SURFACES[9],
        "PewterCity": MAPS_SURFACES[10],
        "PewterCityGym": MAPS_SURFACES[11],
    }

    # MapID to CSV
    CSVfromMAPID = {
        "PalletTown": CSV_FILES[0],
        "Route01": CSV_FILES[1],
        "ViridianCity": CSV_FILES[2],
        "OakLab": CSV_FILES[3],
        "HomeF1": CSV_FILES[4],
        "HomeF2": CSV_FILES[5],
        "PokeCentre": CSV_FILES[6],
        "Route02": CSV_FILES[7],
        "Route02Gate": CSV_FILES[8],
        "ViridianForest": CSV_FILES[9],
        "PewterCity": CSV_FILES[10],
        "PewterCityGym": CSV_FILES[11],
    }

    # Set initial map & collision
    BG = MAPS_SURFACES[0]
    prevMap = BG
    walkable, WORLD_W, WORLD_H = load_collision_csv(CSVfromMAPID[currMap])
    world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)


# =============================================================================
# Characters
# =============================================================================

class Player(Character):
    def __init__(self, trainer: pkmn.Trainer, *a, **kw):
        super().__init__(*a, **kw)
        self._last_axis = "h"
        self.trainer = trainer

    def on_keydown(self, key):
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            self._last_axis = "h"
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self._last_axis = "v"

    def get_velocity(self, keys, dt, now_ms):
        vx = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
        vy = (1 if keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_UP] else 0)
        if vx and vy:
            if self._last_axis == "h":
                vy = 0
            else:
                vx = 0
        return pygame.Vector2(vx, vy)

    def update(self, keys, dt, now_ms):
        vel = self.get_velocity(keys, dt, now_ms)
        moved = False
        if not self._enabled:
            return
        if vel.x:
            new = self.rect.copy()
            new.x = int(self.rect.x + vel.x * self.speed * dt)
            if feet_tiles_ok(new):
                self.rect.x = new.x
                self.pos.x = float(self.rect.x)
                moved = True

        if vel.y:
            new = self.rect.copy()
            new.y = int(self.rect.y + vel.y * self.speed * dt)
            if feet_tiles_ok(new):
                self.rect.y = new.y
                self.pos.y = float(self.rect.y)
                moved = True

        self._moving = moved
        if moved:
            self._state_from_vel(vel)
            self._step_anim_if_due(now_ms)
        else:
            self.frame_i = 0

        if self.world_rect:
            self.rect.clamp_ip(self.world_rect)
            self.pos.update(self.rect.topleft)

        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)


class TrainerNPC(Character):
    def __init__(self, trainer, battled: bool, anim_surfs, waypoints, pos=None, **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)
        self.trainer = trainer
        self.battled = battled
        # If not provided, derive sensible defaults
        if self.id is None:   self.id = getattr(trainer, "id", None) or getattr(trainer, "name", None)
        if self.name is None: self.name = getattr(trainer, "name", None)

    def get_velocity(self, keys, dt, now_ms):
        target = self.waypoints[self.target_i]
        to = target - self.pos
        if to.length() < 1.0:
            self.target_i = (self.target_i + 1) % len(self.waypoints)
            return pygame.Vector2(0, 0)
        return to.normalize()

class NonTrainerNPC(Character):
    def __init__(self, anim_surfs, waypoints, pos=None, script=None, trainer = Optional, **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)
        self.script = script or []
        self.trainer = trainer
        # Derive a name/id if not provided
        if self.id is None:   self.id = self.name or f"npc_{id(self)}"
        if self.name is None: self.name = self.id


    def get_velocity(self, keys, dt, now_ms):
        target = self.waypoints[self.target_i]
        to = target - self.pos
        if to.length() < 1.0:
            self.target_i = (self.target_i + 1) % len(self.waypoints)
            return pygame.Vector2(0, 0)
        return to.normalize()


# Build animations & entities (constructed after surfaces are loadable)
anim_surfs = build_anim_surfs(row_frames(0), Animations)

player = Player(trainer=bnk.player, anim_surfs=anim_surfs, pos=(102, 130),
                anim_ms=100, speed=80, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok)

npc1 = TrainerNPC(
    trainer=bnk.opponents[0],
    battled=True, #TODO fix this activating in ViridianCity
    anim_surfs=build_anim_surfs(row_frames(2), Animations),
    waypoints=[(100, 220)],
    anim_ms=100, speed=180, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok,
    mapID='OakLab',
    id="npc1",                      # <-- set an id you’ll use in scripts
    name=getattr(bnk.karam, "name", "Karam")
)

ProfOak = NonTrainerNPC(anim_surfs=build_anim_surfs(row_frames(3), Animations),
                        waypoints=[(100, 30)],
                        anim_ms=100, speed=80, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok,
                        mapID='OakLab',script=[], name='Prof. Oak', id="Oak")

NurseJoy = NonTrainerNPC(anim_surfs=build_anim_surfs(row_frames(12), Animations),waypoints=[(124,22)],
                         anim_ms=100, speed=80, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok, mapID='PokeCentre', script=[], name='Nurse Joy', id="NurseJoy")

Brock = NonTrainerNPC(trainer=bnk.opponents[1], anim_surfs=build_anim_surfs(row_frames(64), Animations), waypoints=[(35,20)],
                   anim_ms=100, speed=80,world_rect=world_Rect,feet_blocked_fn=feet_tiles_ok,
                   mapID='PewterCityGym', name='Brock', id="Brock", battled=False, script=[])

NPCs = [npc1, ProfOak, NurseJoy,Brock]
for npc in NPCs:
    npc.disable()
Entities = [player, NurseJoy, npc1, ProfOak, Brock]
ALL_CHARACTERS.add(player, npc1, ProfOak, NurseJoy, Brock)

# =============================================================================
# Map switching / interactions
# =============================================================================

def teleport(entity: Character, xy):
    x, y = map(int, xy)
    entity.pos.update((x, y))
    entity.rect.topleft = (x, y)


def switch_map(index: int, spawn_xy, now_ms: int):
    """Swap BG and collision grid safely."""
    global BG, walkable, WORLD_W, WORLD_H, world_Rect, last_portal_time, prevMap, currMap, track

    # Load new collision
    walkable, WORLD_W, WORLD_H = load_collision_csv(CSV_FILES[index])

    # New background
    BG = MAPS_SURFACES[index]
    prevMap = BG
    currMap = MAP_IDS[index]

    # World rects
    world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)
    for e in Entities:
        e.world_rect = world_Rect

    # Move player
    teleport(player, spawn_xy)

    # Debounce portals
    last_portal_time = now_ms

    #song track
    try:
        track = currMap
    except KeyError:
        pass
    # Let the main loop handle flips


def _portal_to(index: int, spawn_xy, now_ms: int):
    switch_map(index=index, spawn_xy=spawn_xy, now_ms=now_ms)

def check_what_your_interacting(rect: pygame.Rect, now_ms: int) -> Optional[pkmn.Pokemon]:
    """Call this ONCE per frame, after movement. Returns a wild Pokémon or None."""
    global last_portal_time, last_wild_at

    if now_ms - last_portal_time < PORTAL_COOLDOWN_MS:
        return None

    foot_y = rect.bottom - 2
    tx = rect.centerx // TILE
    ty = foot_y // TILE
    rows, cols = len(walkable), len(walkable[0])
    if not (0 <= tx < cols and 0 <= ty < rows):
        return None

    v = walkable[ty][tx]

    # Portals / doors
    if v in PORTAL_MAP:
        idx, spawn = PORTAL_MAP[v]
        _portal_to(idx, spawn, now_ms)
        return None

    # Wild encounters
    if v == ENCOUNTER_TILE:
        if now_ms - last_wild_at < WILD_COOLDOWN_MS:
            return None
        if random.randrange(256) < ENCOUNTER_RATE_256:
            currentRoute = MapToRoute[currMap]
            rng = random.randrange(len(currentRoute))
            wild = pkmn.createWildPokemon(currentRoute[rng], 0)
            return wild
    return None


# Trainer collisions → battle

def interactedWithNPC(now_ms: int, group) -> Optional[tuple]:
    global last_battle_at
    if now_ms - last_battle_at < BATTLE_COOLDOWN_MS:
        return None
    pair = nearNPC_closest(group)
    if pair:
        return pair
    return None


def nearNPC_closest(group, max_radius_px: Optional[int] = 16) -> Optional[tuple[object, "NonTrainerNPC"]]:
    px, py = player.rect.center
    r2 = (max_radius_px * max_radius_px) if max_radius_px is not None else None

    best = None
    best_d2 = float("inf")

    for npc in group:
        if npc is player:
            continue

        # # 1) Exclude ALL trainers outright
        # if isinstance(npc, TrainerNPC):
        #     continue

        # # 2) Only allow NonTrainerNPC instances
        # if not isinstance(npc, NonTrainerNPC):
        #     continue

        # 3) Require enabled() == True (default False if missing)
        if not getattr(npc, "enabled", lambda: False)():
            continue

        # distance check
        try:
            nx, ny = npc.vicinity_rect.center
        except Exception:
            continue  # skip if missing geometry

        dx, dy = px -nx, py - ny
        d2 = dx * dx + dy * dy

        if r2 is not None and d2 > r2:
            continue

        # nearest (stable tie-breaker by lower y last; flip if you prefer)
        if d2 < best_d2 or (d2 == best_d2 and ny > getattr(best.vicinity_rect, "centery", -10**9)):
            best_d2 = d2
            best = npc

    return (player, best) if best is not None else None

def _now_ms() -> int:
    return pygame.time.get_ticks()

def transition_iris_close(screen: pygame.Surface,
                          duration_ms: int = 500,
                          center: tuple[int, int] | None = None,
                          color: tuple[int, int, int] = (0, 0, 0)) -> None:
    """
    Animate an 'iris close' (circle shrinks to black).
    Blocks until done. Safe to call mid-scene; it pumps events.
    """
    if screen is None:
        return
    W, H = screen.get_width(), screen.get_height()
    cx, cy = center or (W // 2, H // 2)

    # max radius: cover corners
    max_r = int(( (max(cx, W - cx))**2 + (max(cy, H - cy))**2 )**0.5)

    start = _now_ms()
    end = start + max(1, int(duration_ms))
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)

    while True:
        now = _now_ms()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit

        t = 0.0 if end == start else max(0.0, min(1.0, (now - start) / (end - start)))
        # radius goes from max_r -> 0
        r = int(max_r * (1.0 - t))

        overlay.fill((0, 0, 0, 0))
        # fill black, then punch a transparent circle "window"
        overlay.fill((*color, 255))
        pygame.draw.circle(overlay, (0, 0, 0, 0), (cx, cy), max(1, r))

        # blit overlay on top of whatever is already on screen
        screen.blit(overlay, (0, 0))
        pygame.display.flip()

        if now >= end:
            break

def transition_iris_open(screen: pygame.Surface,
                         duration_ms: int = 500,
                         center: tuple[int, int] | None = None,
                         color: tuple[int, int, int] = (0, 0, 0)) -> None:
    """
    Animate an 'iris open' (circle grows from black).
    Blocks until done. Pumps events.
    Not used mainly because I don't wanna have to put the waits and screen swaps in place
    """
    if screen is None:
        return
    W, H = screen.get_width(), screen.get_height()
    cx, cy = center or (W // 2, H // 2)

    max_r = int(( (max(cx, W - cx))**2 + (max(cy, H - cy))**2 )**0.5)

    start = _now_ms()
    end = start + max(1, int(duration_ms))
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)

    while True:
        now = _now_ms()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit

        t = 0.0 if end == start else max(0.0, min(1.0, (now - start) / (end - start)))
        # radius goes 0 -> max_r
        r = int(max_r * t)

        overlay.fill((*color, 255))
        pygame.draw.circle(overlay, (0, 0, 0, 0), (cx, cy), max(1, r))

        screen.blit(overlay, (0, 0))
        pygame.display.flip()

        if now >= end:
            break