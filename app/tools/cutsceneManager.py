import pygame

from app.tools.characterCreator import Character
from app.tools.cutscene_actions import (Action, Sequence, Text)


class CutsceneManager:
    """This builds the set thet the cutscene occurs on"""
    @classmethod
    def make(cls, gs, overlay_path, label, player, script, overlay_pos=(0,293), min_wait_ms=0, auto_advance_ms=None):
        mgr = cls(dialogue_lines=[], overlay_path=overlay_path, player=player, label=label,
                  overlay_pos=overlay_pos, auto_advance_ms=auto_advance_ms, min_wait_ms=min_wait_ms)
        # coerce list to a Sequence if needed
        mgr.script = script if isinstance(script, Action) else Sequence(script)
        gs.cutscene_pause_text = False
        return mgr

    def __init__(self, dialogue_lines, overlay_path, player: Character, label,
                 overlay_pos=(0, 293), auto_advance_ms=None, min_wait_ms=0):
        # --- existing fields (shortened) ---
        self.overlay = pygame.image.load(overlay_path).convert_alpha()
        self.label = label
        ow, oh = self.overlay.get_size()
        self.canvas = pygame.Surface((ow, oh), pygame.SRCALPHA).convert_alpha()

        # anchor the label to the overlay-canvas (0,0) space
        if hasattr(self.label, "set_container"):
            self.label.set_container(pygame.Rect(0, 0, ow, oh), anchor="topleft")
            # nudge position & baseline, adjust wrap
            self.label.set_margins(left=15, top=8, baseline_offset=-2)
            self.label.set_wrap_width(ow - 15 - 14)  # left + right padding
            self.label.line_spacing = 2  # optional
        else:
            # fallback if no container API
            self.label.x = 15
            self.label.y = 8

        self.canvas = pygame.Surface((ow, oh), pygame.SRCALPHA).convert_alpha()
        self.player = player
        self.overlay_pos = overlay_pos
        self.auto_advance_ms = auto_advance_ms
        self.min_wait_ms = int(min_wait_ms)

        # text state
        self.line_started = False
        self.animating = False
        self.done_line = False
        self.time_line_done = None
        self._ready_to_advance = False

        # cutscene flow
        self.finished = False
        self.controls_disabled = False
        self.script: Action = Sequence([Text(t) for t in dialogue_lines])  # default

        # place label inside canvas
        pad_left, pad_top = 10, 30
        if hasattr(self.label, "set_origin"):
            self.label.set_origin(pad_left, pad_top)
        else:
            self.label.x, self.label.y = pad_left, pad_top
        wrap_w = max(10, (ow // 2) - pad_left - 2)
        if hasattr(self.label, "set_wrap_width"): self.label.set_wrap_width(wrap_w)

    # ----- lifecycle -----
    def start(self, now_ms: int):
        self.controls_disabled = True
        # kick off the script
        self.script.start(self.gs)

    # attach gs when created via .make
    @property
    def gs(self):  # small convenience
        # You already stash GameState on creation time in outer code; if not, add mgr.gs = gs right after creation
        # Find caller's 'gs' if not set; or set an attribute on creation in your outer code
        return self._gs
    @gs.setter
    def gs(self, value): self._gs = value

    # ----- text helpers (use your existing label behavior) -----
    def _begin_text_line(self, text: str, now_ms: int):
        self.label.set_text(text)
        if hasattr(self.label, "reset_animation"): self.label.reset_animation(now_ms)
        self.line_started = True; self.animating = True
        self.done_line = False;   self.time_line_done = None
        self._ready_to_advance = (self.min_wait_ms == 0)

    def _draw_text_frame(self, target_surface, now_ms: int, force_draw=False):
        # compose: clear canvas, draw box, draw label current
        self.canvas.fill((0,0,0,0))
        self.canvas.blit(self.overlay, (0,0))
        # animateText should draw current state; if pausing, keep last frame (set force_draw=True to redraw)
        self.label.animateText(self.canvas, now_ms)
        # present
        self.gs.screen.blit(self.canvas, self.overlay_pos)

    def _text_handle_input(self, event, now_ms: int):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z, pygame.K_x):
            if self.animating:
                if hasattr(self.label, "fast_forward"): self.label.fast_forward()
                self.animating = False; self.done_line = True
                self.time_line_done = now_ms
                self._ready_to_advance = (self.min_wait_ms == 0)
            elif self.done_line and self._ready_to_advance:
                # mark as completed; Sequence(Text, …) will move forward on next update tick
                self._force_text_complete = True

    def _update_text(self, now_ms: int) -> bool:
        """Return True when this Text action is finished (incl. min_wait)."""
        # draw current frame
        self._draw_text_frame(self.canvas, now_ms)

        # transition to 'done_line' when typewriter ends
        if self.animating and getattr(self.label, "done", False):
            self.animating = False
            self.done_line = True
            self.time_line_done = now_ms
            self._ready_to_advance = (self.min_wait_ms == 0)

        if self.done_line:
            elapsed = now_ms - (self.time_line_done or now_ms)
            if not self._ready_to_advance and elapsed >= self.min_wait_ms:
                self._ready_to_advance = True

            # auto-advance
            if (self.auto_advance_ms is not None
                and elapsed >= max(self.min_wait_ms, self.auto_advance_ms)):
                return True  # Text action complete

            # manual advance (set by _text_handle_input)
            if getattr(self, "_force_text_complete", False) and self._ready_to_advance:
                self._force_text_complete = False
                return True

            # (optional) draw a continue indicator after ready
            if self._ready_to_advance and self.auto_advance_ms is None:
                if (now_ms // 500) % 2 == 0:
                    font = self.label.font
                    hint = font.render("▼", True, (0,0,0))
                    cw, ch = self.canvas.get_size()
                    self.canvas.blit(hint, (cw - 16, ch - 18))

        return False

    # ----- per-frame entrypoints -----
    def update_and_draw(self, screen: pygame.Surface, now_ms: int, dt_ms: int):
        if self.finished: return
        # let the script tick (it will also draw the text canvas via Text.update)
        if self.script.update(self.gs, dt_ms, now_ms):
            self._finish()

    def handle_input(self, event, now_ms: int):
        if self.finished: return
        self.script.handle_event(self.gs, event)

    def _finish(self):
        self.finished = True
        if self.controls_disabled:
            self.controls_disabled = False

    def is_finished(self) -> bool:
        return self.finished
