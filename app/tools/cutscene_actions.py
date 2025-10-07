from __future__ import annotations

import math
from typing import Callable, List, Any

import pygame

#===========================================================================================================
#This entire file is quite self explanitory however to put it simply its the building blocks for cutscenes
#===========================================================================================================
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
    def is_finished(self) -> bool:
        return bool(getattr(self, "_finished", False))

# ---- Composition ----
class Text(Action):
    blocking = True
    def __init__(self, content: str):
        self.content = content

    def start(self, gs):
        csui = getattr(gs, "csui", None)
        if csui is None:
            raise RuntimeError("No CutsceneTextUI found on gs.csui")
        csui._begin_text_line(self.content, pygame.time.get_ticks())

    def update(self, gs, dt, now):
        csui = gs.csui
        if getattr(gs, "cutscene_pause_text", False):
            csui._draw_text_frame(gs.screen, now, force_draw=True)
            return False
        # advance typewriter; True when this line is done
        return csui._update_text(now)

    def handle_event(self, gs, event):
        if getattr(gs, "cutscene_pause_text", False):
            return
        gs.csui._text_handle_input(event, pygame.time.get_ticks())

    def draw(self, gs, surf):
        gs.csui._draw_text_frame(surf, pygame.time.get_ticks(), force_draw=False)


class _Noop(Action):
    blocking = False
    def start(self, gs): ...
    def update(self, gs, dt, now): return True

class Sequence(Action):
    def __init__(self, actions):
        self.actions = list(actions)
        self.idx = 0
        self._finished = False

    def _cur(self):
        if 0 <= self.idx < len(self.actions):
            return self.actions[self.idx]
        return _Noop()

    def start(self, gs):
        self.idx = 0
        self._finished = False
        if not self.actions:
            self._finished = True
            return
        self._cur().start(gs)

    def update(self, gs, dt, now):
        if self._finished:
            return True
        cur = self._cur()
        if cur.update(gs, dt, now):
            self.idx += 1
            if self.idx >= len(self.actions):
                self._finished = True
                return True
            self._cur().start(gs)
        return False

    def handle_event(self, gs, e):
        if not self._finished:
            self._cur().handle_event(gs, e)

    def draw(self, gs, surf):
        if not self._finished:
            self._cur().draw(gs, surf)


class Parallel(Action):
    def __init__(self, actions):
        self.actions = list(actions)
        self._finished = False
    def start(self, gs):
        self._finished = False
        for a in self.actions:
            a._finished = False
            a.start(gs)
    def update(self, gs, dt, now):
        if self._finished:
            return True
        for a in self.actions:
            if not getattr(a, "_finished", False):
                if a.update(gs, dt, now):
                    a._finished = True
        self._finished = all(a._finished or not a.blocking for a in self.actions)
        return self._finished
    def handle_event(self, gs, e):
        if not self._finished:
            for a in self.actions:
                if not getattr(a, "_finished", False):
                    a.handle_event(gs, e)
    def draw(self, gs, surf):
        if not self._finished:
            for a in self.actions:
                if not getattr(a, "_finished", False):
                    a.draw(gs, surf)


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
                    self.npc.mapID = ''
                except TypeError:
                    self.npc.disable()
                    self.npc.mapID = ''
            else:
                setattr(self.npc, "enabled", False)
                setattr(self.npc, "visible", False)

        self._done = True  # we finish immediately

    def update(self, gs, dt_ms, now_ms):
        return self._done  # instant action

class BlockPlayer(Action):
    def update(self, gs, dt, now):
        gs.flags["cutscene_lock"] = True
        gs.GL.player.disable()
        return True

class UnblockPlayer(Action):
    def update(self, gs, dt, now):
        gs.flags["cutscene_lock"] = False
        gs.GL.player.enable()
        return True

# --- MoveNPC: robust path follower ----------------------------------------
# paste below your other actions; assumes `Action` base class exists.

import math
import pygame

def _vec_toward(ax: float, ay: float, bx: float, by: float):
    dx, dy = bx - ax, by - ay
    dist = math.hypot(dx, dy)
    if dist == 0:
        return pygame.Vector2(0, 0), 0.0
    return pygame.Vector2(dx / dist, dy / dist), dist

def _dir_from_vec(x: float, y: float) -> str:
    # dominant axis wins; ties bias vertical for consistency
    if abs(x) >= abs(y):
        return "right" if x > 0 else "left"
    return "down" if y > 0 else "up"

def _probe_blockers(npc, dx_px: int, dy_px: int):
    """
    Peek one pixel step and report blockers separately.
    Returns (world_blocked, char_blocked).
    """
    test_rect = npc.rect.move(dx_px, dy_px)
    # world/tile
    world = False
    if not getattr(npc, "_ignore_world", False):
        world = npc.feet_blocked_fn(npc._feet_from_rect(test_rect))
    # character feet
    chars = False
    if not getattr(npc, "_ignore_chars", False):
        chars = npc._feet_blocked_by_chars(test_rect)
    return world, chars


class MoveNPC(Action):
    """
    Robust path follower using Character.drive_by_ai().
    Adds:
      - dt recovery (handles dt==0 gracefully)
      - directional facing on-the-fly + at node transitions
      - blocker probing (separates world tiles vs. character feet)
      - stuck detection via actual displacement
      - near-node auto-snap (configurable)
      - one-tick ghost unstick (optionally bypass world+chars)
      - last-resort forced pixel step (optional)
      - final facing/idle enforcement, with explicit idle frame idx
      - AI-driving guard so Character.update() won't stomp final idle
    """

    blocking: bool = True

    def __init__(
        self,
        npc_ref,
        path,
        speed: float = 120.0,
        blocking: bool = True,
        *,
        snap_eps: float = 1.0,            # if within max(step, snap_eps): arrive this tick
        stuck_px_thresh: float = 0.5,     # < this many px moved → considered stuck
        stuck_ms_limit: int = 250,        # after this many ms stuck → try to unstick
        unstick_snap_px: float = 6.0,     # if within this to node → snap to node
        allow_ghost_last: bool = True,    # allow a one-tick ghost to unstick
        ignore_tiles: bool = False,       # start with tiles ignored? (default False)
        ignore_chars: bool = False,       # start with char-feet ignored?
        end_face: str | None = "auto",    # "up"/"down"/"left"/"right"/"auto"/None
        idle_frame_idx: int | None = 0,   # frame index for idle (None=keep current)
        force_step_px: int = 4,           # final resort forced pixels when ghost fails (0=disable)
        debug: bool = False,
    ):
        self.npc_ref = npc_ref
        self.path = list(path)
        self.speed = float(speed)
        self.blocking = bool(blocking)

        # behavior knobs
        self.snap_eps = float(snap_eps)
        self.stuck_px_thresh = float(stuck_px_thresh)
        self.stuck_ms_limit = int(stuck_ms_limit)
        self.unstick_snap_px = float(unstick_snap_px)
        self.allow_ghost_last = bool(allow_ghost_last)
        self.ignore_tiles = bool(ignore_tiles)
        self.ignore_chars = bool(ignore_chars)
        self.end_face = end_face
        self.idle_frame_idx = idle_frame_idx
        self.force_step_px = int(force_step_px)
        self.debug = bool(debug)

        # runtime
        self.npc = None
        self._prev_ignore_world = None
        self._prev_ignore_chars = None
        self._stuck_ms = 0
        self._last_move_dir = None
        self._last_now = None
        self._last_reported_pos = None
        self._arrived_idle_done = False

    # --- lifecycle ---------------------------------------------------------

    def start(self, gs):
        self.npc = _resolve_npc(gs, self.npc_ref)
        if self.npc is None or not hasattr(self.npc, "rect"):
            raise RuntimeError(f"MoveNPC: could not resolve NPC from {self.npc_ref!r} or NPC has no rect")

        # stash & apply ghost flags
        self._prev_ignore_world = getattr(self.npc, "_ignore_world", False)
        self._prev_ignore_chars = getattr(self.npc, "_ignore_chars", False)
        self.npc._ignore_world = self.ignore_tiles
        self.npc._ignore_chars = self.ignore_chars

        # prevent Character.update from re-driving anims this frame
        setattr(self.npc, "_ai_driven", True)

        # reset runtime bookkeeping
        self._stuck_ms = 0
        self._last_now = None
        self._last_reported_pos = self.npc.rect.topleft
        self._arrived_idle_done = False

    def _finish(self, now_ms: int):
        # restore ignore flags
        self.npc._ignore_world = self._prev_ignore_world
        self.npc._ignore_chars = self._prev_ignore_chars

        # choose final facing
        if self.end_face in ("up", "down", "left", "right"):
            final_dir = self.end_face
        elif self.end_face == "auto" and self._last_move_dir:
            final_dir = self._last_move_dir
        else:
            final_dir = getattr(self.npc, "_last_dir", "down")

        self.npc._last_dir = final_dir
        # hard stop to idle frame
        if hasattr(self.npc, "stop_motion"):
            self.npc.stop_motion(now_ms, idle_frame_idx=self.idle_frame_idx)
        else:
            # fallback if stop_motion isn't available
            self.npc._carry = pygame.Vector2(0, 0)
            if hasattr(self.npc, "_set_state"):
                self.npc._set_state(final_dir, now_ms)
            self.npc.frame_i = 0 if self.idle_frame_idx is None else self.idle_frame_idx
            self.npc.image = self.npc.anims[self.npc.state][self.npc.frame_i]
            self.npc.mask = pygame.mask.from_surface(self.npc.image)

        # release AI control
        setattr(self.npc, "_ai_driven", False)

    # --- helpers -----------------------------------------------------------

    def _attempt_move(self, vel_vec: pygame.Vector2, dt_s: float, now_ms: int) -> float:
        """Drive once and return euclidean pixels moved this tick."""
        before = self.npc.rect.topleft
        self.npc.drive_by_ai(vel_vec, dt_s, now_ms)
        after = self.npc.rect.topleft
        return math.hypot(after[0] - before[0], after[1] - before[1])

    def _prime_next_facing(self, cur_xy: tuple[int,int], next_xy: tuple[int,int]):
        (cx, cy), (nx, ny) = cur_xy, next_xy
        ndir = _dir_from_vec(nx - cx, ny - cy)
        self._last_move_dir = ndir
        self.npc._last_dir = ndir  # so the first frame toward next node faces right

    # --- main update -------------------------------------------------------

    def update(self, gs, dt_ms: int, now_ms: int) -> bool:
        # dt recovery
        if dt_ms is None or dt_ms <= 0:
            if self._last_now is not None and now_ms is not None and now_ms > self._last_now:
                dt_ms = now_ms - self._last_now
            else:
                dt_ms = 16
        self._last_now = now_ms
        dt_s = dt_ms / 1000.0

        # already done?
        if not self.path:
            if not self._arrived_idle_done:
                self._finish(now_ms)
                self._arrived_idle_done = True
            return True

        # target + vector
        tx, ty = self.path[0]
        cx, cy = self.npc.rect.center
        dir_norm, dist = _vec_toward(cx, cy, tx, ty)
        self._last_move_dir = _dir_from_vec(dir_norm.x, dir_norm.y)
        step_px = self.speed * dt_s

        # arrival window (clamp final step)
        if dist <= max(step_px, self.snap_eps):
            if dist > 0:
                vel = dir_norm * min(self.speed, dist / max(dt_s, 1e-6))
                _ = self._attempt_move(vel, dt_s, now_ms)

            # snap to exact node
            self.npc.rect.center = (int(tx), int(ty))
            self.npc.pos.update(self.npc.rect.topleft)

            # pop node
            prev = (tx, ty)
            self.path.pop(0)
            self._stuck_ms = 0

            # if more nodes, prime facing toward the next immediately
            if self.path:
                self._prime_next_facing(prev, self.path[0])
                return False

            # last node: finish (idle + final facing)
            self._finish(now_ms)
            return True

        # cruising toward target
        vel = dir_norm * self.speed
        moved = self._attempt_move(vel, dt_s, now_ms)

        # external reset detector
        if self.debug:
            after = self.npc.rect.topleft
            if moved > 0 and after == self._last_reported_pos:
                print(f"[MoveNPC] WARNING reset? npc={self.npc.id or self.npc.name} pos stuck at {after}")
            self._last_reported_pos = after

        # stuck?
        if moved < self.stuck_px_thresh:
            self._stuck_ms += dt_ms

            # near enough? snap
            if dist <= self.unstick_snap_px:
                self.npc.rect.center = (int(tx), int(ty))
                self.npc.pos.update(self.npc.rect.topleft)
                prev = (tx, ty)
                self.path.pop(0)
                if not self.path:
                    self._finish(now_ms)
                    return True
                self._prime_next_facing(prev, self.path[0])
                self._stuck_ms = 0
                return False

            # emit blocker info
            if self.debug:
                px = int(math.copysign(1, vel.x)) if vel.x else 0
                py = int(math.copysign(1, vel.y)) if vel.y else 0
                wblk, cblk = _probe_blockers(self.npc, px, py)
                print(f"[MoveNPC] STUCK npc={self.npc.id or self.npc.name} "
                      f"dt={dt_ms}ms dist={dist:.2f} step={step_px:.2f} "
                      f"wblk={wblk} cblk={cblk} pos={self.npc.rect.center} -> tgt={(tx,ty)}")

            # after grace: one-tick ghost to unstick
            if self._stuck_ms >= self.stuck_ms_limit and self.allow_ghost_last and not self.npc._ignore_world:
                old_w, old_c = self.npc._ignore_world, self.npc._ignore_chars
                self.npc._ignore_world, self.npc._ignore_chars = True, True
                try:
                    moved2 = self._attempt_move(vel, dt_s, now_ms)
                    if self.debug:
                        print(f"[MoveNPC] ghosted step moved={moved2:.2f}")
                finally:
                    self.npc._ignore_world, self.npc._ignore_chars = old_w, old_c
                self._stuck_ms = 0

                # last resort: force step (proves external reset if it still doesn't stick)
                if moved2 < self.stuck_px_thresh and self.force_step_px > 0:
                    fx = int(dir_norm.x * self.force_step_px)
                    fy = int(dir_norm.y * self.force_step_px)
                    self.npc.rect.move_ip(fx, fy)
                    self.npc.pos.update(self.npc.rect.topleft)
                    if self.debug:
                        print(f"[MoveNPC] forced step ({fx},{fy}) -> {self.npc.rect.center}")
        else:
            self._stuck_ms = 0

        return False

class CutsceneTextUI:
    """
    Draws your provided box image at box_pos, positions AnimatedLabel inside,
    optionally wraps text to max_text_width by inserting '\\n'.
    Works with an AnimatedLabel that exposes:
      - set_text(text) or setText(text)
      - reset(now_ms)        (optional)
      - finish(now_ms)       (optional, for fast-forward)
      - animateText(surface, now_ms)   (draws + advances reveal)
      - attributes x, y      (draw position)
      - optional .finished   (bool) or .is_finished()
    """
    def __init__(
        self,
        label,
        box_surf: pygame.Surface,
        box_pos: tuple[int, int],
        text_inset: tuple[int, int] = (12, 10),
        wrap_font_path: str | None = None,
        wrap_font_size: int = 12,
        max_text_width: int | None = None,
        enable_wrap: bool = True,
    ):
        self.label = label
        self.box_surf = box_surf
        self.box_pos = box_pos
        self.inset_x, self.inset_y = text_inset
        self.enable_wrap = enable_wrap
        self.max_text_width = max_text_width
        self._force_done = False
        self._start_ms = 0
        self._text = ""

        self._wrap_font = None
        if enable_wrap and wrap_font_path and max_text_width:
            self._wrap_font = pygame.font.Font(wrap_font_path, wrap_font_size)

        # compute text origin in screen coords
        self.text_pos = (box_pos[0] + self.inset_x, box_pos[1] + self.inset_y)

    # -------- helpers
    def _set_label_text(self, text: str, now_ms: int):
        # move label into position inside the box
        if hasattr(self.label, "x"): self.label.x = self.text_pos[0]
        if hasattr(self.label, "y"): self.label.y = self.text_pos[1]

        # set text using whichever API exists
        if hasattr(self.label, "set_text"):
            self.label.set_text(text)
        elif hasattr(self.label, "setText"):
            self.label.setText(text)
        else:
            # last resort: assign attribute if your class allows it
            setattr(self.label, "text", text)

        # reset animation if supported
        if hasattr(self.label, "reset"):
            self.label.reset(now_ms)

    def _wrap_text(self, text: str) -> str:
        if not self.enable_wrap or not self._wrap_font or not self.max_text_width:
            return text
        # greedy word wrap using font.size for pixel width
        words = text.split(" ")
        lines, cur = [], ""
        for w in words:
            test = w if not cur else (cur + " " + w)
            if self._wrap_font.size(test)[0] <= self.max_text_width:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                # if single word too long, hard-break it
                if self._wrap_font.size(w)[0] > self.max_text_width:
                    remaining = w
                    while remaining and self._wrap_font.size(remaining)[0] > self.max_text_width:
                        # find largest prefix that fits
                        lo, hi, fit = 1, len(remaining), 1
                        while lo <= hi:
                            mid = (lo + hi) // 2
                            if self._wrap_font.size(remaining[:mid])[0] <= self.max_text_width:
                                fit = mid; lo = mid + 1
                            else:
                                hi = mid - 1
                        lines.append(remaining[:fit])
                        remaining = remaining[fit:]
                    cur = remaining
                else:
                    cur = w
        if cur:
            lines.append(cur)
        return "\n".join(lines)

    def _label_finished(self) -> bool:
        if hasattr(self.label, "finished"):
            return bool(self.label.finished)
        if hasattr(self.label, "is_finished"):
            return bool(self.label.is_finished())
        # if we can't tell, rely on user fast-forward only
        return self._force_done

    # -------- API used by Text action
    def _begin_text_line(self, text: str, now_ms: int):
        self._text = text or ""
        txt = self._wrap_text(self._text)
        self._set_label_text(txt, now_ms)
        self._force_done = False
        self._start_ms = now_ms

    def _update_text(self, now_ms: int) -> bool:
        # If label exposes finished flags, use them; else gate on manual fast-forward.
        if self._force_done:
            return True
        return self._label_finished()

    def _text_handle_input(self, event, now_ms: int):
        if event.type == pygame.KEYDOWN:
            if hasattr(self.label, "finish"):
                self.label.finish(now_ms)
            self._force_done = True

    def _draw_text_frame(self, canvas: pygame.Surface, now_ms: int, force_draw: bool = False):
        # draw the box image first
        canvas.blit(self.box_surf, self.box_pos)
        # let the label draw itself (and advance animation)
        if hasattr(self.label, "animateText"):
            self.label.animateText(canvas, now_ms)
        elif hasattr(self.label, "draw"):
            self.label.draw(canvas)  # if your draw needs x,y it should read label.x/label.y
