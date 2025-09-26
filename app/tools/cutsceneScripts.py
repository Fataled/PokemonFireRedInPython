from app.tools.cutscene_actions import (
    Text as T, Wait, Run, Parallel, Sequence, PauseText, ResumeText, WaitForFlag, MoveNPC, TextDyn
)
from app.game.roster import player
 # tiny wrapper we defined earlier

OakLabScript = [
    T("Now, there are three Pokémon here."),
    Wait(400),
    T("The Pokémon are kept inside these Poké Balls."),
    Wait(400),
    T("When I was young, I was a serious Pokémon Trainer, but now in my old age I only have these three left."),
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

    T("I’ll take this one, then!"),
    T("Very well. If a wild Pokémon appears, your Pokémon can battle it."),
    TextDyn(lambda gs: f"Wait, {gs.bnk.player.name}! Let’s check out our Pokémon! Come on, I’ll take you on.")
]
