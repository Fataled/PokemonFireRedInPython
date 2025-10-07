import pygame
from typing import Tuple, Set

__all__ = ["run_overworld", "refresh_npc_visibility", "cam_chunk"]

def cam_chunk(rect: pygame.Rect, size: int = 128) -> Tuple[int, int]:
    """Coarse grid cell for quick culling."""
    return rect.x // size, rect.y // size


def _ensure_state(gs) -> None:
    """Initialize visibility-tracking fields once."""
    if not hasattr(gs, "visible_npc_ids"):
        gs.visible_npc_ids: Set[int] = set()
    if not hasattr(gs, "last_map"):
        gs.last_map = None
    if not hasattr(gs, "last_cam_chunk"):
        gs.last_cam_chunk = None

def _is_enabled(n) -> bool:
    f = getattr(n, "enabled", None)
    return f() if callable(f) else bool(f)

def _set_enabled(n, val: bool) -> None:
    if val:
        if callable(getattr(n, "enable", None)):
            n.enable()
        else:
            setattr(n, "enabled", True)
    else:
        if callable(getattr(n, "disable", None)):
            n.disable()
        else:
            setattr(n, "enabled", False)


def refresh_npc_visibility(gs, cam, pad: int = 128) -> None:
    """Get the current NPCs that need to be visible."""
    GL = gs.GL
    view = cam.inflate(pad * 2, pad * 2)  # preload margin around camera

    player = getattr(GL, "player", None)

    for n in GL.NPCs:
        if n is player:
            continue  # never disable the player

        same_map = (getattr(n, "mapID", None) == GL.currMap)
        in_view = same_map and n.rect.colliderect(view)

        # Optional: keep busy NPCs always enabled (e.g., in dialogue/animation)
        if getattr(n, "busy", False):
            in_view = True

        if in_view != _is_enabled(n):
            _set_enabled(n, in_view)


def run_overworld(gs) -> None:
    GL = gs.GL
    screen = gs.screen
    audio = gs.audio

    GL.track = GL.currMap
    audio.playBGMusic(GL.track)

    cam = GL.camera_rect_centered_on(
        GL.player.rect.center,
        pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
        screen.get_width(), screen.get_height(), GL.zoom
    )

    refresh_npc_visibility(gs, cam)
    GL.BG = GL.Map_Link[GL.currMap]

    view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)
    view.blit(GL.BG, (0, 0), area=cam)

    visible_npcs = [
        n for n in GL.NPCs
        if getattr(n, "enabled", False)
        and getattr(n, "mapID", None) == GL.currMap
        and n.rect.colliderect(cam)
    ]

    to_draw = [GL.player] + visible_npcs

    for PkMn in gs.bnk.player.party:
        if PkMn is None:
            continue
        PkMn.sync_level()
        PkMn.evolvePkMn()

    for ent in sorted(to_draw, key=lambda s: s.rect.bottom):
        view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y - cam.y))

    # draw to the main screen, but DO NOT FLIP HERE
    screen.fill((0, 0, 0))
    pygame.transform.scale(view, (screen.get_width(), screen.get_height()), screen)
    # <-- removed pygame.display.flip()

