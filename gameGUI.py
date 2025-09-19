import pygame

# ---------- helpers ----------
def _mkfont(font_path: str | None, size: int) -> pygame.font.Font:
    # font_path=None uses a system default (e.g., Arial on many systems)
    return pygame.font.Font(font_path, size)

# ---------- Label ----------
class Label:
    def __init__(self, text, pos, *, font_path=None, size=24, color=(0,0,0), bg=None):
        """
        bg=None -> transparent. Otherwise pass an RGB(A) tuple.
        """
        self.font_path = font_path
        self.size = size
        self.color = color
        self.bg = bg
        self.font = _mkfont(font_path, size)
        self.text = text
        self.image = self.font.render(text, True, color)
        self.rect = self.image.get_rect(topleft=pos)
        self.visible = True

    # --- API you can call ---
    def set_text(self, text):
        if text != self.text:
            self.text = text
            self.image = self.font.render(self.text, True, self.color)
            self.rect.size = self.image.get_size()

    def set_font(self, *, font_path=None, size=None):
        if font_path is not None:
            self.font_path = font_path
        if size is not None:
            self.size = size
        self.font = _mkfont(self.font_path, self.size)
        # re-render at new size
        self.image = self.font.render(self.text, True, self.color)
        self.rect.size = self.image.get_size()

    def set_color(self, color):
        self.color = color
        self.image = self.font.render(self.text, True, self.color)

    def set_visible(self, vis: bool):
        self.visible = vis

    def set_position(self, topleft):
        self.rect.topleft = topleft

    def draw(self, surf):
        if not self.visible:
            return
        if self.bg is not None:
            pygame.draw.rect(surf, self.bg, self.rect)
        surf.blit(self.image, self.rect)

    def update(self):
        self.draw()

# ---------- Button ----------
class Button:
    def __init__(
        self, text, rect,
        *,
        font_path=None, size=24, text_color=(0,0,0),
        bg=(220,220,220), hover_bg=(200,200,200), pressed_bg=(180,180,180),
        disabled_bg=(160,160,160), border_radius=8,
        on_click=None
    ):
        """
        rect: (x, y, w, h)
        Set bg=None for a transparent button (only text).
        """
        self.rect = pygame.Rect(rect)
        self.font_path = font_path
        self.size = size
        self.font = _mkfont(font_path, size)
        self.text_color = text_color
        self.text = text
        self.text_surf = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

        self.bg = bg
        self.hover_bg = hover_bg if hover_bg is not None else bg
        self.pressed_bg = pressed_bg if pressed_bg is not None else self.hover_bg
        self.disabled_bg = disabled_bg if disabled_bg is not None else bg
        self.border_radius = border_radius

        self.enabled = True
        self.visible = True
        self._hover = False
        self._pressed = False
        self.on_click = on_click

    # --- API ---
    def set_text(self, text):
        self.text = text
        self.text_surf = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    def set_font(self, *, font_path=None, size=None):
        if font_path is not None:
            self.font_path = font_path
        if size is not None:
            self.size = size
        self.font = _mkfont(self.font_path, self.size)
        self.set_text(self.text)  # re-render with new font

    def set_enabled(self, en: bool):
        self.enabled = en
        # reset press/hover if disabling
        if not en:
            self._hover = False
            self._pressed = False

    def set_visible(self, vis: bool):
        self.visible = vis

    def set_position(self, topleft):
        self.rect.topleft = topleft
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)

    # --- event & draw ---
    def handle_event(self, event):
        if not (self.visible and self.enabled):
            return
        if event.type == pygame.MOUSEMOTION:
            self._hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()
            self._pressed = False

    def draw(self, surf):
        if not self.visible:
            return
        # background
        if self.bg is not None:
            if not self.enabled:
                color = self.disabled_bg
            elif self._pressed:
                color = self.pressed_bg
            elif self._hover:
                color = self.hover_bg
            else:
                color = self.bg
            pygame.draw.rect(surf, color, self.rect, border_radius=self.border_radius)

        # text
        surf.blit(self.text_surf, self.text_rect)
