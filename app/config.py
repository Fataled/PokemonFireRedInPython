import pygame

#========================
#Boring Config stuff
#=======================

SCREEN_W, SCREEN_H = 400, 400
CAPTION = "Pokemon Red"
FPS = 60

# Battle pacing (ms)
PACE = {
"before_action": 200,
"after_hit": 400,
"after_ko": 650,
"after_switch": 500,
"between_turns":350,
}

# Helper time
now_ms = pygame.time.get_ticks