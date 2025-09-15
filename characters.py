import pygame
def build_anim_surfs(frames, ranges):
    # validates and builds lists per state
    anims = {}
    for name, (a,b) in ranges.items():
        assert 0 <= a <= b < len(frames), f"{name} range {(a,b)} bad for len={len(frames)}"
        anims[name] = [frames[i] for i in range(a, b+1)]
    return anims

class Character(pygame.sprite.Sprite):
    def __init__(self, anim_surfs, pos=(0,0), anim_ms=100, speed=180, world_rect=None):
        super().__init__()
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
        self._last_dir = "down"  # used for idle facing

    # --- override this in subclasses ---
    def get_velocity(self, keys, dt, now_ms) -> pygame.Vector2:
        return pygame.Vector2(0,0)

    # choose facing from velocity (largest axis wins)
    def _update_state_from_vel(self, vel):
        if abs(vel.x) >= abs(vel.y):
            if vel.x > 0:  self.state = "right"
            elif vel.x < 0:self.state = "left"
        else:
            if vel.y > 0:  self.state = "down"
            elif vel.y < 0:self.state = "up"
        if vel.length_squared() != 0:
            self._last_dir = self.state

    def _step_anim_if_due(self, now_ms):
        if now_ms - self._last_anim >= self.anim_ms:
            self.frame_i = (self.frame_i + 1) % len(self.anims[self.state])
            self._last_anim = now_ms

    def update(self, keys, dt, now_ms):
        vel = self.get_velocity(keys, dt, now_ms)
        self._moving = vel.length_squared() > 0

        if self._moving:
            # normalize so diagonals aren't faster
            if vel.length_squared() > 1:
                vel = vel.normalize()
            self.pos += vel * (self.speed * dt)
            self._update_state_from_vel(vel)
            self._step_anim_if_due(now_ms)
        else:
            # idle: show first frame of the last facing direction
            self.state = self._last_dir
            self.frame_i = 0

        # clamp to world
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))
        if self.world_rect:
            self.rect.clamp_ip(self.world_rect)
            self.pos.update(self.rect.topleft)

        # refresh image (guard index)
        n = len(self.anims[self.state])
        if self.frame_i >= n: self.frame_i = 0
        self.image = self.anims[self.state][self.frame_i]
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, surf, offset):
        surf.blit(self.image, self.rect.topleft - offset)