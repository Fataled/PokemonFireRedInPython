import pygame

class SpriteSheet:
    def __init__(self, image):
        self.sheet = image  # a pygame.Surface (usually loaded with convert_alpha())

    def get_image(self, col, row, frame_w, frame_h, scale=1, origin_col=0, origin_row=0):
        """
        Grab a frame using (col,row) indices, with an origin shift given in frames.
        - col,row: which frame to take (0-based)
        - frame_w, frame_h: size of each frame (px)
        - origin_col,origin_row: shift where 'frame (0,0)' starts
        """
        sx = (origin_col + col) * frame_w
        sy = (origin_row + row) * frame_h

        image = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
        image.blit(self.sheet, (0, 0), pygame.Rect(sx, sy, frame_w, frame_h))

        if scale != 1:
            image = pygame.transform.scale(image, (int(frame_w * scale), int(frame_h * scale)))
        return image
