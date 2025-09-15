import pygame
from sheetModifier import SpriteSheetModifier
from characters import Character
from characters import build_anim_surfs
from pokemon import pokemon
pygame.init()

SCREEN_W, SCREEN_H = 400, 376
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption('Pokemon Red')


BG = pygame.image.load('palletTown.png').convert()
WORLD_W, WORLD_H = BG.get_size()

# --- load spritesheet + flat list of frames (0..9) ---
sheet_img = pygame.image.load("newSpriteSheet.png").convert_alpha()

# --- TUNE THESE THREE FIRST ---
Row_Gaps = {0:0, 1:20, 2:6}

def cumulative_bump(row: int) -> int:
    # sum of all extra pixels before this row
    return sum(px for r, px in Row_Gaps.items() if r < row)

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
    def get_velocity(self, keys, dt, now_ms):
        vx = vy =0
        if keys[pygame.K_LEFT]: vx = -0.5
        if keys[pygame.K_RIGHT]: vx = 1
        if keys[pygame.K_UP]: vy = -0.5
        if keys[pygame.K_DOWN]: vy = 1
        return pygame.Vector2(vx, vy)

class NPC1(Character):
    def __init__(self, anim_surfs, waypoints, pos=None, **kw):
        super().__init__(anim_surfs, pos=pos or waypoints[0], **kw)
        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.target_i = 1 % len(self.waypoints)

class Charmander(pokemon):
    #dn


# --- setup ---
clock = pygame.time.Clock()
anim_surfs = build_anim_surfs(row_frames(0), Animations)
world_Rect = pygame.Rect(0, 0, WORLD_W, WORLD_H)

player = Player(anim_surfs, pos=(180,170), anim_ms=100, speed=90, world_rect=world_Rect )
npc1 = NPC1(anim_surfs=build_anim_surfs(row_frames(5), Animations), waypoints=[(100, 100), (120, 190)], anim_ms=100, speed=180, world_rect=world_Rect)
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

# --- main loop ---
if __name__ == '__main__':

    run = True
    while run:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        collision()
        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        for ent in Entities:
            ent.update(keys,dt, now)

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
