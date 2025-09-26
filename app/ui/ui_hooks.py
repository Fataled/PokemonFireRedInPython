# app/ui/ui_hooks.py
from typing import Callable, Optional, Sequence
from app.game.pokemonMoves import MOVES
from app.game.pokemon import createPokemon

starterBulbasaur = createPokemon("Bulbasaur", [MOVES['Tackle'], MOVES['Growl']])
starterCharmander = createPokemon("Charmander", [MOVES['Tackle'], MOVES['Growl']])
starterSquirtle = createPokemon("Squirtle", [MOVES['Tackle'], MOVES['Growl']])
starterBulbasaur.add_xp(5000)
starterCharmander.add_xp(500)
starterSquirtle.add_xp(500)

class UIHooks:
    def __init__(self, gs): self.gs = gs

    def _default_starters(self) -> list:
        return [
            starterBulbasaur,
            starterCharmander,
            starterSquirtle,
        ]

    def open_starter_pokemon_menu(
        self,
        *,
        starters: Optional[Sequence] = None,
        on_done: Callable[[Optional[object]], None],
    ) -> None:
        """Open the modal with real Pokémon objects."""
        from .starter_menu import StarterMenu
        options = list(starters) if starters is not None else self._default_starters()
        self.gs.modal_ui = StarterMenu(self.gs, options, on_done)
