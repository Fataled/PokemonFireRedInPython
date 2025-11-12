import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from typing import Optional, Tuple

import pygame

from app.game.pokemon import Trainer, LearnedMove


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

    # I'm gunna make a save file system in here however for now lets leave that alone
    def BagToDict(self) -> dict:
        """
        Converts the bag attribute of a trainer into a JSONable dict
        """
        # Source the bag safely
        player = getattr(getattr(self, "bnk", None), "player", None)
        bag_obj = getattr(player, "bag", None) if player is not None else getattr(self, "bag", {})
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

    def trainersToDict(self, tr: "Trainer") -> dict[str, Any]:
        """
        Converts the trainer attribute of a trainer into a JSONable dict
        :param tr: Put a Trainer object
        """
        return {
            "name": tr.name,
            "party": [self.pokemon_to_dict(p) for p in tr.party],
            "bag": {(getattr(k, "name", str(k))): int(v) for k, v in (tr.bag or {}).items()},
            "box": list(getattr(tr, "box", []) or []),
            "battled": bool(getattr(tr, "battled", False)),
            "img": getattr(tr, "ImgName", None),
            "front": getattr(tr, "front", None),
        }

    def trainerFromDict(self, d: dict[str, Any], registries) -> "Trainer":
        """
        Receives a JSON dict of a Trainer and rebuilds it
        :param d: the dictionary to convert
        :param registries: Location of the class that holds the object
        """
        TrainerClass = registries["TrainerClass"]
        party_payload = d.get("party", [])
        tr = TrainerClass(
            name=d.get("name"),
            box=d.get("box") or [],
            bag=d.get("bag") or {},
            battled=d.get("battled", False),
            ImgName=d.get("img"),  # <-- match the saved key
            front=d.get("front"),
            party=[self.pokemon_from_dict(p, registries) for p in party_payload],
        )
        return tr

    def pokemon_to_dict(self, mon) -> dict[str, Any]:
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
            "is_shiny": bool(getattr(mon, "shiny", False)),
        }

    def pokemon_from_dict(self, d: dict[str, Any], registries) -> Any:
        """Recreate a Pokemon instance from saved data using registries."""
        POKEDEX = registries["POKEDEX"]
        MOVES = registries["MOVES"]
        ITEMS = registries.get("ITEMS", {})

        species_key = d["species"]
        species = POKEDEX[species_key]  # -> Species object

        # Create your Pokemon object. Adjust to your constructor.
        # Common pattern: Pokemon(species, level, xp, ivs, evs, nature, ...)
        mon = registries["PokemonClass"](
            species=species,
            xp=d.get("xp", 0),
            ivs=d.get("ivs", {}),
            nature=d.get("nature", None),
            shiny=d.get("shiny", False),
            nickname=d.get("nickname", None),
        )
        # Rebuild moves
        moves_payload = d.get("moves", [])
        new_moves = []
        for m in moves_payload:
            name = m.get("name")
            base = MOVES.get(name)
            if not base:
                continue  # unknown move (data removed/renamed) -> skip
            # If your move instances are copied from a base move:
            move_inst = base.copy() if hasattr(base, "copy") else base.clone() if hasattr(base,
                                                                                          "clone") else base.new_instance() if hasattr(
                base, "new_instance") else base
            # Set PP if tracked per-instance
            if hasattr(move_inst, "pp") and m.get("pp") is not None:
                move_inst.pp = m["pp"]
            if hasattr(move_inst, "pp_max") and m.get("pp_max") is not None:
                move_inst.pp_max = m["pp_max"]
            new_moves.append(LearnedMove.from_move(move_inst))
        if hasattr(mon, "set_moves"):
            mon.set_moves(new_moves)
        else:
            mon.moves = new_moves  # fall back

        # Held item
        held = d.get("held_item")
        if held and held in ITEMS:
            mon.held_item = ITEMS[held]

        # Recompute stats at the end (important after setting level/species/EV/IV)
        if hasattr(mon, "recompute_effective_stats"):
            mon.recompute_effective_stats()

        # Status (optional)
        if d.get("status") is not None:
            setattr(mon, "status", d["status"])

        if d.get("shiny"):
            mon.backImg = mon.species.shinyBack
            mon.frontImg = mon.species.shinyFront
        else:
            mon.backImg = mon.species.backImg
            mon.frontImg = mon.species.frontImg

        return mon

    def serializeData(self) -> dict[str, Any]:
        """Serialize all the data to a single dict"""
        player_obj = getattr(getattr(self, "bnk", None), "player", None)
        party_list = getattr(player_obj, "party", []) if player_obj is not None else []
        player_xy = list(getattr(getattr(self.GL, "player", None), "pos", None))
        player_facing = (getattr(getattr(self.GL, "player", None), "state", None))
        opponents = getattr(getattr(self, "bnk", None), "opponents", []) if getattr(self, "bnk", None) else []
        mapID = getattr(getattr(self, "GL", None), "currMap", None)
        data = {
            "mapID": mapID if mapID is not None else self.GL.currMap,
            "player_xy": player_xy if player_xy is not None else (0, 0),
            "facing": player_facing,
            "playerFlags": sorted(list(getattr(self, "playerFlags", set()))),
            "party": [self.pokemon_to_dict(p) for p in party_list],
            "bag": self.BagToDict(),
            "opponent": [self.trainersToDict(p) for p in opponents],
        }
        return data

    def writeSave(self, path: str, data: dict) -> None:
        """Write data to a JSON file"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
        except Exception:
            try:
                os.remove(tmp)
            except Exception:
                pass
            raise

    def deserializeSave(self, data: dict[str, Any], registries) -> "GameState":
        """Recreate the game using the data from the save file"""
        # Build a fresh GameState from a factory
        gs_factory = registries["GameStateFactory"]
        gs = gs_factory()

        # Simple fields
        gs.GL.currMap = data.get("mapID", None)
        gs.playerFlags = list(data.get("playerFlags", list))
        gs.GL.facing = data.get("facing", "down")
        # Player position (no tuple() wrapping of setattr!)
        if getattr(gs.GL, "player", None) is None:
            # If your factory doesn’t attach a player, create/attach one here
            player_factory = registries.get("PlayerFactory")
            if player_factory:
                gs.GL.player = player_factory()

        # Player object: reconstruct from dict (don’t assign the raw dict!)
        player_payload = data.get("player")
        if player_payload is not None:
            trainer_from_dict = registries.get("trainer_from_dict")
            if callable(trainer_from_dict):
                gs.bnk.player = trainer_from_dict(player_payload, registries)

        # Party
        party_payload = data.get("party", [])
        if callable(self.pokemon_from_dict):
            party = [self.pokemon_from_dict(p, registries) for p in party_payload]
            if getattr(gs.bnk, "player", None) is None:
                # Create a player if we still don’t have one
                player_factory = registries.get("PlayerFactory")
                if player_factory:
                    gs.bnk.player = player_factory()
            if getattr(gs.bnk, "player", None) is not None:
                gs.bnk.player.party = party

        gs.GL.player.state = data.get("facing", "down")

        if getattr(gs.GL, "player", None) is not None:
            pos_xy = data.get("player_xy", (0, 0))
            # ensure it’s a 2-tuple of ints
            px, py = pos_xy if isinstance(pos_xy, (list, tuple)) and len(pos_xy) == 2 else (0, 0)
            savedLocation = pygame.Vector2(px, py)
            gs.GL.teleport(gs.GL.player, savedLocation)

        gs.bnk.opponents = []
        for tr_payload in data.get("opponent", []):
            gs.bnk.opponents.append(self.trainerFromDict(tr_payload, registries))

        return gs

    def saveGame(self, path: str = "saves/slot1.json") -> None:
        """save game..."""
        self.writeSave(path, self.serializeData())

    def loadSave(self, path: str | Path, registeries) -> Any:
        """Load save..."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return self.deserializeSave(data, registeries)