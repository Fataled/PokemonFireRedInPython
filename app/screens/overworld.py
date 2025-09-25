import pygame


__all__ = ["run_overworld", "refresh_npc_visibility", "cam_chunk"]


def cam_chunk(rect, size=128):
    return rect.x // size, rect.y // size




def refresh_npc_visibility(gs, cam):
    GL = gs.GL
    chunk = cam_chunk(cam)
    if gs.last_map == GL.currMap and gs.last_cam_chunk == chunk:
        return
    gs.last_map = GL.currMap
    gs.last_cam_chunk = chunk


    new_visible = { id(n) for n in GL.NPCs if n.mapID == GL.currMap and n.rect.colliderect(cam) }
    old_visible = gs.visible_npc_ids


    idx = { id(n): n for n in GL.NPCs }
    for nid in (new_visible - old_visible):
        npc = idx[nid]
        if not npc.enabled: npc.enable()
    for nid in (old_visible - new_visible):
        npc = idx[nid]
        if npc.enabled: npc.disable()


    gs.visible_npc_ids = new_visible




def run_overworld(gs):
    GL = gs.GL
    screen = gs.screen


    cam = GL.camera_rect_centered_on(
    GL.player.rect.center, pygame.Rect(0, 0, GL.WORLD_W, GL.WORLD_H),
    screen.get_width(), screen.get_height(), GL.zoom
    )


    refresh_npc_visibility(gs, cam)


    view = pygame.Surface((cam.w, cam.h), pygame.SRCALPHA)
    view.blit(GL.BG, (0, 0), area=cam)


    visible_npcs = [n for n in GL.NPCs if getattr(n, "mapID", None) == GL.currMap and n.rect.colliderect(cam)]
    vis_ids = {id(n) for n in visible_npcs}
    for npc in GL.NPCs:
        should = id(npc) in vis_ids
        if npc.enabled != should:
            npc.enable() if should else npc.disable()


    to_draw = [GL.player] + visible_npcs
    for ent in sorted(to_draw, key=lambda s: s.rect.bottom):
        view.blit(ent.image, (ent.rect.x - cam.x, ent.rect.y - cam.y))


    screen.fill((0,0,0))
    pygame.transform.scale(view, (screen.get_width(), screen.get_height()), screen)
    pygame.display.flip()
