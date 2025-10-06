import dataclasses
from typing import Optional

@dataclasses.dataclass(frozen=True, slots=True)
class Items:
    name: str
    itemType: str
    cost: int
    # --- Healing Items ---
    healValue: Optional[int] = None
    healPercentage: Optional[int] = None
    ppRestore: Optional[bool] = None
    statusCure: Optional[bool] = None
    # --- Pokéballs ---
    catchRateModifier: Optional[float] = None
    specialCondition: Optional[str] = None
    isMasterBattle: Optional[bool] = None
    # --- TMS/HMS ---

# --- Balls ---
pokeball     = Items(name="Poké Ball",  itemType="pokeball", cost=1, catchRateModifier=1.0)
greatBall    = Items(name="Great Ball", itemType="pokeball", cost=1, catchRateModifier=1.5)
ultraBall    = Items(name="Ultra Ball", itemType="pokeball", cost=1, catchRateModifier=2.0)
masterBall   = Items(name="Master Ball",itemType="pokeball", cost=1, catchRateModifier=255.0, isMasterBattle=True)

# (alias to preserve your old variable name if other code expects it)
pokeball_alias = pokeball  # keep 'pokeball' variable too if referenced elsewhere
pokeball = pokeball_alias


# --- HP healing ---
potion       = Items(name="Potion",       itemType="potion", cost=1, healValue=20)
superPotion  = Items(name="Super Potion", itemType="potion", cost=1, healValue=50)
hyperPotion  = Items(name="Hyper Potion", itemType="potion", cost=1, healValue=200)
maxPotion    = Items(name="Max Potion",   itemType="potion", cost=1, healPercentage=100)
fullRestore  = Items(name="Full Restore", itemType="potion", cost=1, healPercentage=100, statusCure=True)

# --- Status cures ---
antidote     = Items(name="Antidote",      itemType="status", cost=1, statusCure=True, specialCondition="Poison")
paralyzeHeal = Items(name="Paralyze Heal", itemType="status", cost=1, statusCure=True, specialCondition="Paralysis")
awakening    = Items(name="Awakening",     itemType="status", cost=1, statusCure=True, specialCondition="Sleep")
burnHeal     = Items(name="Burn Heal",     itemType="status", cost=1, statusCure=True, specialCondition="Burn")
iceHeal      = Items(name="Ice Heal",      itemType="status", cost=1, statusCure=True, specialCondition="Freeze")
fullHeal     = Items(name="Full Heal",     itemType="status", cost=1, statusCure=True)

# --- PP restore ---
ether        = Items(name="Ether",       itemType="pp", cost=1, ppRestore=True, specialCondition="One move")
maxEther     = Items(name="Max Ether",   itemType="pp", cost=1, ppRestore=True, specialCondition="One move to max")
elixir       = Items(name="Elixir",      itemType="pp", cost=1, ppRestore=True, specialCondition="All moves")
maxElixir    = Items(name="Max Elixir",  itemType="pp", cost=1, ppRestore=True, specialCondition="All moves to max")

# --- Revives ---
revive       = Items(name="Revive",      itemType="revive", cost=1, healPercentage=50, specialCondition="Revive fainted")
maxRevive    = Items(name="Max Revive",  itemType="revive", cost=1, healPercentage=100, specialCondition="Revive fainted")

# --- TMS ---

# Optional: quick registry if you like dictionary access by name
ITEMS_BY_NAME = {
    i.name: i for i in (
        pokeball, greatBall, ultraBall, masterBall,
        potion, superPotion, hyperPotion, maxPotion, fullRestore,
        antidote, paralyzeHeal, awakening, burnHeal, iceHeal, fullHeal,
        ether, maxEther, elixir, maxElixir,
        revive, maxRevive
    )
}
