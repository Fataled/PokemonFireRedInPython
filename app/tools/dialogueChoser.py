# app/scripts/dialogue.py
from app.tools.cutsceneScripts import *
from app.tools.cutscene_actions import Sequence
# First matching predicate wins
def checkFlags(gs, name: str) -> bool:
    f = getattr(gs, "playerFlags", None)
    if f is None:
        return False
    if isinstance(f, (set, list, tuple)):
        return name in f
    return bool(getattr(f, name, None))

#============================================================================
# Picks what dialogue to give the player depending on what flags they have
#=============================================================================

SCRIPT_REGISTRY = {
    "Oak": [
        # main scene only if never spoken and player is in Oak's zone
        (lambda gs: (not checkFlags(gs, "starterChosen"))
                         and gs.GL.currMap == "OakLab",
         OakLabScript),
        # extra line while in zone (repeatable)
        (lambda gs: gs.GL.currMap == "OakLab",
         OakLabXtra),
    ],
    "NurseJoy": [
        (lambda gs: gs.GL.currMap == "PokeCentre",
         Nurses)
    ],

    "Brock": [
        (lambda gs: (not checkFlags(gs, 'Rock Badge')) and gs.GL.currMap == "PewterCityGym",
         GymLeaderText),
        (lambda gs: gs.GL.currMap == "PewterCityGym",
         GymLeaderDone)

    ]
    # Add more NPCs here with zone/flag predicates:
    # "Mom": [
    #   (lambda gs, npc: not gs.get_flag("got_running_shoes")
    #                    and gs.player.zone_id == "home",
    #    MomIntro),
    #   (lambda gs, npc: gs.player.zone_id == "home", MomRepeat),
    # ],
}

def pick_script(gs, npc):
    key = getattr(npc, "id", None) or getattr(npc, "name", None)
    for pred, script in SCRIPT_REGISTRY.get(key, []):
        try:
            if pred(gs):
                return script
        except Exception as e:
            print("couldn't get scipt", e)
            pass
    return []  # nothing to say

def try_talk(gs, npc):
    # must be in overworld, NPC visible & in same zone, and no active cutscene
    if not (gs.GL.gameState == "overworld"
            and getattr(npc, "_visible", True)          # your visibility gate
            and getattr(npc, "mapID", None) == gs.GL.currMap
            and (gs.cutscene is None or (hasattr(gs.cutscene, "is_finished") and gs.cutscene.is_finished()))):
        return False

    script = pick_script(gs, npc)
    if not script:
        return False

    is_main = (script is OakLabScript)  # mark spoken only after main scene
    scene = Sequence([
        *script
    ])
    scene.origin_npc = npc  # keeps a stable reference if you need it elsewhere
    gs.cutscene = scene
    scene.start(gs)
    return True
