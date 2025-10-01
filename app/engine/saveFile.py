# I'm gunna make a save file system in here however for now lets leave that alone
import json, os , tempfile
from pathlib import Path
from typing import Any

from app.game.pokemon import Pokemon


def BagToDict(gs) -> dict:
    # Source the bag safely
    player = getattr(getattr(gs, "bnk", None), "player", None)
    bag_obj = getattr(player, "bag", None) if player is not None else getattr(gs, "bag", {})
    bag_obj = bag_obj or {}

    out: dict[str, int] = {}
    for k, v in bag_obj.items():
        # k might be an Items instance, a name string, or (bug!) a dict payload
        if isinstance(k, dict):
            # if someone stored whole item payloads as keys, extract its name/id
            name = k.get("name") or k.get("id")
        else:
            name = getattr(k, "name", None) or str(k)
        out[str(name)] = int(v)
    return out

def pokemon_to_dict(mon) -> dict[str, Any]:
    """Convert your Pokemon instance -> pure JSON data."""
    # Adapt these attribute names to your class
    moves_payload = []
    for mv in getattr(mon, "moves", []):
        # mv might be a struct with name/pp/pp_max, or a tuple; adjust as needed
        if mv is None:
            continue
        moves_payload.append({
            "name": getattr(getattr(mv, "move", None), "name", None),
            "pp": getattr(mv, "pp", None),
            "pp_max": getattr(mv, "max_pp", None),
        })

    return {
        "species": getattr(mon.species, "name", None) or getattr(mon, "species_name", None),
        "xp": getattr(mon, "xp", None),
        "ivs": dict(getattr(mon, "ivs", {})),
        "nature": getattr(mon, "nature", None),
        "moves": moves_payload,
        "nickname": getattr(mon, "nickname", None),
        "is_shiny": bool(getattr(mon, "is_shiny", False)),
    }


def serializeData(gs) -> dict[str, Any]:
    player_obj = getattr(getattr(gs, "bnk", None), "player", None)
    party_list = getattr(player_obj, "party", []) if player_obj is not None else []
    data = {
        "mapID": getattr(gs.GL, "mapID", None),
        "player_xy": list(getattr(gs.GL, "player_xy", (0,0))),
        "facing": getattr(gs.GL, "facing", "down"),
        "playerFlags": sorted(list(getattr(gs, "playerFlags", set()))),
        "party": [pokemon_to_dict(p) for p in party_list],
        "bag": BagToDict(gs),
    }
    return data

def atomicWrite(path: str, data: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp = tempfile.mkstemp(dir=str(path.parent),prefix=".tmp_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        raise

def saveGame(gs, path: str = "saves/slot1.json") -> None:
    atomicWrite(path, serializeData(gs))