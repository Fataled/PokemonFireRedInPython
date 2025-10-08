from app.game.pokemon import Trainer, Pokemon
from app.tools.cutscene_actions import (
    Text as T, Wait, Run, Parallel, Sequence, PauseText, ResumeText,
    WaitForFlag, MoveNPC, TextDyn, NPCState, BlockPlayer, UnblockPlayer
)
from app.ui.ui_hooks import starterSquirtle, starterBulbasaur, starterCharmander
from app.game.pkmnItems import *
#==========================================================================
# All the helpers/functions needed for the scripts as well as the scripts
#==========================================================================
# --- helpers / wrappers -------------------------------------------------

opposingPkmn = {
    "Charmander": starterSquirtle,
    "Bulbasaur":  starterCharmander,
    "Squirtle":   starterBulbasaur,
}

def _give_rival_mon(gs):
    name = gs.bnk.player.party[0].name
    mon = opposingPkmn.get(name)
    if mon is None:
        return
    gs.bnk.karam.party.insert(0, mon)
    gs.pokemon.recompute_stats(mon)
    if hasattr(mon, "apply_nature"):
        mon.apply_nature()

def _startScriptedBattle(gs, Opponent: Trainer | Pokemon):
    gs.mainUI.bind_trainers(gs.bnk.player, Opponent)
    gs.GL.gameState = "battle" if hasattr(Opponent, "party") else "wild"

    gs.flags["battle_result"] = None
    def _one_battle_result(res):
        gs.flags["battle_result"] = res
        gs.last_battle_result = res
    gs.battle_scene.on_end = _one_battle_result

    gs.battle_active = True
    gs.battle_ui_state = "start"

def give_supplies(gs):
    basicSupplies = {pokeball: 20, potion: 10, revive: 10, maxRevive: 5}
    gs.bnk.player.bag.update(basicSupplies)

def setFlag(gs, name: str):
    f = getattr(gs, "playerFlags", None)
    if f is None:
        gs.playerFlags = f = list
    if isinstance(f, list):
        f.append(name)

def healPkmn(gs):
    for pkmn in gs.bnk.player.party:
        if isinstance(pkmn, Pokemon):
            pkmn.stats['HP'] = pkmn.max_hp


# simple input lock actions (make sure your input loop respects gs.player_input_enabled)
# --- the cutscene -------------------------------------------------------

OakLabScript = [
    # prevent retrigger & lock input
    BlockPlayer(),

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
        NPCState("npc1", True),
        MoveNPC("npc1", [(100, 170), (95, 60), (70, 60)], speed=200,end_face='right',blocking=True, ignore_tiles=True),
        Sequence([
            Wait(250),
            T("Hey, Gramps! No fair! What about me?"),
        ]),
    ]),

    TextDyn(lambda gs: f"Be patient, {gs.bnk.karam.name}. You can have one too."),

    # Starter choice UI
    PauseText(),
    Run(lambda gs: gs.ui.open_starter_pokemon_menu(
        on_done=lambda mon: (
            (gs.bnk.player.party.insert(0, mon),
             gs.pokemon.recompute_stats(mon),
             gs.set_flag("starter_chosen", mon.name))
            if mon else gs.set_flag("starter_chosen", None)
        )
    )),
    Run(lambda gs: gs.playerFlags.append("starterChosen")),
    WaitForFlag("starter_chosen"),
    ResumeText(),

    TextDyn(lambda gs: f"{gs.bnk.player.name} received a {gs.get_flag('starter_chosen')} from Professor Oak!"),
    Run(lambda gs: _give_rival_mon(gs)),
    TextDyn(lambda gs: f"I’ll take {gs.bnk.karam.party[0].name}, then!"),
    T("Very well. If a wild Pokémon appears, your Pokémon can battle it."),
    TextDyn(lambda gs: f"Wait, {gs.bnk.player.name}! Let’s check out our Pokémon! Come on, I’ll take you on."),

    # Battle
    PauseText(),
    Run(lambda gs: _startScriptedBattle(gs, gs.bnk.opponents[0])),
    WaitForFlag("battle_result"),
    ResumeText(),

    TextDyn(lambda gs: "WHAT!!! I LOST" if gs.flags["battle_result"] == 'win' else "HAHA of course I won"),
    Wait(400),
    T("Alright then before you two head off,"),
    Wait(400),
    T("Here’s a Pokédex for you."),

    # Move Oak (npc1) down while talking; only disable after the walk completes
    Parallel([
        # Branch 1: movement; blocking so we know when it's done
        MoveNPC("npc1", [(95, 60), (95, 250)], speed=200, blocking=True, ignore_tiles=True),

        # Branch 2: dialog & rewards
        Sequence([
            Wait(250),
            T("Don't mind my grandson, he's just extra competitive."),
            TextDyn(lambda gs: f"Oh, and before you go, {gs.bnk.player.name}, here are some supplies."),
            Run(lambda gs: give_supplies(gs)),
            TextDyn(lambda gs: "That should be, " + ", ".join(
                f"{item.name} x{qty}" for item, qty in gs.bnk.player.bag.items()
            ) or "nothing."),
            UnblockPlayer()
        ]),
    ]),
    # mark done & unlock control
    NPCState("npc1", False),

]

OakLabXtra = [
    T("Go on go out into the world and complete your Pokedex")
]

OakLabDeath = [
    T("Oh be careful out there"),
    Wait(200),
    T('Let me heal those pokemon for you'),
    Wait(200),
    Run(lambda gs: healPkmn(gs)),
    Wait(200),
    T('Go out and explore now')
]

Nurses = [
    BlockPlayer(),
    T("Look at you here,"),
    Wait(100),
    T("I'll heal your pokemon right up"),
    Wait(100),
    Parallel([
        Run(lambda gs: healPkmn(gs)),
        Wait(150),
        T('Thank you for your patience')
    ]),
    Run(lambda gs: print(f"{gs.bnk.player.party[1].stats['HP']}")),
    UnblockPlayer(),
]

GymLeaderText = [
    BlockPlayer(),
    T('Welcome to the final challenge of the Rock Gym!!!'),
    Wait(200),
    T('My name is Brock'),
    Wait(200),
    PauseText(),
    Run(lambda gs: _startScriptedBattle(gs, gs.bnk.opponents[1])),
    WaitForFlag("battle_result"),
    ResumeText(),
    Wait(200),
    TextDyn(lambda gs: 'Good fight, You deserve the Rock badge' if gs.flags['battle_result'] == 'win' else 'Well looks like you need to train some more'),
    Run(lambda gs: gs.playerFlags.append('Rock Badge')),
    TextDyn(lambda gs: f"{gs.bnk.player.name} has obtained the rock badge"),
    UnblockPlayer(),
]

GymLeaderDone = [
    T('Now that you have won You have access to more area go out and collect more badges')
]