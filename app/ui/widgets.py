from __future__ import annotations
import pygame
from typing import Optional, Tuple, Union

_VALID_ANCHORS = {
    "topleft","topright","bottomleft","bottomright",
    "midleft","midright","midtop","midbottom","center"
}

# ---- font / align helpers ----

def mkfont(font_path: Optional[str], size: int) -> pygame.font.Font:
    return pygame.font.Font(font_path, size)


def align(surf: pygame.Surface, container: pygame.Rect, where: str) -> pygame.Rect:
    r = surf.get_rect()
    return {
        "topleft": r.copy().move(container.topleft),
        "topright": r.copy().move(container.topright[0] - r.w, container.topright[1]),
        "bottomleft": r.copy().move(container.bottomleft[0], container.bottomleft[1] - r.h),
        "bottomright": r.copy().move(container.bottomright[0] - r.w, container.bottomright[1] - r.h),
        "center": surf.get_rect(center=container.center),
        "midleft": surf.get_rect(midleft=container.midleft),
        "midright": surf.get_rect(midright=container.midright),
        "midtop": surf.get_rect(midtop=container.midtop),
        "midbottom": surf.get_rect(midbottom=container.midbottom),
    }[where]


def make_icon_label(icon_surf: pygame.Surface, text: str, font_path, size, color=(0,0,0), gap: int = 8, pad_y: int = 0) -> pygame.Surface:
    font = mkfont(font_path, size)
    text_surf = font.render(text, True, color)
    ih, th = icon_surf.get_height(), text_surf.get_height()
    h = max(ih, th) + 2*pad_y
    w = icon_surf.get_width() + gap + text_surf.get_width()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    out.blit(icon_surf, (0, (h - ih)//2))
    out.blit(text_surf, (icon_surf.get_width() + gap, (h - th)//2))
    return out

# ---------- Label ----------
class Label:
    def __init__(self, text: str, pos: Tuple[int, int], *, font_path: Optional[str] = None, size: int = 24, color: Tuple[int, int, int] = (0, 0, 0), bg: Optional[Tuple[int, int, int, int]] = None):
        self.font_path = font_path; self.size = size; self.color = color; self.bg = bg
        self.font = mkfont(font_path, size)
        self.text = text
        self.image = self.font.render(text, True, color)
        self.rect = self.image.get_rect(topleft=pos)
        self.visible = True

    def set_text(self, text: str) -> None:
        if text != self.text:
            self.text = text
            self.image = self.font.render(self.text, True, self.color)
            self.rect.size = self.image.get_size()

    def set_font(self, *, font_path: Optional[str] = None, size: Optional[int] = None) -> None:
        if font_path is not None: self.font_path = font_path
        if size is not None: self.size = size
        self.font = mkfont(self.font_path, self.size)
        self.image = self.font.render(self.text, True, self.color)
        self.rect.size = self.image.get_size()

    def set_color(self, color: Tuple[int, int, int]) -> None:
        self.color = color
        self.image = self.font.render(self.text, True, self.color)

    def set_visible(self, vis: bool) -> None:
        self.visible = vis

    def set_position(self, topleft: Tuple[int, int]) -> None:
        self.rect.topleft = topleft

    def draw(self, surf: pygame.Surface) -> None:
        if not self.visible: return
        if self.bg is not None: pygame.draw.rect(surf, self.bg, self.rect)
        surf.blit(self.image, self.rect)


import pygame

class AnimatedLabel:
    def __init__(self, text, x, y, font_path, size=12, color=(255,255,255), cps=40,
                 wrap_width: int | None = None, line_spacing: int = 0):
        self.x, self.y = x, y
        self.color = color
        self.font = pygame.font.Font(font_path, size)
        self.cps  = max(1, int(cps))
        self.wrap_width  = wrap_width      # <- pixels; None = no wrapping
        self.line_spacing = line_spacing

        self.text = text or ""
        self._revealed = 0
        self._acc_ms = 0.0
        self._last_ms = None
        self.done = False

        # caches
        self._cache_substring = None
        self._cache_surfaces  = None  # list[Surface] for wrapped lines
        self._line_height = self.font.get_linesize()

        self.container: pygame.Rect | None = None
        self.anchor: str = "topleft"  # where inside the container to anchor
        self.margin_left = 0
        self.margin_top = 0
        self.baseline_offset = 0

    # ----- new helpers -----
    def set_origin(self, x: int, y: int) -> None:
        self.x, self.y = x, y

    def set_container(self, rect: pygame.Rect, anchor: str = "topleft") -> None:
        """Anchor label to a rect; (x,y) becomes ignored; use margins to nudge."""
        self.container = rect
        self.anchor = anchor

    def set_margins(self, left: int = 0, top: int = 0, *, baseline_offset: int | None = None) -> None:
        self.margin_left, self.margin_top = int(left), int(top)
        if baseline_offset is not None:
            self.baseline_offset = int(baseline_offset)

    def set_wrap_width(self, px: int | None) -> None:
        self.wrap_width = None if (px is None or px <= 0) else int(px)
        self._cache_substring = None

    # ----- existing API used by CutsceneManager -----
    def set_text(self, text: str):
        self.text = text or ""
        self._revealed = 0
        self._acc_ms = 0.0
        self._last_ms = None
        self.done = False
        self._cache_substring = None
        self._cache_surfaces  = None

    def reset_animation(self, now_ms: int):
        self._revealed = 0
        self._acc_ms = 0.0
        self._last_ms = now_ms
        self.done = False
        self._cache_substring = None
        self._cache_surfaces  = None

    def fast_forward(self):
        self._revealed = len(self.text)
        self.done = True
        self._cache_substring = None

    def animateText(self, screen: pygame.Surface, now_ms: int) -> bool:
        # timekeeping
        if self._last_ms is None:
            self._last_ms = now_ms
        dt = max(0, now_ms - self._last_ms)
        self._last_ms = now_ms

        # advance typewriter
        if not self.done:
            self._acc_ms += dt
            ms_per_char = 1000.0 / self.cps
            if self._acc_ms >= ms_per_char:
                step = int(self._acc_ms // ms_per_char)
                self._acc_ms -= step * ms_per_char
                self._revealed = min(len(self.text), self._revealed + step)
                if self._revealed >= len(self.text):
                    self._revealed = len(self.text)
                    self.done = True
                self._cache_substring = None

        # current visible substring
        substring = self.text if self.done else self.text[:self._revealed]

        # (re)render cache if needed
        if self._cache_substring != substring:
            if self.wrap_width:
                lines = _wrap_text(substring, self.font, self.wrap_width)
                self._cache_surfaces = [self.font.render(line, True, self.color) for line in lines]
            else:
                self._cache_surfaces = [self.font.render(substring, True, self.color)]
            self._cache_substring = substring

        # draw
        if self.container:
            c = self.container
            if self.anchor == "topleft":
                ax, ay = c.left, c.top
            elif self.anchor == "topright":
                ax, ay = c.right, c.top
            elif self.anchor == "bottomleft":
                ax, ay = c.left, c.bottom
            elif self.anchor == "bottomright":
                ax, ay = c.right, c.bottom
            elif self.anchor == "midtop":
                ax, ay = c.centerx, c.top
            elif self.anchor == "midbottom":
                ax, ay = c.centerx, c.bottom
            elif self.anchor == "midleft":
                ax, ay = c.left, c.centery
            elif self.anchor == "midright":
                ax, ay = c.right, c.centery
            else:
                ax, ay = c.topleft
            start_x = ax + self.margin_left
            start_y = ay + self.margin_top + self.baseline_offset
        else:
            start_x = self.x
            start_y = self.y + self.baseline_offset

        y = start_y
        for surf in (self._cache_surfaces or []):
            screen.blit(surf, (start_x, y))
            y += self._line_height + self.line_spacing

        return self.done


def _wrap_text(text: str, font: pygame.font.Font, max_w: int) -> list[str]:
    """Greedy wrap on spaces, preserving explicit newlines."""
    lines: list[str] = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else (cur + " " + w)
            if font.size(trial)[0] <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # word itself longer than max_w? hard-break it
                while font.size(w)[0] > max_w and len(w) > 1:
                    # binary chop to find longest prefix that fits
                    lo, hi = 1, len(w)
                    while lo < hi:
                        mid = (lo + hi + 1) // 2
                        if font.size(w[:mid])[0] <= max_w: lo = mid
                        else: hi = mid - 1
                    lines.append(w[:lo])
                    w = w[lo:]
                cur = w
        lines.append(cur)
    return lines


# ---------- Button ----------
class Button:
    def __init__(self, text: Union[str, pygame.Surface], rect: Union[pygame.Rect, Tuple[int,int,int,int]], *, font_path: Optional[str] = None, size: int = 24, text_color: Tuple[int,int,int]=(0,0,0), bg: Optional[Union[Tuple[int,int,int], pygame.Surface]]=(220,220,220), hover_bg: Optional[Union[Tuple[int,int,int], pygame.Surface]]=(200,200,200), pressed_bg: Optional[Union[Tuple[int,int,int], pygame.Surface]]=(180,180,180), disabled_bg: Optional[Union[Tuple[int,int,int], pygame.Surface]]=(160,160,160), border_radius: int = 8, on_click=None, on_hover=None, hover_mode="enter", on_leave=None):
        self.rect = pygame.Rect(rect)
        self.font_path = font_path; self.size = size; self.font = mkfont(font_path, size)
        self.text_color = text_color
        self.text = text
        self.text_surf = text.convert_alpha() if isinstance(text, pygame.Surface) else self.font.render(str(text), True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)
        self.bg = bg; self.hover_bg = hover_bg if hover_bg is not None else bg
        self.pressed_bg = pressed_bg if pressed_bg is not None else self.hover_bg
        self.disabled_bg = disabled_bg if disabled_bg is not None else bg
        self.border_radius = border_radius
        self.enabled = True; self.visible = True
        self._hover = False; self._pressed = False
        self.on_click = on_click; self.last_click_result = None
        self.on_hover = on_hover; self.last_hover_result = None; self.on_leave = on_leave; self._hover_mode = hover_mode
        self._scale_cache: dict[tuple[int,int,int], pygame.Surface] = {}

    def _blit_bg(self, surf: pygame.Surface, bg_any) -> None:
        if bg_any is None: return
        if isinstance(bg_any, tuple):
            if self.border_radius:
                pygame.draw.rect(surf, bg_any, self.rect, border_radius=self.border_radius)
            else:
                surf.fill(bg_any, self.rect)
            return
        if isinstance(bg_any, pygame.Surface):
            key = (id(bg_any), self.rect.w, self.rect.h)
            scaled = self._scale_cache.get(key)
            if scaled is None:
                scaled = pygame.transform.smoothscale(bg_any, (self.rect.w, self.rect.h)).convert_alpha()
                self._scale_cache[key] = scaled
            surf.blit(scaled, self.rect.topleft)

    def set_text(self, text: Union[str, pygame.Surface], alignPos: str = "center", container: Optional[pygame.Rect] = None, margin: int = 0) -> None:
        self.text = text
        self.text_surf = text.convert_alpha() if isinstance(text, pygame.Surface) else self.font.render(str(text), True, self.text_color)
        anchor_source = container if container is not None else self.text_rect
        if alignPos not in _VALID_ANCHORS: alignPos = "center"
        pt = getattr(anchor_source, alignPos)
        if alignPos.endswith("left"): pt = (pt[0] + margin, pt[1])
        elif alignPos.endswith("right"): pt = (pt[0] - margin, pt[1])
        self.text_rect = self.text_surf.get_rect(**{alignPos: pt})

    def set_font(self, *, font_path: Optional[str] = None, size: Optional[int] = None) -> None:
        if font_path is not None: self.font_path = font_path
        if size is not None: self.size = size
        self.font = mkfont(self.font_path, self.size)
        self.set_text(self.text)

    def set_visible(self, vis: bool) -> None:
        self.visible = vis

    def set_position(self, topleft: Tuple[int,int]) -> None:
        self.rect.topleft = topleft
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def tick_hover(self):
        was = self._hover
        self._hover = self.rect.collidepoint(pygame.mouse.get_pos())
        if not self._hover and was:
            self.last_hover_result = None
            if getattr(self, "on_leave", None):
                try: self.on_leave()
                except TypeError: self.on_leave(self)

    def set_enabled(self, enabled: bool) -> None:
        if self.enabled == enabled: return
        self.enabled = enabled
        if not enabled:
            if self._hover:
                self._hover = False; self.last_hover_result = None
                if getattr(self, "on_leave", None):
                    try: self.on_leave()
                    except TypeError: self.on_leave(self)
            self._pressed = False

    def handle_event(self, event):
        if not self.enabled: return
        if event.type == pygame.MOUSEMOTION:
            was = self._hover
            self._hover = self.rect.collidepoint(event.pos)
            if self._hover and not was and self.on_hover and self._hover_mode == "enter":
                self.last_hover_result = self.on_hover()
            if self._hover and self.on_hover and self._hover_mode != "enter":
                self.last_hover_result = self.on_hover()
            if not self._hover and was:
                self.last_hover_result = None
                if getattr(self, "on_leave", None):
                    try: self.on_leave()
                    except TypeError: self.on_leave(self)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.last_click_result = self.on_click()
            self._pressed = False

    def draw(self, surf: pygame.Surface) -> None:
        if not self.visible: return
        bg_any = self.bg
        if not self.enabled: bg_any = self.disabled_bg
        elif self._pressed: bg_any = self.pressed_bg
        elif self._hover: bg_any = self.hover_bg
        self._blit_bg(surf, bg_any)
        surf.blit(self.text_surf, self.text_rect)