from app.game.pokemon import Trainer, Pokemon
from app.tools.cutscene_actions import (
    Text as T, Wait, Run, Parallel, Sequence, PauseText, ResumeText, WaitForFlag, MoveNPC, TextDyn, NPCState
)
from app.ui.ui_hooks import starterSquirtle, starterBulbasaur, starterCharmander
from app.game.pkmnItems import *
# tiny wrapper we defined earlier
opposingPkmn = {
    "Charmander": starterSquirtle,
    "Bulbasaur": starterCharmander,
    "Squirtle": starterBulbasaur,
}

def _give_rival_mon(gs):
    name = gs.bnk.player.party[0].name
    mon = opposingPkmn.get(name)
    if mon is None:
        return
    # if mon is a shared template, clone it before inserting
    # from copy import deepcopy; mon = deepcopy(mon)
    gs.bnk.karam.party.insert(0, mon)
    gs.pokemon.recompute_stats(mon)
    if hasattr(mon, "apply_nature"):
        mon.apply_nature()

def _startScriptedBattle(gs, Opponent: Trainer | Pokemon):
    gs.mainUI.bind_trainers(gs.bnk.player, Opponent)
    if hasattr(Opponent, "party"):
        gs.GL.gameState = "battle"
    else:
        gs.GL.gameState = "wild"

    gs.flags["battle_result"] = None
    def _one_battle_result(res):
        gs.flags["battle_result"] = res
        gs.last_battle_result = res
    gs.battle_scene.on_end = _one_battle_result

    gs.battle_active = True
    gs.battle_ui_state = "start"

def give_supplies(gs):
    basicSupplies = {pokeball: 5, potion: 5,revive: 5, maxRevive: 1}
    gs.bnk.player.bag.update(basicSupplies)


OakLabScript = [
    T("Now, there are three Pokémon here."),
    Wait(400),
    T("The Pokémon are kept inside these Poké Balls."),
    Wait(400),
    T("When I was young, I was a serious Pokémon Trainer,"),
    Wait(400),
    T("but now in my old age I only have these three left."),
    Wait(400),
    T("You can have one. Go on, choose."),

    # Karam starts moving while Oak keeps talking
    Parallel([
        MoveNPC("npc1", [(95, 170), (95, 60), (70,60)], speed=150, blocking=False),  # <- faster + non-blocking
        Sequence([
            Wait(250),
            T("Hey, Gramps! No fair! What about me?"),
        ]),
    ]),

    TextDyn(lambda gs: f"Be patient, {gs.bnk.karam.name}. You can have one too."),

    PauseText(),
    Run(lambda gs: gs.ui.open_starter_pokemon_menu(
    on_done=lambda mon: (
        # add to party only if a choice was made
        (gs.bnk.player.party.insert(0, mon),
         gs.pokemon.recompute_stats(mon),
         gs.set_flag("starter_chosen", mon.name)) if mon else gs.set_flag("starter_chosen", None)
))),
    WaitForFlag("starter_chosen"),
    ResumeText(),
    TextDyn(lambda gs: f"{gs.bnk.player.name} received a {gs.get_flag('starter_chosen')} from Professor Oak!"),

    Run(lambda gs: _give_rival_mon(gs)),
    TextDyn(lambda gs: f"I’ll take {gs.bnk.karam.party[0].name}, then!"),
    T("Very well. If a wild Pokémon appears, your Pokémon can battle it."),
    TextDyn(lambda gs: f"Wait, {gs.bnk.player.name}! Let’s check out our Pokémon! Come on, I’ll take you on."),
    PauseText(),
    Run(lambda gs: _startScriptedBattle(gs, gs.bnk.karam)),
    WaitForFlag("battle_result"),
    ResumeText(),
    TextDyn(lambda gs:
    "WHAT!!! I LOST"
    if gs.flags["battle_result"] == 'win'
    else "HAHA of course I won"),
    Wait(400),
    T("Alright then before you two head off,"),
    Wait(400),
    T("Heres a pokedex for you"),
    Parallel([MoveNPC("npc1", [(95,60), (95,250)], 200, False),
              Sequence([
                  Wait(250),
                  NPCState("npc1",False),
                  T("Don't mind my grandson, He's just extra competitive"),
                  TextDyn(lambda gs: f"Oh, and before you go {gs.bnk.player.name}, heres some supplies"),
                  Run(lambda gs: give_supplies(gs)),
                  TextDyn(lambda gs: "That should be, " + ", ".join(
                  f"{item.name} x{qty}" for item, qty in gs.bnk.player.bag.items()
                  ) or "nothing.")
              ]),
    ]),
]
