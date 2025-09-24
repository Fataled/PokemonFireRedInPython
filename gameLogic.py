import random
from typing import Optional

import pygame
from pathlib import Path
from characterCreator import Character, ALL_CHARACTERS
from characterCreator import build_anim_surfs, first_feet_collision
from sheetModifier import SpriteSheetModifier
import bank as bnk



# --- Base Data ----
currMap = 'PalletTown'
Maps = ['png_Files/PalletTownAlone.png', "png_Files/Route01Alone.png",
        "png_Files/PewterCityAlone.png",  "png_Files/Oak's Lab.png",
        "png_Files/YourHouseF1.png", "png_Files/YourHouseF2.png" ] #4

BattleMaps= ['png_Files/BattleBGEveryStage.png','png_Files/BattleBGMAIN.png','png_Files/PokemonSelectMenu.png',
        'png_Files/BattleBGBAG.png','png_Files/BattleBGMove.png']

CSV_Maps = [Path("csv_Files/walkable_Pallet_Town_int.csv"), Path("csv_Files/walkable_Route01_int.csv"),
            Path("csv_Files/walkable_PewterCity_int.csv"), Path("csv_Files/walkable_Oak's Lab_int.csv"),
            Path("csv_Files/walkable_Your HouseF1_int.csv"), Path("csv_Files/walkable_Your HouseF2_int.csv"),]

MAPS_SURFACES = [pygame.image.load(p).convert() for p in Maps]
BattleSurfaces = [pygame.image.load(p).convert() for p in BattleMaps]
gameState = "overworld"
prevMap = None
BG=None
route01Pkmn = ("Charmander", "Bulbasaur", "Squirtle")

def fit_surface(surf, w, h):
    return pygame.transform.scale(surf, (w, h))

for i in range(len(BattleMaps)):
    BattleSurfaces[i] = fit_surface(BattleSurfaces[i], 400, 400)

def init_after_display():
    global BG, WORLD_W, WORLD_H, world_Rect, prevMap
    BG = MAPS_SURFACES[0]
    prevMap = BG
    WORLD_W, WORLD_H = BG.get_size()
    world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)
    """
    for e in Entities:
        e.world_rect = world_Rect
        """
# Animation ranges (inclusive)
Animations = {
    "down":  (0, 2),
    "up":    (3, 5),
    "left":  (6, 8),
    "right": (9, 11),
}

# Grab ONLY the first row (row=0). If your real first sprites are a bit lower,
# change row to 1 or 2 after you've set MARGIN_Y correctly.
def PkMnBackFrames(i: int):
    TILE_W = TILE_H = 34
    SCALE = 1
    MARGIN_X = 1  # left border before the first 16x16 cell
    MARGIN_Y = 34  # top header height before the first 16x16 cell (guess; bump until it lines up)
    GAP_X = 1  # horizontal spacing between cells (common on sheets like yours)
    GAP_Y = 1
    sheet_img = pygame.image.load(
        "png_Files/unused/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Back).png").convert_alpha()  # vertical spacing (often 0)
    sheet = SpriteSheetModifier(
        sheet_img,
        tile_w=TILE_W, tile_h=TILE_H,
        margin_x=MARGIN_X,
        margin_y=MARGIN_Y,
        gap_x=GAP_X,
        gap_y=GAP_Y
    )
    return sheet.slice_row(row=i, start_col=0, count=None, scale=SCALE)

def row_frames(i: int):
    TILE_W,TILE_H = 17, 25
    SCALE = 1
    MARGIN_X = 0  # left border before the first 16x16 cell
    MARGIN_Y = 0  # top header height before the first 16x16 cell (guess; bump until it lines up)
    GAP_X = 0  # horizontal spacing between cells (common on sheets like yours)
    GAP_Y = 0
    sheet_img = pygame.image.load("png_Files/ColorPlayableandUnplayable.png").convert_alpha()
    sheet_img.set_colorkey((255,127,39))# vertical spacing (often 0)
    sheet = SpriteSheetModifier(
        sheet_img,
        tile_w=TILE_W, tile_h=TILE_H,
        margin_x=MARGIN_X,
        margin_y=MARGIN_Y,
        gap_x=GAP_X,
        gap_y=GAP_Y
    )
    return sheet.slice_row(row=i,start_col=0, count=None, scale=SCALE)

# --- Camera System ---
useCamera = True
camera = pygame.Vector2(0,0)
zoom = 2

def camera_rect_centered_on(center, world_rect, screen_w, screen_h, zoom):
    # viewport size in world pixels at this zoom
    vw_nom = int(screen_w / zoom)
    vh_nom = int(screen_h / zoom)

    # ✨ CRITICAL: clamp viewport to the world so we never request more than exists
    vw = min(vw_nom, world_rect.w)
    vh = min(vh_nom, world_rect.h)

    cam = pygame.Rect(0, 0, vw, vh)
    cam.center = center
    cam.clamp_ip(world_rect)
    return cam
#--- Detectors ---
import csv

TILE = 16  # change if your tiles differ

def load_collision_csv(path):
    with open(path) as f:
        grid = [[int(x) for x in row] for row in csv.reader(f)]
    rows, cols = len(grid), len(grid[0])
    world_w, world_h = cols * TILE, rows * TILE
    return grid, world_w, world_h

walkable, WORLD_W, WORLD_H = load_collision_csv(CSV_Maps[0])

def feet_tiles_ok(rect):
    foot_y = rect.bottom - 2
    xs = (rect.left + 3, rect.centerx, rect.right - 3)
    rows, cols = len(walkable), len(walkable[0])

    for x in xs:
        tx, ty = x // TILE, foot_y // TILE
        if not (0 <= tx < cols and 0 <= ty < rows):
            return False
        if walkable[ty][tx] not in (1, 2, 3, 4, 5, 6, 7, 8 ,9 ,10):   # allow path(1) AND portal(2)
            return False
    return True

import pokemon as pkmn
# --- characters ---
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
        if vx and vy:  # kill diagonals
            if self._last_axis == "h":
                vy = 0
            else:
                vx = 0
        return pygame.Vector2(vx, vy)

    def update(self, keys, dt, now_ms):
        vel = self.get_velocity(keys, dt, now_ms)
        moved = False

        # X axis
        if vel.x:
            new = self.rect.copy()
            new.x = int(self.rect.x + vel.x * self.speed * dt)
            if feet_tiles_ok(new):
                self.rect.x = new.x
                self.pos.x = float(self.rect.x)
                moved = True

        # Y axis
        if vel.y:
            new = self.rect.copy()
            new.y = int(self.rect.y + vel.y * self.speed * dt)
            if feet_tiles_ok(new):
                self.rect.y = new.y
                self.pos.y = float(self.rect.y)
                moved = True

        # animate/state like the base class would
        self._moving = moved
        if moved:
            self._state_from_vel(vel)  # choose left/right/up/down
            self._step_anim_if_due(now_ms)  # advance frame on cooldown
        else:
            self.frame_i = 0  # idle = first frame

        if self.world_rect:
            self.rect.clamp_ip(self.world_rect)
            self.pos.update(self.rect.topleft)

        # IMPORTANT: refresh image + mask for collide_mask
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)


class TrainerNPC(Character):
    def __init__(self, trainer, battled, anim_surfs, waypoints, pos=None, **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)
        self.trainer = trainer
        self.battled = battled

    def get_velocity(self, keys, dt, now_ms):
        target = self.waypoints[self.target_i]
        to = target - self.pos
        if to.length() < 1.0:
            self.target_i = (self.target_i + 1) % len(self.waypoints)
            return pygame.Vector2(0, 0)
        return to.normalize()

class NonTrainerNPC(Character):
    def __init__(self,anim_surfs, waypoints, pos=None, dialouge=Optional[str], **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)
        self.dialogue = dialouge

    def get_velocity(self, keys, dt, now_ms):
        target = self.waypoints[self.target_i]
        to = target - self.pos
        if to.length() < 1.0:
            self.target_i = (self.target_i + 1) % len(self.waypoints)
            return pygame.Vector2(0, 0)
        return to.normalize()

# --- Transitions ---

def transition_iris_close(screen: pygame.Surface, duration_ms=700, center=None, to_color=(0,0,0)):
    """Circle shrinks to center, revealing `to_color`."""
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    snap = screen.copy()
    w, h = screen.get_size()
    cx, cy = center or (w//2, h//2)
    max_r = int((w*w + h*h) ** 0.5)  # big enough to cover corners
    mask = pygame.Surface((w, h), pygame.SRCALPHA)

    running = True
    while running:
        now = pygame.time.get_ticks()
        t = (now - start) / max(1, duration_ms)
        if t >= 1.0:
            t = 1.0
            running = False

        r = int(max_r * (1.0 - t))  # shrink
        screen.fill(to_color)
        screen.blit(snap, (0, 0))

        # draw a solid overlay then punch a circular hole into it
        mask.fill((*to_color, 255))
        pygame.draw.circle(mask, (0,0,0,0), (cx, cy), max(r, 0))
        screen.blit(mask, (0, 0))
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); raise SystemExit

        clock.tick(120)

# --- setup ---
clock = pygame.time.Clock()
anim_surfs = build_anim_surfs(row_frames(0), Animations)
world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)

player = Player(trainer=bnk.player, anim_surfs=anim_surfs, pos=(102, 130), anim_ms=100, speed=80, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok)
npc1 = TrainerNPC(trainer= bnk.karam, anim_surfs=build_anim_surfs(row_frames(5), Animations), waypoints=[(183, 57)], anim_ms=100, speed=180, world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok, battled=False, mapID='PalletTown')
ProfOak = NonTrainerNPC(name='Prof. Oak', anim_surfs=build_anim_surfs(row_frames(3), Animations), waypoints=[(100,30)], anim_ms=100, speed=180,world_rect=world_Rect, feet_blocked_fn=feet_tiles_ok, mapID='OakLab', dialogue=None)

NPCs = [npc1, ProfOak]
for npc in NPCs:
    npc.disable()
Entities = [player, npc1, ProfOak]
ALL_CHARACTERS.add(player, npc1)
# --- Map Changes ---
last_portal_time = 0
PORTAL_COOLDOWN_MS = 1000
BATTLE_COOLDOWN_MS = 10000
WILD_COOLDOWN_MS = 10000

def teleport(entity, xy):
    x, y = map(int, xy)
    entity.pos.update((x, y))
    entity.rect.topleft = (x, y)

def switch_map(index, spawn_xy, now_ms):
    """Swap BG and collision grid safely."""
    global BG, walkable, WORLD_W, WORLD_H, world_Rect, last_portal_time, prevMap

    # 1) load new collision grid (ASSIGN the return!)
    walkable, WORLD_W, WORLD_H = load_collision_csv(CSV_Maps[index])


    # 2) load new background
    BG = (MAPS_SURFACES[index])

    prevMap = BG
    # 3) update world rects
    world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)
    for e in Entities:
        e.world_rect = world_Rect

    # 4) move player to spawn
    teleport(player, spawn_xy)

    # 5) debounce so we don't instantly re-trigger
    last_portal_time = now_ms

    pygame.display.flip()

last_wild_at = -10_000
def check_what_your_interacting(rect, now_ms) -> pkmn.Pokemon | None:
    """Call this ONCE per frame, after movement."""
    global last_portal_time, last_wild_at, currMap
    if now_ms - last_portal_time < PORTAL_COOLDOWN_MS:
        return None
    foot_y = rect.bottom - 2
    xs = (rect.centerx,)  # center is enough; use 3 samples if you want
    rows, cols = len(walkable), len(walkable[0])
    for x in xs:
        tx, ty = x // TILE, foot_y // TILE
        if 0 <= tx < cols and 0 <= ty < rows:
            v = walkable[ty][tx]
            if v == 2:  # your portal/door marker
                print("Touching 2 → switching map")
                currMap = 'Route01'
                switch_map(index=1, spawn_xy=(174, 562), now_ms=now_ms)
                return None

            elif v == 3:
                print("Touching 3 → switching map")
                currMap = 'OakLab'
                switch_map(index=3, spawn_xy=(95, 170), now_ms=now_ms)
                return None

            elif v == 4:
                currMap = 'HomeF2'
                print("Touching 4 → switching map")
                switch_map(index=5, spawn_xy=(385, 40), now_ms=now_ms)
                return None

            elif v == 5:
                currMap = 'PewterCity'
                print("Touching 5 → switching map")
                switch_map(index=2, spawn_xy=(365, 620), now_ms=now_ms)
                return None

            elif v == 6:
                currMap = 'PalletTown'
                print("Touching 6 → switching map")
                switch_map(index=0, spawn_xy=(200, 20), now_ms=now_ms)
                return None

            elif v == 7:
                currMap = 'Home'
                print('Touching 7 → switching map')
                switch_map(index=4, spawn_xy=(100, 100), now_ms=now_ms)
                return None

            elif v == 8:
                currMap = 'PalletTown'
                print('Touching 8 → switching map')
                switch_map(index=0, spawn_xy=(102, 130), now_ms=now_ms)

            elif v == 9:
                currMap = 'Home'
                switch_map(index=4, spawn_xy=(300, 30), now_ms=now_ms)

            elif v == 10:
                if now_ms - last_wild_at < WILD_COOLDOWN_MS:
                    return None

                encounterRate = 25
                rngEncounter = random.randrange(256)
                if rngEncounter < encounterRate:
                    rng = random.randint(0, len(route01Pkmn)-1)
                    wildPkMn= pkmn.createWildPokemon(route01Pkmn[rng], 0)
                    return wildPkMn
    return None


#--- collision for trainers ---
last_battle_at = -10_000

def interactedWithNPC(now_ms, group) -> tuple | None:
    """
    Check once per frame for the first feet-collision pair.
    Respects a global cooldown. Returns (a, b) or None.
    """
    global last_battle_at

    # respect cooldown
    if now_ms - last_battle_at < BATTLE_COOLDOWN_MS:
        return None

    pair = first_feet_collision(group)
    if pair:
        last_battle_at = now_ms
        return pair
    return None











