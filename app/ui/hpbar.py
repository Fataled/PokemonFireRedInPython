import pygame


RED = (237, 28, 36)
YELLOW = (255, 211, 67)
GREEN = (34, 177, 76)


_def_shade = lambda c, a=40: (min(c[0]+a,255), min(c[1]+a,255), min(c[2]+a,255))
_def_dark = lambda c, a=40: (max(c[0]-a,0), max(c[1]-a,0), max(c[2]-a,0))


def _lerp_color(a,b,t:float):
    return int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t)


def hp_color(pct: float):
    pct = max(0.0, min(1.0, pct))
    if pct < 0.5:
        return _lerp_color(RED, YELLOW, pct/0.5)
    return _lerp_color(YELLOW, GREEN, (pct-0.5)/0.5)


def draw_hp_fill(surf, rect, hp, max_hp, *, glossy=True, segmented=False):
    x, y, w, h = rect
    if w <= 0 or h <= 0 or max_hp <= 0:
        return
    pct = max(0.0, min(1.0, hp / float(max_hp)))
    fill_w = int(w * pct)
    if fill_w <= 0:
        return
    base = hp_color(pct)
    pygame.draw.rect(surf, base, (x, y, fill_w, h))
    if glossy and h >= 3:
        pygame.draw.line(surf, _def_shade(base, 55), (x, y), (x + fill_w - 1, y))
        pygame.draw.line(surf, _def_dark(base, 55), (x, y + h - 1), (x + fill_w - 1, y + h - 1))
    if segmented and fill_w > 2:
        sep_col = _def_dark(base, 30)
        for sx in range(x + 2, x + fill_w, 2):
            surf.fill(sep_col, (sx, y + 1, 1, max(1, h - 2)))