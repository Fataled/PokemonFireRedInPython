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


def refresh_npc_visibility(gs, cam: pygame.Rect) -> None:
    """
    Toggle NPC enable/disable based on camera view & current map.
    Only runs work when either the coarse camera chunk or map changed.
    """
    GL = gs.GL
    _ensure_state(gs)

    chunk = cam_chunk(cam)
    if gs.last_map == GL.currMap and gs.last_cam_chunk == chunk:
        return

    gs.last_map = GL.currMap
    gs.last_cam_chunk = chunk

    # Compute new visible set (IDs) for quick diff
    new_visible: Set[int] = {
        id(n)
        for n in GL.NPCs
        if getattr(n, "mapID", None) == GL.currMap and n.rect.colliderect(cam)
    }
    old_visible: Set[int] = gs.visible_npc_ids

    # Index once for O(1) lookups by id
    idx = {id(n): n for n in GL.NPCs}

    # Newly visible: enable
    for nid in (new_visible - old_visible):
        npc = idx.get(nid)
        if npc and not getattr(npc, "enabled", False):
            npc.enable()

    # No longer visible: disable
    for nid in (old_visible - new_visible):
        npc = idx.get(nid)
        if npc and getattr(npc, "enabled", False):
            npc.disable()

    gs.visible_npc_ids = new_visible


def run_overworld(gs) -> None:
    """
    Render the current map slice (camera) and draw player + visible NPCs,
    sorted by Y for overlap-correct painter’s order.
    """
    GL = gs.GL
    screen = gs.screen

    # Camera positioned & clamped to world bounds
    cam = GL.camera_rect_centered_on(
        GL.player.rect.center,
        pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
        screen.get_width(), screen.get_height(), GL.zoom
    )

    # Update visibility (enables/disables NPCs as needed)
    refresh_npc_visibility(gs, cam)

    # Slice the BG into a view surface
    view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)
    # Blit only camera area (fast if BG is same size as world)
    view.blit(GL.BG, (0, 0), area=cam)

    # Draw entities (player + enabled & visible NPCs), sorted by y
    visible_npcs = [
        n for n in GL.NPCs
        if getattr(n, "enabled", False)
        and getattr(n, "mapID", None) == GL.currMap
        and n.rect.colliderect(cam)
    ]
    to_draw = [GL.player] + visible_npcs

    # Optional: update NPC animations here (n.update(dt)) if you have a clock

    for ent in sorted(to_draw, key=lambda s: s.rect.bottom):
        # Position in camera space
        view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y - cam.y))

    # Present (scale-to-fit handles zoom scaling to screen)
    screen.fill((0, 0, 0))
    pygame.transform.scale(view, (screen.get_width(), screen.get_height()), screen)
    pygame.display.flip()
