from __future__ import annotations

import math
from typing import Callable, List, Any

import pygame


def _resolve_npc(gs, ref):
    # object already?
    if hasattr(ref, "rect") and hasattr(ref, "image"):
        return ref

    GL = gs.GL
    for lst in (getattr(GL, "NPCs", []), getattr(GL, "Entities", [])):
        for n in lst:
            if getattr(n, "id", None) == ref:   return n
            if getattr(n, "name", None) == ref: return n
            # allow matching by trainer object
            if getattr(n, "trainer", None) is ref: return n
    return None


class Action:
    """Base Action: start/update(dt, now)->done, handle_event(event), draw(canvas)."""
    blocking: bool = True  # if True, this action must finish before Sequence advances

    def start(self, gs): ...
    def update(self, gs, dt_ms: int, now_ms: int) -> bool: return True
    def handle_event(self, gs, event): ...
    def draw(self, gs, surface): ...

# ---- Composition ----

class Text(Action):
    """Show a dialogue line with typewriter; respects min_wait and pause flags."""
    blocking = True
    def __init__(self, content: str): self.content = content
    def start(self, gs):
        cs = gs.cutscene
        cs._begin_text_line(self.content, pygame.time.get_ticks())
    def update(self, gs, dt, now):
        cs = gs.cutscene
        # While paused, keep drawing full current frame, but don't advance timers
        if getattr(gs, "cutscene_pause_text", False):
            cs._draw_text_frame(cs.canvas, now, force_draw=True)
            return False
        return cs._update_text(now)
    def handle_event(self, gs, event):
        cs = gs.cutscene
        if getattr(gs, "cutscene_pause_text", False): return
        cs._text_handle_input(event, pygame.time.get_ticks())


class Sequence(Action):
    def __init__(self, actions: List[Action]): self.actions = list(actions); self.idx = 0
    def start(self, gs): self.idx = 0;  self._cur().start(gs)
    def _cur(self): return self.actions[self.idx]
    def update(self, gs, dt, now):
        cur = self._cur()
        if cur.update(gs, dt, now):
            self.idx += 1
            if self.idx >= len(self.actions): return True
            self._cur().start(gs)
        return False
    def handle_event(self, gs, e): self._cur().handle_event(gs, e)
    def draw(self, gs, surf): self._cur().draw(gs, surf)

class Parallel(Action):
    """Run many; completes when all complete. Non-blocking child supported."""
    def __init__(self, actions: List[Action]): self.actions = list(actions)
    def start(self, gs): [a.start(gs) for a in self.actions]
    def update(self, gs, dt, now):
        done_any = []
        for a in self.actions:
            if not getattr(a, "_finished", False):
                if a.update(gs, dt, now):
                    a._finished = True
            done_any.append(getattr(a, "_finished", False) or not a.blocking)
        # finish when all blocking actions are finished
        for a in self.actions:
            if a.blocking and not getattr(a, "_finished", False):
                return False
        return True
    def handle_event(self, gs, e):
        for a in self.actions: a.handle_event(gs, e)
    def draw(self, gs, surf):
        for a in self.actions: a.draw(gs, surf)

# ---- Control / flow ----

class Run(Action):
    blocking = False
    def __init__(self, fn: Callable[[Any], None]): self.fn = fn; self._done=False
    def start(self, gs): self.fn(gs); self._done=True
    def update(self, gs, dt, now): return self._done

class Wait(Action):
    def __init__(self, ms: int): self.ms = ms; self.t=0
    def start(self, gs): self.t = 0
    def update(self, gs, dt, now): self.t += dt; return self.t >= self.ms

_NOT_SET = object()

class WaitForFlag(Action):
    def __init__(self, name: str, value=_NOT_SET, predicate=None):
        """
        - If predicate is given, we finish when predicate(cur_value) is truthy.
        - Else if value is provided (not _NOT_SET), we finish when cur_value == value.
        - Else (default), we finish when cur_value is truthy.
        """
        self.name = name
        self.value = value
        self.predicate = predicate

    def update(self, gs, dt, now):
        # get the flag safely whether you use gs.flags or gs.get_flag()
        if hasattr(gs, "flags"):
            cur = gs.flags.get(self.name)
        elif hasattr(gs, "get_flag"):
            cur = gs.get_flag(self.name)
        else:
            cur = None

        if self.predicate is not None:
            return bool(self.predicate(cur))

        if self.value is not _NOT_SET:
            return cur == self.value

        # default: any truthy value
        return bool(cur)


class PauseText(Action):
    blocking = False
    def start(self, gs): gs.cutscene_pause_text = True

class ResumeText(Action):
    blocking = False
    def start(self, gs): gs.cutscene_pause_text = False

class OpenUI(Action):
    """Call an opener that will eventually set a flag / invoke a callback."""
    blocking = False
    def __init__(self, opener: Callable[[Any], None]): self.opener=opener; self._started=False
    def start(self, gs):
        if not self._started:
            self._started = True
            self.opener(gs)
    def update(self, gs, dt, now): return True  # control resumes via flags / other actions

# ---- Game-specific examples (adapt to your engine) ----

class MoveNPC(Action):
    """
    Move an NPC along a world-space path of (x, y) points at `speed` pixels/sec.
    Accepts either an NPC object or a string id/name.
    """
    def __init__(self, npc_ref, path, speed=120.0, blocking=True):
        self.npc_ref = npc_ref
        self.path = list(path)
        self.speed = float(speed)  # pixels per second
        self.blocking = blocking  # <-- new
        self.npc = None

    def start(self, gs):
        self.npc = _resolve_npc(gs, self.npc_ref)
        if self.npc is None:
            raise RuntimeError(f"MoveNPC: could not resolve NPC from {self.npc_ref!r}")
        # ensure we have a working position (use rect.center as the motion point)
        if not hasattr(self.npc, "rect"):
            raise RuntimeError("MoveNPC: NPC has no rect")

    def update(self, gs, dt_ms: int, now_ms: int) -> bool:
        if not self.path:
            return True  # done

        tx, ty = self.path[0]
        cx, cy = self.npc.rect.center

        dx, dy = tx - cx, ty - cy
        dist = math.hypot(dx, dy)
        step = self.speed * (dt_ms / 1000.0)

        if dist <= step or dist < 1.0:
            # snap to node and pop it
            self.npc.rect.center = (int(tx), int(ty))
            self.path.pop(0)
            return not self.path
        else:
            nx = cx + dx / dist * step
            ny = cy + dy / dist * step
            self.npc.rect.center = (int(nx), int(ny))
            return False


class CameraTo(Action):
    def __init__(self, xy: tuple[int,int], duration_ms: int=600):
        self.xy = xy; self.dur = duration_ms; self.t=0; self.start_xy=None
    def start(self, gs): self.t=0; self.start_xy = tuple(gs.camera.pos)
    def update(self, gs, dt, now):
        self.t += dt
        a = min(1.0, self.t / self.dur)
        sx, sy = self.start_xy
        dx, dy = self.xy
        gs.camera.pos = (sx + (dx-sx)*a, sy + (dy-sy)*a)
        return a >= 1.0

class TextDyn(Action):
    """Formats the line at start-time via a function that receives gs."""
    def __init__(self, fn): self.fn = fn; self._text = None; self._inner = None
    def start(self, gs):
        self._text = str(self.fn(gs))
        self._inner = Text(self._text)
        self._inner.start(gs)
    def update(self, gs, dt, now): return self._inner.update(gs, dt, now)
    def handle_event(self, gs, e): self._inner.handle_event(gs, e)
    def draw(self, gs, surf): self._inner.draw(gs, surf)

class NPCState(Action):
    """
    Toggle an NPC's enabled/visible state once.
    npc_ref: id/name or object
    showNPC: True -> enable/show, False -> disable/hide
    """
    def __init__(self, npc_ref, showNPC: bool):
        self.npc_ref = npc_ref
        self.showNPC = bool(showNPC)
        self.npc = None
        self._done = False
    # If you want this to never block Parallel(), set:
    blocking = False  # optional — Sequence will still proceed since we finish instantly

    def start(self, gs):
        self.npc = _resolve_npc(gs, self.npc_ref)
        if self.npc is None:
            raise RuntimeError(f"NPCState: could not resolve NPC from {self.npc_ref!r}")

        if self.showNPC:
            # prefer explicit API if present
            if hasattr(self.npc, "enable"):
                self.npc.enable()
            else:
                setattr(self.npc, "enabled", True)
                setattr(self.npc, "visible", True)
        else:
            if hasattr(self.npc, "disable"):
                # keep your signature if you rely on it
                try:
                    self.npc.disable(True, True)
                except TypeError:
                    self.npc.disable()
            else:
                setattr(self.npc, "enabled", False)
                setattr(self.npc, "visible", False)

        self._done = True  # we finish immediately

    def update(self, gs, dt_ms, now_ms):
        return self._done  # instant actio