import pygame

class CutsceneManager:
    """
    Drives a multi-line dialogue using a single AnimatedLabel instance.
    It:
      - Holds persistent state across frames (current_index, line_started, etc.)
      - Calls AnimatedLabel.animateText(...) every frame until a line finishes
      - Waits for input (or an auto-delay) to advance to the next line
      - Draws the overlay + text each frame without blocking the game loop
    """

    def __init__(
        self,
        dialogue_lines: list[str],
        overlay_path: str,
        label,                    # your gameGUI.AnimatedLabel instance
        overlay_pos=(0, 293),
        auto_advance_ms=None      # e.g., 800 for 0.8s after line reveal; None = input only
    ):
        self.dialogue = dialogue_lines
        self.overlay_pos = overlay_pos
        self.auto_advance_ms = auto_advance_ms

        # Persistent dialogue state
        self.current_index = 0
        self.line_started = False
        self.animating = False
        self.done_line = False
        self.finished = False
        self.time_line_done = None  # when the current line finished (for auto-advance)

        # Assets (load once)
        self.overlay = pygame.image.load(overlay_path).convert_alpha()

        # Animated label (one instance reused for all lines)
        self.label = label

        # Optional: disable player controls while cutscene is active (integrate with your system)
        self.controls_disabled = False

    def start(self, now_ms: int):
        """Call once when entering the cutscene."""
        self.controls_disabled = True
        self._begin_current_line(now_ms)

    def _begin_current_line(self, now_ms: int):
        """Internal: set up the current line once (no drawing here)."""
        if self.current_index >= len(self.dialogue):
            self._finish()
            return

        # Set the text for this line exactly once
        text = self.dialogue[self.current_index]
        self.label.set_text(text)           # should reset internal reveal state
        self.label.reset_animation(now_ms)  # make sure AnimatedLabel resets: revealed=0, next_fire=now+interval, done=False

        self.line_started = True
        self.animating = True
        self.done_line = False
        self.time_line_done = None

    def update_and_draw(self, screen: pygame.Surface, now_ms: int):
        """
        Call this EVERY FRAME from your main loop while the cutscene is active.
        Non-blocking: does one step of animation and renders the current frame.
        """
        if self.finished:
            return

        # Draw the overlay (e.g., dialogue box)
        screen.blit(self.overlay, self.overlay_pos)

        # If the line hasn't been started yet (e.g., we just advanced), initialize it now
        if not self.line_started:
            self._begin_current_line(now_ms)

        # Animate the current line (typewriter) every frame until it's done
        if self.animating and not self.done_line:
            # animateText should advance based on now_ms and draw the current text state
            self.label.animateText(screen, now_ms)
            if self.label.done:  # your AnimatedLabel sets .done when fully revealed
                self.animating = False
                self.done_line = True
                self.time_line_done = now_ms

        # If auto-advance is on, and the line finished long enough ago, advance
        if self.done_line and self.auto_advance_ms is not None:
            if now_ms - self.time_line_done >= self.auto_advance_ms:
                self.advance(now_ms)

    def handle_input(self, event, now_ms: int):
        """
        Call from your input loop. Typical behavior:
          - If the line is animating and player presses advance: fast-forward the line (reveal instantly).
          - If the line is done and player presses advance: move to next line.
        """
        if self.finished:
            return

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z, pygame.K_x):
            if self.animating:
                # Fast-forward: reveal the rest immediately
                self.label.fast_forward()
                self.animating = False
                self.done_line = True
                self.time_line_done = now_ms
            elif self.done_line:
                # Advance to the next line
                self.advance(now_ms)

    def advance(self, now_ms: int):
        """Move to the next dialogue line, or finish if we're at the end."""
        self.current_index += 1
        self.line_started = False
        self.animating = False
        self.done_line = False
        self.time_line_done = None

        if self.current_index >= len(self.dialogue):
            self._finish()
        else:
            self._begin_current_line(now_ms)

    def _finish(self):
        """Cutscene finished; re-enable controls and set flag."""
        self.finished = True
        self.controls_disabled = False

    def is_finished(self) -> bool:
        return self.finished
