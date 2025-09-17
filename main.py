from pathlib import Path
import pygame
from PokeDex import *
from characterCreator import Character
from characterCreator import build_anim_surfs
from pokemon import Trainer
from sheetModifier import SpriteSheetModifier

pygame.init()

SCREEN_W, SCREEN_H = 400, 376
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')
Maps = ['PalletTownAlone.png', "Route01Alone.png","PewterCityAlone.png"]
CSV_Maps = [Path("walkable_int.csv"),Path("walkable_Route01_int.csv"), Path("walkable_PewterCity_int.csv")]
BG = pygame.image.load(Maps[0]).convert()
WORLD_W, WORLD_H = BG.get_size()

# --- load spritesheet + flat list of frames (0..9) ---
sheet_img = pygame.image.load("newSpriteSheet.png").convert_alpha()

# --- TUNE THESE THREE FIRST ---

MARGIN_X = 9  # left border before the first 16x16 cell
MARGIN_Y = 34  # top header height before the first 16x16 cell (guess; bump until it lines up)
GAP_X    = 1   # horizontal spacing between cells (common on sheets like yours)
GAP_Y    = 1  # vertical spacing (often 0)


TILE_W = TILE_H = 16
SCALE = 1

# Grab ONLY the first row (row=0). If your real first sprites are a bit lower,
# change row to 1 or 2 after you've set MARGIN_Y correctly.
def row_frames(i: int):
    sheet = SpriteSheetModifier(
        sheet_img,
        tile_w=TILE_W, tile_h=TILE_H,
        margin_x=MARGIN_X,
        margin_y=MARGIN_Y,
        gap_x=GAP_X,
        gap_y=GAP_Y
    )
    return sheet.slice_row(row=i,start_col=0, count=None, scale=SCALE)
# Animation ranges (inclusive)
Animations = {
    "down":  (0, 2),
    "up":    (3, 5),
    "left":  (6, 7),
    "right": (8, 9),
}
# --- characters ---
class Player(Character):
    def __init__(self, trainer: Trainer, *a, **kw):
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
            self.   _state_from_vel(vel)  # choose left/right/up/down
            self._step_anim_if_due(now_ms)  # advance frame on cooldown
        else:
            self.frame_i = 0  # idle = first frame

        if self.world_rect:
            self.rect.clamp_ip(self.world_rect)
            self.pos.update(self.rect.topleft)

        # IMPORTANT: refresh image + mask for collide_mask
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)


class NPC1(Character):
    def __init__(self, anim_surfs, waypoints, pos=None, **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)

    def get_velocity(self, keys, dt, now_ms):
        target = self.waypoints[self.target_i]
        to = target - self.pos
        if to.length() < 1.0:
            self.target_i = (self.target_i + 1) % len(self.waypoints)
            return pygame.Vector2(0, 0)
        return to.normalize()

# --- setup ---
clock = pygame.time.Clock()
anim_surfs = build_anim_surfs(row_frames(0), Animations)
world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)

player_trainer = Trainer([charmander, bulbasaur])
player = Player(trainer=player_trainer, anim_surfs=anim_surfs, pos=(102,130), anim_ms=100, speed=90, world_rect=world_Rect)
npc1 = NPC1(anim_surfs=build_anim_surfs(row_frames(5), Animations), waypoints=[(183,57)] , anim_ms=100, speed=180, world_rect=world_Rect)
Entities = [player, npc1]

camera = pygame.Vector2(0,0)
zoom = 2
def camera_rect_centered_on(center, world_rect, screen_w, screen_h, zoom):
    vw = int(screen_w / zoom)
    vh = int(screen_h / zoom)
    cam = pygame.Rect(0, 0, vw, vh)
    cam.center = center
    cam.clamp_ip(world_rect)
    return cam

# --- Detectors ---
def collision():
    """
    Detects collision between entities.
    """
    collide = pygame.sprite.collide_mask(player, npc1)
    if collide:
        print("you collided with the npc")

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
        if walkable[ty][tx] not in (1, 2, 3, 4, 5):   # allow path(1) AND portal(2)
            return False
    return True


# --- Map Changes ---
last_portal_time = 0
PORTAL_COOLDOWN_MS = 500

def teleport(entity, xy):
    x, y = map(int, xy)
    entity.pos.update((x, y))
    entity.rect.topleft = (x, y)

def switch_map(index, spawn_xy, now_ms):
    """Swap BG and collision grid safely."""
    global BG, walkable, WORLD_W, WORLD_H, world_Rect, last_portal_time

    # 1) load new collision grid (ASSIGN the return!)
    walkable, WORLD_W, WORLD_H = load_collision_csv(CSV_Maps[index])

    # 2) load new background
    BG = pygame.image.load(Maps[index]).convert()

    # 3) update world rects
    world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)
    for e in Entities:
        e.world_rect = world_Rect

    # 4) move player to spawn
    teleport(player, spawn_xy)

    # 5) debounce so we don't instantly re-trigger
    last_portal_time = now_ms

def check_portal_under_feet(rect, now_ms):
    """Call this ONCE per frame, after movement."""
    global last_portal_time
    if now_ms - last_portal_time < PORTAL_COOLDOWN_MS:
        return
    foot_y = rect.bottom - 2
    xs = (rect.centerx,)  # center is enough; use 3 samples if you want
    rows, cols = len(walkable), len(walkable[0])
    for x in xs:
        tx, ty = x // TILE, foot_y // TILE
        if 0 <= tx < cols and 0 <= ty < rows:
            v = walkable[ty][tx]
            if v == 2:  # your portal/door marker
                print("Touching 2 → switching map")
                switch_map(index=1, spawn_xy=(174, 562), now_ms=now_ms)
                return
            elif v == 5:
                print("Touching 5 → switching map")
                switch_map(index=2, spawn_xy=(365, 620), now_ms=now_ms)

# --- main loop ---
if __name__ == '__main__':
    run = True
    while run:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                player.on_keydown(event.key)

        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        for ent in Entities:
            ent.update(keys,dt, now)

        check_portal_under_feet(player.rect, now)
        collision()

        cam = camera_rect_centered_on(player.rect.center, pygame.Rect(0, 0, WORLD_W, WORLD_H),
                                      SCREEN_W, SCREEN_H, zoom)
        view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)

        bg_slice = BG.subsurface(cam)
        view.blit(bg_slice, (0, 0))

        # draw world at negative offset, then player with same offset
        for ent in sorted(Entities, key=lambda s: s.rect.bottom):
            view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y-cam.y))

        screen.blit(pygame.transform.scale(view, (SCREEN_W, SCREEN_H)), (0, 0))
        pygame.display.flip()

    pygame.quit()

#Spawns
#Pallet Town: pos=(102,130)
#Pewter City: pos=(365, 620)
#
#