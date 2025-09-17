import pygame
from pokemon import Trainer
# build the animation
def build_anim_surfs(frames, ranges):
    # validates and builds lists per state
    anims = {}
    for name, (a,b) in ranges.items():
        assert 0 <= a <= b < len(frames), f"{name} range {(a,b)} bad for len={len(frames)}"
        anims[name] = [frames[i] for i in range(a, b+1)]
    return anims
#Character creator
class Character(pygame.sprite.Sprite):
    def __init__(self, anim_surfs, pos=(0,0), anim_ms=100, speed=180, world_rect=None):
        super().__init__()
        self._trainer = None
        self.anims = anim_surfs
        self.state = "down"
        self.frame_i = 0
        self.anim_ms = anim_ms
        self._last_anim = 0
        self.speed = speed
        self.world_rect = world_rect
        self.pos = pygame.Vector2(pos)
        self.image = self.anims[self.state][self.frame_i].convert_alpha()
        self.rect = self.image.get_rect(topleft=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self._moving = False
        self._last_dir = "down"
        self._last_axis = None
        # used for idle facing

    @property
    def trainer(self) -> Trainer:
        return self._trainer

    @trainer.setter
    def trainer(self, t: Trainer):
        if not isinstance(t, Trainer):
            raise TypeError("trainer must be a Trainer")
        self._trainer = t

    def _set_state(self, new_state, now_ms=None):
        """Switch animation safely; reset frame and (optionally) reset cooldown."""
        if new_state != self.state:
            self.state = new_state
            self.frame_i = 0  # safest (no rare overflow)
            if now_ms is not None:
                self._last_anim = now_ms

                # --- override this in subclasses ---
    def on_keydown(self, key):
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            self._last_axis = "h"
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self._last_axis = "v"

    def get_velocity(self, keys, dt, now_ms):
        # Base character doesn't move by keyboard.
        return pygame.Vector2(0, 0)

    # choose facing from velocity (largest axis wins)
    def _state_from_vel(self, vel):
        if vel.length_squared() == 0:
            return self._last_dir
        if abs(vel.x) >= abs(vel.y):
            self.state = "right" if vel.x > 0 else "left"
        else:
            self.state = "down" if vel.y > 0 else "up"
        self._last_dir = self.state
        return self.state  # <-- return the string

    def _step_anim_if_due(self, now_ms):
        if now_ms - self._last_anim >= self.anim_ms:
            self.frame_i = (self.frame_i + 1) % len(self.anims[self.state])
            self._last_anim = now_ms

    def update(self, keys, dt, now_ms):
        vel = self.get_velocity(keys, dt, now_ms)

        # --- movement (your axis-by-axis code here) ---
        start_pos = self.rect.topleft
        ...  # try X, try Y with feet_tiles_ok
        moved = (self.rect.topleft != start_pos)

        # --- choose facing & animate ---
        if moved:
            # pick state from velocity (your existing helper)
            new_state = self._state_from_vel(vel)  # e.g., left/right/up/down
            self._set_state(new_state, now_ms)  # <<< IMPORTANT
            # advance frame if due
            if now_ms - self._last_anim >= self.anim_ms:
                self.frame_i = (self.frame_i + 1) % len(self.anims[self.state])
                self._last_anim = now_ms
        else:
            # idle on first frame of last facing
            self.frame_i = 0

        # final safety (cheap, keeps invariants true no matter what)
        n = len(self.anims[self.state])
        if n == 0:
            raise RuntimeError(f"Animation '{self.state}' has no frames")
        if self.frame_i >= n:
            self.frame_i = 0

        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, surf, offset):
        surf.blit(self.image, self.rect.topleft - offset)

