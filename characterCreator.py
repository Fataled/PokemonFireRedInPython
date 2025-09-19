from typing import Optional

import pygame


# build the animation
def build_anim_surfs(frames, ranges):
    # validates and builds lists per state
    anims = {}
    for name, (a,b) in ranges.items():
        assert 0 <= a <= b < len(frames), f"{name} range {(a,b)} bad for len={len(frames)}"
        anims[name] = [frames[i] for i in range(a, b+1)]
    return anims

ALL_CHARACTERS = pygame.sprite.Group()
#Character creator
class Character(pygame.sprite.Sprite):
    def __init__(self, anim_surfs, pos=(0,0), anim_ms=100, speed=50, world_rect=None):
        super().__init__(ALL_CHARACTERS)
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

        # movement/anim bookkeeping
        self._moving = False
        self._last_dir = "down"
        self._last_axis = None

        # --- enable/disable flags ---
        self._enabled = True        # if False: ignores input & movement/anim
        self._visible = True        # if False: not drawn
        self._collidable = True     # if False: treat as intangible (optional)
        # cache for mask restore
        self._saved_mask = self.mask
        # Trainer related
        self.battled = Optional[bool]

    # ---------------- enable / disable API ----------------
    def disable(self, hide=True, intangible=True):
        """
        - hide=True      -> stop drawing
        - intangible=True-> set mask to None (collision funcs will skip)
        """
        self._enabled = False
        if hide:
            self._visible = False
        if intangible:
            self._collidable = False
            self._saved_mask = self.mask
            self.mask = None  # collide_mask will fail -> no collisions

    def enable(self, show=True, tangible=True):
        self._enabled = True
        if show:
            self._visible = True
        if tangible:
            self._collidable = True
            if self._saved_mask is not None:
                self.mask = self._saved_mask
            else:
                self.mask = pygame.mask.from_surface(self.image)

    # --------------- existing APIs (tiny guards added) ---------------
    def on_keydown(self, key):
        if not self._enabled:
            return
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            self._last_axis = "h"
        elif key in (pygame.K_UP, pygame.K_DOWN):
            self._last_axis = "v"

    def get_velocity(self, keys, dt, now_ms):
        if not self._enabled:
            return pygame.Vector2(0, 0)
        # Base character doesn’t move by keyboard.
        return pygame.Vector2(0, 0)

    def _state_from_vel(self, vel):
        if vel.length_squared() == 0:
            return self._last_dir
        if abs(vel.x) >= abs(vel.y):
            self.state = "right" if vel.x > 0 else "left"
        else:
            self.state = "down" if vel.y > 0 else "up"
        self._last_dir = self.state
        return self.state

    def _step_anim_if_due(self, now_ms):
        if not self._enabled:
            return
        if now_ms - self._last_anim >= self.anim_ms:
            self.frame_i = (self.frame_i + 1) % len(self.anims[self.state])
            self._last_anim = now_ms

    def _set_state(self, new_state, now_ms=None):
        """Switch animation safely; reset frame and (optionally) reset cooldown."""
        if new_state != self.state:
            self.state = new_state
            self.frame_i = 0
            if now_ms is not None:
                self._last_anim = now_ms

    def mask_hits(self):
        """Return a list of other Characters currently overlapping (pixel-perfect)."""
        if not self._collidable or self.mask is None:
            return []

        hits = pygame.sprite.spritecollide(
            self,
            ALL_CHARACTERS,
            dokill=False,
            collided=pygame.sprite.collide_mask
        )
        # remove self + non-collidables
        return [h for h in hits if h is not self and getattr(h, "_collidable", True)]

    def mask_hit_any(self):
        """Return one overlapping sprite or None (faster short-circuit)."""
        if not self._collidable or self.mask is None:
            return None
        other = pygame.sprite.spritecollideany(
            self, ALL_CHARACTERS, collided=pygame.sprite.collide_mask
        )
        return other if other is not self and getattr(other, "_collidable", True) else None

    def update(self, keys, dt, now_ms):
        if not self._enabled:
            # keep image/rect as-is; no movement, no animation
            return

        vel = self.get_velocity(keys, dt, now_ms)

        # --- movement (your axis-by-axis code here) ---
        start_pos = self.rect.topleft
        # ... move rect.x/rect.y based on vel, respecting world_rect ...
        moved = (self.rect.topleft != start_pos)

        # --- choose facing & animate ---
        if moved:
            new_state = self._state_from_vel(vel)
            self._set_state(new_state, now_ms)
            self._step_anim_if_due(now_ms)
        else:
            self.frame_i = 0

        n = len(self.anims[self.state])
        if n == 0:
            raise RuntimeError(f"Animation '{self.state}' has no frames")
        if self.frame_i >= n:
            self.frame_i = 0

        self.image = self.anims[self.state][self.frame_i]
        # refresh mask only if collidable
        if self._collidable:
            self.mask = pygame.mask.from_surface(self.image)

    def draw(self, surf, offset):
        if not self._visible:
            return
        surf.blit(self.image, self.rect.topleft - offset)


