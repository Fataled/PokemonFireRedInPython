from dataclasses import dataclass, field
import pygame
from typing import Any, Optional, Tuple

#=============================================================================
# gamestate aka gs my way of accessing any part of the code from anywhere via
# the use of a class who's entire purpose it is to hold classes
#===============================================================================
@dataclass
class GameState:
    screen: pygame.Surface
    clock: pygame.time.Clock
    GL: Any
    GUI: Any
    pokemon: Any
    bnk: Any
    pkmnItems: Any
    TRAINERS: Any
    playerFlags: Any
    audio: Any

# runtime flags
battle_ui_state: str = "start"
battle_active: bool = False
turn_order: Tuple[str, str] | tuple = field(default_factory=tuple)
turn_phase: int = 0
next_ready_time: int = 0
turn: int = 0

# NPC visibility cache
visible_npc_ids: set[int] = field(default_factory=set)
last_map: Optional[int] = None
last_cam_chunk: Optional[Tuple[int,int]] = None

# shared UI instance
mainUI: Optional[Any] = None
a: Optional[Any] = None # this will almost always undoubtedly be the player character unless very specific conditions occur
b: Optional[Any] = None # interacted target (trainer or pokemon)