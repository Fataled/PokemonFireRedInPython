import dataclasses
from typing import Optional


@dataclasses.dataclass(frozen=True, slots=True)
class Items:
    name: str
    itemType: str
    cost: int
    #--- Healing Items ---
    healValue: Optional[int] = None
    healPercentage: Optional[int] = None
    ppRestore: Optional[bool] = None
    statusCure: Optional[bool] = None
    #--- Pokeballs ---
    catchRateModifier: Optional[float] = None
    specialCondition: Optional[str] = None
    isMasterBattle: Optional[bool] = None


pokeball = Items(name="Pokeball", itemType="pokeball",  cost=1,  catchRateModifier=1.0)

potion = Items(name="Potion",itemType="potion",cost=1,healValue=20)

revive = Items(name="Revive", itemType="revive", cost=1)

maxRevive = Items(name="Max Revive", itemType="revive", cost=1)
