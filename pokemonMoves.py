from dataclasses import dataclass
from typing import Optional

@dataclass(slots=True)
class PokemonMove:
    name: str
    type: str                     # single type
    category: str                 # "Physical" | "Special" | "Status"
    base_power: int               # 0 for "Status" moves
    accuracy: int                 # percent (0–100)
    power_points: int
    effect: Optional[str] = None

    def __post_init__(self):
        self.type = self.type.capitalize()
        for stat in ("base_power", "accuracy", "power_points"):
            value = getattr(self, stat)
            if not isinstance(value, int):
                raise TypeError(f"{stat} must be int, got {type(value).__name__}")
            if value < 0:
                raise ValueError(f"{stat} must be non-negative")

tackle = PokemonMove("Tackle","Normal","Physical",40,100,35)
protect = PokemonMove("Protect","Normal","status",0,100,5,"protect")
