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

# --- collisions.py or same file ---

def collided_feet(a, b) -> bool:
    if a is b: return False
    if not getattr(a, "_collidable", True): return False
    if not getattr(b, "_collidable", True): return False
    return a.feet_rect().colliderect(b.feet_rect())

def vicinity(a, b) -> bool:
    if a is b: return False
    if not getattr(a, "_collidable", True): return False
    if not getattr(b, "_collidable", True): return False
    return a.vicinity_rect.colliderect(b.vicinity_rect)


def first_feet_collision(group):
    for a in group:
        b = pygame.sprite.spritecollideany(a, group, collided=collided_feet)
        if b and b is not a:
            return a, b
    return None

def all_feet_collisions(group):
    raw = pygame.sprite.groupcollide(group, group, False, False, collided=collided_feet)
    pairs, seen = [], set()
    for a, bs in raw.items():
        for b in bs:
            if a is b: continue
            key = (id(a), id(b)) if id(a) < id(b) else (id(b), id(a))
            if key in seen: continue
            seen.add(key)
            pairs.append((a, b))
    return pairs

#Character creator
class Character(pygame.sprite.Sprite):
    """Welcome to the overly robust and mostly useless character creator here you have everything you need for your 2d charcter in a pokemon game aka no jumping"""
    def __init__(
            self,
            anim_surfs,
            pos=(0, 0),
            anim_ms=100,
            speed=180,
            world_rect: Optional[pygame.Rect] = None,
            feet_blocked_fn=None,
            mapID: Optional[str] = None,
            name: Optional[str] = None,
            dialogue: Optional[str] = None,
            spoken: Optional[bool] = None,
            **kw
    ):
        super().__init__(ALL_CHARACTERS)
        self.name = name
        self._trainer = None
        self.anims = anim_surfs
        self._carry = pygame.Vector2(0, 0)
        self.state = "down"
        self.frame_i = 0
        self.anim_ms = anim_ms
        self._last_anim = 0
        self.speed = speed
        self.world_rect = world_rect
        self.pos = pygame.Vector2(pos)
        self.image = self.anims[self.state][self.frame_i]
        self.rect = self.image.get_rect(topleft=pos)
        self.mask = pygame.mask.from_surface(self.image)
        self.mapID = mapID
        self.dialogue = dialogue
        self.spoken = spoken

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
        self.battled = False
        # feet config
        self._feet_h = 8  # height of the feet box
        self._feet_inset = 6  # narrow the feet box a bit

        # world collision function: callable(feet_rect) -> bool (blocked?)
        # If not provided, treat world as empty space.
        self.feet_blocked_fn = feet_blocked_fn or (lambda r: False)
        self.id = kw.pop("id", None)  # unique key like "npc1"
        self._ignore_world = False  # bypass world/tile blockers & world_rect clamp
        self._ignore_chars = False  # bypass other characters' feet
        self.vicinity_rect = self.rect.inflate(200, 200)
        self.vicinity_rect.center = self.rect.center

    def enabled(self):
        return self._enabled
    # ---------------- enable / disable API ----------------
    def disable(self, hide=True, intangible=True):
        self._enabled = False
        if hide:
            self._visible = False
            # stop drawing & colliding via group membership
            for g in list(self.groups()):
                g.remove(self)
        if intangible:
            self._collidable = False
            self._saved_mask = self.mask
            self.mask = None

    def enable(self, show=True, tangible=True):
        self._enabled = True
        if show:
            self._visible = True
            # re-add to your canonical groups
            ALL_CHARACTERS.add(self)  # add others too if you have them (e.g., RENDER_GROUP)
        if tangible:
            self._collidable = True
            self.mask = self._saved_mask or pygame.mask.from_surface(self.image)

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

        # --- Feet rect helpers ---

    def feet_rect(self) -> pygame.Rect:
        r = self.rect.copy()
        r.inflate_ip(-self._feet_inset * 2, 0)  # narrower than the body
        r.height = self._feet_h
        r.bottom = self.rect.bottom
        return r

    def _feet_from_rect(self, rect_: pygame.Rect) -> pygame.Rect:
        r = rect_.copy()
        r.inflate_ip(-self._feet_inset * 2, 0)
        r.height = self._feet_h
        r.bottom = rect_.bottom
        return r

        # --- Character-vs-Character feet blocking ---

        # _feet_blocked_by_chars
    def _feet_blocked_by_chars(self, test_rect: pygame.Rect) -> bool:
        if not self._collidable or self._ignore_chars:
            return False
        my_feet = self._feet_from_rect(test_rect)
        for other in ALL_CHARACTERS:
            if other is self or not getattr(other, "_collidable", True):
                continue
            if my_feet.colliderect(other.feet_rect()):
                return True
        return False

        # --- Combined blocker (world OR other chars) ---

    # _feet_blocked
    def _feet_blocked(self, test_rect: pygame.Rect) -> bool:
        world_blocked = False
        if not self._ignore_world:
            world_blocked = self.feet_blocked_fn(self._feet_from_rect(test_rect))
        return world_blocked or self._feet_blocked_by_chars(test_rect)

        # --- Axis movement that respects feet-only collisions + subpixels ---

    # _move_axis_with_feet
    def _move_axis_with_feet(self, axis: str, pixels: int):
        if pixels == 0:
            return

        # Full ghost: skip bounds & blockers entirely
        if self._ignore_world and self._ignore_chars:
            if axis == 'x':
                self.rect.x += pixels
            else:
                self.rect.y += pixels
            self.pos.update(self.rect.topleft)
            return

        step = 1 if pixels > 0 else -1
        rect = self.rect
        for _ in range(abs(pixels)):
            if axis == 'x':
                rect.x += step
                if self.world_rect and not self._ignore_world:
                    if rect.left < self.world_rect.left:   rect.left = self.world_rect.left
                    if rect.right > self.world_rect.right: rect.right = self.world_rect.right
            else:
                rect.y += step
                if self.world_rect and not self._ignore_world:
                    if rect.top < self.world_rect.top:      rect.top = self.world_rect.top
                    if rect.bottom > self.world_rect.bottom: rect.bottom = self.world_rect.bottom

            if not self._ignore_world and self._feet_blocked(rect):
                if axis == 'x':
                    rect.x -= step
                else:
                    rect.y -= step
                break

        self.pos.update(rect.topleft)

        # --- Update using feet-only collisions ---

    def update(self, keys, dt, now_ms):
        vel = self.get_velocity(keys, dt, now_ms)  # px/sec; your method
        desired = vel * dt + self._carry  # float pixels this frame (with carry)
        move_int = pygame.Vector2(int(desired.x), int(desired.y))
        self._carry = desired - move_int  # keep subpixel remainder

        # move X then Y with feet-only blocking
        if move_int.x:
            self._move_axis_with_feet('x', int(move_int.x))
        if move_int.y:
            self._move_axis_with_feet('y', int(move_int.y))

        # facing/animation (unchanged)
        moved = (move_int.x != 0 or move_int.y != 0 or self._carry.length_squared() > 0)
        if moved:
            new_state = self._state_from_vel(vel)
            self._set_state(new_state, now_ms)
            self._step_anim_if_due(now_ms)
        else:
            self.frame_i = 0

        # frame/image safety
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)  # if you still need mask elsewhere

    def draw(self, surf, offset):
        if not self._visible:
            return
        surf.blit(self.image, self.rect.topleft - offset)

    def drive_by_ai(self, vel_px_s: pygame.Vector2, dt: float, now_ms: int):
        if not self._enabled:
            return
        if vel_px_s.length_squared() < 1e-6:  # dead-zone
            self.stop_motion(now_ms)
            return
        if vel_px_s.length_squared() == 0:
            # no velocity -> ensure no residual subpixel movement
            self._carry = pygame.Vector2(0, 0)
            self.frame_i = 0
            self._set_state(self._last_dir, now_ms)
            self.image = self.anims[self.state][self.frame_i]
            self.mask = pygame.mask.from_surface(self.image)
            return

        desired = vel_px_s * dt + self._carry
        move_int = pygame.Vector2(int(desired.x), int(desired.y))
        self._carry = desired - move_int

        if move_int.x:
            self._move_axis_with_feet('x', int(move_int.x))
        if move_int.y:
            self._move_axis_with_feet('y', int(move_int.y))

        # Animate/facing exactly like update()
        moved = (move_int.x != 0 or move_int.y != 0 or self._carry.length_squared() > 0)
        if moved:
            self._state_from_vel(vel_px_s)     # sets facing + last_dir
            self._set_state(self.state, now_ms)
            self._step_anim_if_due(now_ms)
        else:
            self.frame_i = 0

        # frame/image safety
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)

    def stop_motion(self, now_ms: int | None = None, idle_frame_idx: int | None = 0):
        """Force idle now: zero subpixels, face last dir, show the idle frame."""
        self._carry = pygame.Vector2(0, 0)
        # choose facing
        self._set_state(self._last_dir, now_ms)
        # pick the frame to use for idle (0 by default, or your custom index)
        if idle_frame_idx is not None:
            self.frame_i = idle_frame_idx
        else:
            self.frame_i = 0
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)


