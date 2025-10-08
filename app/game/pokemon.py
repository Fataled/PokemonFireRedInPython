from __future__ import annotations

import random
from itertools import chain
from math import floor
from typing import Iterable, Iterator, List, Sequence, get_origin

from app.game import pkmnItems
# ---- external registries you already have ----
from app.game.pokeDex import *  # provides POKEDEX, Species, etc.
from app.game.pokemonMoves import PokemonMove, StageEffect     # and your MOVES/MOVES dicts if needed

# --- type chart + constants ---
type_chart = {
    "Normal":  {"Rock": 0.5, "Ghost": 0.0, "Steel": 0.5},
    "Fire":    {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 2.0, "Bug": 2.0, "Rock": 0.5, "Dragon": 0.5, "Steel": 2.0},
    "Water":   {"Fire": 2.0, "Water": 0.5, "Grass": 0.5, "Ground": 2.0, "Rock": 2.0, "Dragon": 0.5},
    "Electric":{"Water": 2.0, "Electric": 0.5, "Grass": 0.5, "Ground": 0.0, "Flying": 2.0, "Dragon": 0.5},
    "Grass":   {"Fire": 0.5, "Water": 2.0, "Grass": 0.5, "Poison": 0.5, "Ground": 2.0, "Flying": 0.5,
                "Bug": 0.5, "Rock": 2.0, "Dragon": 0.5, "Steel": 0.5},
    "Ice":     {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 0.5, "Ground": 2.0, "Flying": 2.0,
                "Dragon": 2.0, "Steel": 0.5},
    "Fighting":{"Normal": 2.0, "Ice": 2.0, "Poison": 0.5, "Flying": 0.5, "Psychic": 0.5,
                "Bug": 0.5, "Rock": 2.0, "Ghost": 0.0, "Dark": 2.0, "Steel": 2.0, "Fairy": 0.5},
    "Poison":  {"Grass": 2.0, "Poison": 0.5, "Ground": 0.5, "Rock": 0.5, "Ghost": 0.5, "Steel": 0.0, "Fairy": 2.0},
    "Ground":  {"Fire": 2.0, "Electric": 2.0, "Grass": 0.5, "Poison": 2.0, "Flying": 0.0, "Bug": 0.5, "Rock": 2.0, "Steel": 2.0},
    "Flying":  {"Electric": 0.5, "Grass": 2.0, "Fighting": 2.0, "Bug": 2.0, "Rock": 0.5, "Steel": 0.5},
    "Psychic": {"Fighting": 2.0, "Poison": 2.0, "Psychic": 0.5, "Dark": 0.0, "Steel": 0.5},
    "Bug":     {"Fire": 0.5, "Fighting": 0.5, "Poison": 0.5, "Flying": 0.5, "Psychic": 2.0,
                "Ghost": 0.5, "Dark": 2.0, "Steel": 0.5, "Fairy": 0.5, "Grass": 2.0},
    "Rock":    {"Fire": 2.0, "Ice": 2.0, "Fighting": 0.5, "Ground": 0.5, "Flying": 2.0, "Bug": 2.0, "Steel": 0.5},
    "Ghost":   {"Normal": 0.0, "Psychic": 2.0, "Ghost": 2.0, "Dark": 0.5},
    "Dragon":  {"Dragon": 2.0, "Steel": 0.5, "Fairy": 0.0},
    "Dark":    {"Fighting": 0.5, "Psychic": 2.0, "Ghost": 2.0, "Dark": 0.5, "Fairy": 0.5},
    "Steel":   {"Fire": 0.5, "Water": 0.5, "Electric": 0.5, "Ice": 2.0, "Rock": 2.0, "Steel": 0.5, "Fairy": 2.0},
    "Fairy":   {"Fire": 0.5, "Fighting": 2.0, "Poison": 0.5, "Dragon": 2.0, "Dark": 2.0, "Steel": 0.5},
}

NATURES = {
    "Hardy": {"increase": None, "decrease": None, "mult": {"up": 1.0, "down": 1.0}},
    "Lonely": {"increase": "Atk", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Brave": {"increase": "Atk", "decrease": "Spe", "mult": {"up": 1.1, "down": 0.9}},
    "Adamant": {"increase": "Atk", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Naughty": {"increase": "Atk", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Bold": {"increase": "Def", "decrease": "Atk", "mult": {"up": 1.1, "down": 0.9}},
    "Docile": {"increase": None, "decrease": None, "mult": {"up": 1.0, "down": 1.0}},
    "Relaxed": {"increase": "Def", "decrease": "Spe", "mult": {"up": 1.1, "down": 0.9}},
    "Impish": {"increase": "Def", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Lax": {"increase": "Def", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Timid": {"increase": "Spe", "decrease": "Atk", "mult": {"up": 1.1, "down": 0.9}},
    "Hasty": {"increase": "Spe", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Serious": {"increase": None, "decrease": None, "mult": {"up": 1.0, "down": 1.0}},
    "Jolly": {"increase": "Spe", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Naive": {"increase": "Spe", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Modest": {"increase": "SpA", "decrease": "Atk", "mult": {"up": 1.1, "down": 0.9}},
    "Mild": {"increase": "SpA", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Quiet": {"increase": "SpA", "decrease": "Spe", "mult": {"up": 1.1, "down": 0.9}},
    "Bashful": {"increase": None, "decrease": None, "mult": {"up": 1.0, "down": 1.0}},
    "Rash": {"increase": "SpA", "decrease": "SpD", "mult": {"up": 1.1, "down": 0.9}},
    "Calm": {"increase": "SpD", "decrease": "Atk", "mult": {"up": 1.1, "down": 0.9}},
    "Gentle": {"increase": "SpD", "decrease": "Def", "mult": {"up": 1.1, "down": 0.9}},
    "Sassy": {"increase": "SpD", "decrease": "Spe", "mult": {"up": 1.1, "down": 0.9}},
    "Careful": {"increase": "SpD", "decrease": "SpA", "mult": {"up": 1.1, "down": 0.9}},
    "Quirky": {"increase": None, "decrease": None, "mult": {"up": 1.0, "down": 1.0}},
}
DEFAULT_IVS = {"HP": 0, "Atk": 0, "Def": 0, "SpA": 0, "SpD": 0, "Spe": 0}
STAT_KEYS = ("HP", "Atk", "SpA", "Def", "SpD", "Spe")
levelCap = 100

Status_Conditions = {
    "Burn": False, "Sleep": 0, "Paralyze": False, "Poison": False, "Frozen": 0, "Flinch": 0, "Confusion": 0
}

# expand StatChanges to include accuracy/evasion and a crit stage
StatChanges = {"Atk": 0, "Def": 0, "SpA": 0, "SpD": 0, "Spe": 0, "Acc": 0, "Eva": 0}
# --- math helpers ---
def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min(value, max_value), min_value)

def _floor(x: float) -> int:
    return int(x // 1)

def calc_hp(base: int, L: int, IV: int = 0) -> int:
    return _floor(((2 * base + IV) * L) / 100) + L + 10

def calc_stat(base: int, L: int, IV: int = 0) -> int:
    core = _floor(((2 * base + IV) * L) / 100) + 5
    return _floor(core)

# --- stage helpers (stats vs. accuracy/evasion use different formulas) ---
def stage_mult_stat(stage: int) -> float:
    # -6..+6 ; stats: (2+st)/2  or  2/(2-st)
    stage = max(-6, min(6, stage))
    return (2 + stage) / 2 if stage >= 0 else 2 / (2 - stage)

def stage_mult_acc_eva(stage: int) -> float:
    # -6..+6 ; accuracy/evasion: (3+st)/3 or 3/(3-st)
    stage = max(-6, min(6, stage))
    return (3 + stage) / 3 if stage >= 0 else 3 / (3 - stage)

# --- stat math (baseline only) ---
def recompute_stats(p, keep_hp_ratio: bool = True) -> None:
    """
    Recompute raw stats from species base stats + IVs at the Pokémon's current level.
    - NO nature, NO stages, NO status are applied here. Do those in:
        p.apply_nature(); p.recompute_effective_stats()
    - By default, preserves current HP percentage when max HP changes.

    Args:
        p: Pokemon instance (expects .base_stats, .ivs, .level_from_xp(), .stats dict)
        keep_hp_ratio: if True, preserve HP% when max_hp changes; else set HP to full.
    """
    # pull bases/ivs defensively
    base = getattr(p, "base_stats", {}) or {}
    ivs  = getattr(p, "ivs", {}) or {}

    # ensure required keys exist
    for k in ("HP", "Atk", "Def", "SpA", "SpD", "Spe"):
        base[k] = int(base.get(k, 0) or 0)
        ivs[k]  = int(ivs.get(k, 0)  or 0)

    # determine level (supports either xp-based or fallback .level)
    if hasattr(p, "level_from_xp") and callable(p.level_from_xp):
        L = int(p.level_from_xp())
    else:
        L = int(getattr(p, "level", 1) or 1)

    # remember old HP/max for ratio preservation
    old_max = int(getattr(p, "max_hp", 0) or 0)
    old_hp  = None
    if hasattr(p, "stats") and isinstance(getattr(p, "stats"), dict):
        old_hp = getattr(p, "stats").get("HP", None)

    # compute baseline (EVs assumed 0; add later if you introduce EVs)
    new_max = calc_hp(base["HP"], L, ivs["HP"])
    atk = calc_stat(base["Atk"], L, ivs["Atk"])
    dfn = calc_stat(base["Def"], L, ivs["Def"])
    spa = calc_stat(base["SpA"], L, ivs["SpA"])
    spd = calc_stat(base["SpD"], L, ivs["SpD"])
    spe = calc_stat(base["Spe"], L, ivs["Spe"])

    # ensure stats dict exists
    if not hasattr(p, "stats") or not isinstance(p.stats, dict):
        p.stats = {}

    # write new baseline stats
    p.max_hp = int(new_max)
    p.stats["Atk"] = int(atk)
    p.stats["Def"] = int(dfn)
    p.stats["SpA"] = int(spa)
    p.stats["SpD"] = int(spd)
    p.stats["Spe"] = int(spe)

    # HP handling
    if keep_hp_ratio and old_max > 0 and old_hp is not None:
        ratio = max(0.0, min(1.0, float(old_hp) / float(old_max)))
        p.stats["HP"] = max(0, int(round(p.max_hp * ratio)))
    else:
        p.stats["HP"] = int(p.max_hp)

# ---------- MoveSet ----------
from dataclasses import dataclass

@dataclass(slots=True)
class LearnedMove:
    move: PokemonMove
    pp: int
    max_pp: int

    @classmethod
    def from_move(cls, mv: PokemonMove) -> "LearnedMove":
        # copy starting PP from the move’s defined power_points
        start_pp = getattr(mv, "power_points", 0) or 0
        return cls(move=mv, pp=start_pp, max_pp=start_pp)


class MoveSet:
    """This entire classes goal is to force pokemon to only have 4 moves max and control how moves get added, removed, swapped and forgotten"""
    __slots__ = ("_data",)
    MAX = 4

    def __init__(self, moves: Iterable[PokemonMove | LearnedMove] = ()):
        self._data: list[LearnedMove] = []
        for m in moves:
            self.add(m)

    def __iter__(self) -> Iterator[LearnedMove]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __getitem__(self, i: int) -> LearnedMove:
        return self._data[i]

    def __contains__(self, m: PokemonMove | LearnedMove) -> bool:
        name = (m.move.name if isinstance(m, LearnedMove) else m.name)
        return any(lm.move.name == name for lm in self._data)

    def add(self, m: PokemonMove | LearnedMove) -> None:
        if len(self._data) >= self.MAX:
            raise ValueError("Move limit reached. Forget or replace a move first.")
        lm = m if isinstance(m, LearnedMove) else LearnedMove.from_move(m)
        # de-dupe by name
        if lm not in self:
            self._data.append(lm)

    def remove(self, index: int) -> LearnedMove:
        return self._data.pop(index)

    def replace(self, index: int, m: PokemonMove | LearnedMove) -> None:
        lm = m if isinstance(m, LearnedMove) else LearnedMove.from_move(m)
        self._data[index] = lm

    def to_list(self) -> list[LearnedMove]:
        return list(self._data)

    def to_names(self) -> list[str]:
        return [lm.move.name for lm in self._data]

# ---------- Pokemon ----------
@dataclass(slots=True)
class Pokemon:
    # --- required (no defaults) must come first ---
    species: "Species"
    xp: int
    # --- optionals / defaults ---
    shiny: bool = False
    max_hp: int = 0
    frontImg: Optional[pygame.Surface] = None
    backImg: Optional[pygame.Surface] = None
    moves: MoveSet = field(default_factory=MoveSet)
    base_stats: dict[str, int] = field(default_factory=dict)
    stats: dict[str, float] = field(default_factory=dict)
    ivs: dict[str, int] = field(default_factory=lambda: DEFAULT_IVS.copy())
    statusConditions: dict[str, bool | int] = field(default_factory=lambda: Status_Conditions.copy())
    ability: Optional[str] = None
    nickname: Optional[str] = None
    nature: Optional[str] = None
    effStats: dict[str, float] = field(default_factory=dict)
    statChanges: dict[str, int] = field(default_factory=lambda: StatChanges.copy())
    crit_stage: int = 0

    # --- internal flags / snapshots (not in __init__) ---
    _is_leveling: bool = field(default=False, init=False, repr=False, compare=False)
    _is_level_syncing: bool = field(default=False, init=False, repr=False, compare=False)
    _level_checked: int = field(default=0, init=False, repr=False, compare=False)

    def __post_init__(self):
            if not self.base_stats:
                self.base_stats = dict(self.species.stats())
            # normalize keys
            normalized: dict[str, int] = {}
            for k, v in self.base_stats.items():
                if k not in STAT_KEYS:
                    raise KeyError(f"Unknown stat '{k}'. Use one of {STAT_KEYS}.")
                if not isinstance(v, int) or v < 0:
                    raise TypeError(f"Stat '{k}' must be a non-negative int")
                normalized[k] = v
            for k in STAT_KEYS:
                normalized.setdefault(k, 0)
            self.base_stats = normalized

            if self.ability is None and getattr(self.species, "ability", None):
                self.ability = self.species.ability

            # initialize computed stats
            self.apply_nature()
            self.effStats = self.stats.copy()
            self.recompute_effective_stats()
            self._level_checked = self.level_from_xp()

    @property
    def name(self):
        return self.species.name

        # --- convenience APIs for moves ---

    def get_move(self, index: int) -> LearnedMove:
        return self.moves[index]

    def spend_pp(self, index: int, amount: int = 1) -> bool:
        lm = self.get_move(index)
        if lm.pp < amount:
            return False
        lm.pp -= amount
        return True

    def restore_pp(self, index: int, amount: int) -> None:
        lm = self.get_move(index)
        lm.pp = min(lm.max_pp, lm.pp + amount)

    def add_move(self, mv: PokemonMove) -> bool:
        """Append if room and not duplicate. Returns True if learned."""
        if mv in self.moves:
            return False
        if len(self.moves) < MoveSet.MAX:
            self.moves.add(mv)
            return True
        return False

    def replace_move(self, index: int, mv: PokemonMove) -> None:
        self.moves.replace(index, mv)

        # --- level / learning loop now in the instance ---

    def evolvePkMn(self):
        """Checks if a pokemon can evolve if it can try and evolve it change and recompute its stats"""
        ea = getattr(self.species, "evolves_at", None)
        et = getattr(self.species, "evolves_to", None)
        if ea is None or et is None:
            return  # not eligible to evolve

        if self.level_from_xp() < ea:
            return  # not high enough level yet

        # --- snapshot HP ratio before touching species/stats ---
        old_max = getattr(self, "max_hp", 0) or None
        old_hp = self.stats.get("HP") if getattr(self, "stats", None) else None
        ratio = (old_hp / old_max) if (old_hp is not None and old_max) else 1.0

        # --- swap species ---
        new_species = POKEDEX[et]
        self.species = new_species

        # --- refresh base stats from species ---
        try:
            # if species.stats is a dict attribute:
            if isinstance(getattr(new_species, "stats", None), dict):
                self.base_stats = dict(new_species.stats)
            else:
                # if species.stats() is a method returning a dict/tuple:
                self.base_stats = dict(new_species.stats())  # ok if callable
        except Exception:
            # fall back to whatever was there; better to not crash mid-battle
            pass

        # --- recompute full derived stats, including max_hp ---
        # Order matters: base -> derived -> nature -> finalize derived again
        self.recompute_effective_stats()
        self.apply_nature()
        self.recompute_effective_stats()

        # --- restore HP proportionally to the new max ---
        if old_max and (old_hp is not None):
            # clamp ratio to [0,1] just in case
            r = max(0.0, min(1.0, ratio))
            # IMPORTANT: ensure max_hp is stored on self (some code keeps it in stats["HP"])
            new_max = getattr(self, "max_hp", None) or int(self.stats.get("HP", 0))
            self.max_hp = new_max
            self.stats["HP"] = max(1, int(round(new_max * r)))

        # --- swap sprites (respect shiny) ---
        if self.shiny:
            self.frontImg = new_species.shinyFront
            self.backImg = new_species.shinyBack
        else:
            self.frontImg = new_species.frontImg
            self.backImg = new_species.backImg

    def sync_level(self, on_learn_move=None) -> None:
        """
        Detect crossed level thresholds since last sync; update stats; handle learns/evo.
        Does NOT mutate XP or force levels—purely processes consequences of current XP.
        """
        # re-entrancy guard
        if getattr(self, "_is_level_syncing", False):
            return
        self._is_level_syncing = True
        try:
            old_level = self._level_checked
            new_level = self.level_from_xp()
            if new_level <= old_level:
                return  # nothing to do

            # Recompute stats once after the level change is recognized
            recompute_stats(self)
            self.apply_nature()
            self.recompute_effective_stats()

            # Fire per-level events exactly once each
            for L in range(old_level + 1, new_level + 1):
                self._try_learn_moves_at_level(L, on_learn_move=on_learn_move)
                if hasattr(self, "try_evolve_at_level"):
                    self.try_evolve_at_level(L)


            # Mark processed
            self._level_checked = new_level
        finally:
            self._is_level_syncing = False

    def _default_learn_prompt(
            self,
            new_move,
            screen: pygame.Surface | None = None,
            clock: pygame.time.Clock | None = None,
            bg_path="app/data/png_Files/LearnNewMove.png",
            font_path="app/data/fonts/PKMN RBYGSC.ttf",
            move_max: int = 4,
    ) -> int | None:
        """Returns -1 (learn in empty slot), 0..3 (replace), or None (cancel)."""

        # Resolve screen
        created_temp_window = False
        if screen is None:
            screen = pygame.display.get_surface()
            if screen is None:
                pygame.display.set_mode((400, 400))  # minimal temporary window
                created_temp_window = True
                screen = pygame.display.get_surface()

        # Resolve clock
        if clock is None:
            clock = pygame.time.Clock()

        W, H = screen.get_width(), screen.get_height()
        bg = pygame.image.load(bg_path)
        bg = pygame.transform.scale(bg, (W, H))

        font10 = pygame.font.Font(font_path, 10)
        font12 = pygame.font.Font(font_path, 12)
        font14 = pygame.font.Font(font_path, 14)

        # Layout for 400x400 art
        slot_rects = [pygame.Rect(180, 35 + i * 60, 200, 45) for i in range(4)]
        msg_rect = pygame.Rect(5, 330, 300, 65)
        ok_rect = pygame.Rect(315, 345, 80, 35)

        def draw_button(rect, label, enabled=True, selected=False):
            #pygame.draw.rect(screen, (255, 255, 255) if selected else (0, 0, 0), rect, 1)
            color = (20, 20, 20) if enabled else (120, 120, 120)
            t = font12.render(label, True, color)
            screen.blit(t, (rect.x + 10, rect.y + 14))

        def draw_msg(lines):
            pygame.draw.rect(screen, (255, 255, 255), msg_rect)
            pygame.draw.rect(screen, (0, 0, 0), msg_rect, 2)
            y = msg_rect.y + 6
            for line in lines:
                screen.blit(font10.render(line, True, (0, 0, 0)), (msg_rect.x , y))
                y += 16

        wanting = f"{self.name} wants to learn {new_move.name}!"
        new_move_line = (f"{new_move.name} " "\n"
                         f"({new_move.type}) Pow {getattr(new_move, 'base_power', '?')}")

        selecting_forget = len(self.moves) >= move_max
        hover_idx = None

        # Event loop (modal)
        running = True
        result: int | None = None
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    result = None
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    result = None
                    running = False
                elif event.type == pygame.MOUSEMOTION and selecting_forget:
                    hover_idx = None
                    for i, r in enumerate(slot_rects):
                        if i < len(self.moves) and r.collidepoint(event.pos):
                            hover_idx = i
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    if selecting_forget:
                        for i, r in enumerate(slot_rects):
                            if i < len(self.moves) and r.collidepoint((mx, my)):
                                result = i
                                running = False
                                break
                        if ok_rect.collidepoint((mx, my)):
                            result = None
                            running = False
                    else:
                        if ok_rect.collidepoint((mx, my)):
                            result = -1
                            running = False
                        else:
                            # clicking a slot cancels
                            for r in slot_rects:
                                if r.collidepoint((mx, my)):
                                    result = None
                                    running = False
                                    break

            screen.blit(bg, (0, 0))
            screen.blit(font14.render(new_move_line, True, (0, 0, 0)), (200, 280))

            if selecting_forget:
                for i, r in enumerate(slot_rects):
                    if i < len(self.moves):
                        mv = getattr(self.moves[i], "move", self.moves[i])
                        label = f"{mv.name} ({mv.type}) {getattr(mv, 'base_power', '')}"
                        draw_button(r, label, True, selected=(hover_idx == i))
                    else:
                        draw_button(r, "—", enabled=False)
                draw_msg([wanting, "But it already knows 4 moves.", "Choose a move to forget, or Cancel."])
                #pygame.draw.rect(screen, (0, 0, 0), ok_rect, 1)
                screen.blit(font14.render("Cancel", True, (255, 255, 255,)), (ok_rect.x, ok_rect.y+7))
            else:
                for r in slot_rects: draw_button(r, "—", enabled=False)
                draw_msg([wanting, "It can learn it now.", "Press Learn (purple) or click a slot to cancel."])
                pygame.draw.rect(screen, (0, 0, 0), ok_rect, 2)
                screen.blit(font14.render("Learn", True, (255, 255, 255)), (ok_rect.x, ok_rect.y + 7))

            pygame.display.flip()
            clock.tick(60)

        # Clean up temp window if we created one just for this prompt
        if created_temp_window:
            pygame.display.quit()

        return result

    def _try_learn_moves_at_level(self, level: int, on_learn_move=None) -> None:
        learnset = getattr(self.species, "moves_lvl", {}) or {}
        to_learn = list(learnset.get(level, ()))
        if not to_learn:
            return

        chooser = on_learn_move or (lambda p, mv, ms: self._default_learn_prompt(mv))
        for mv in to_learn:
            # skip if already known
            if mv in self.moves:
                continue
            decision = chooser(self, mv, self.moves)
            if decision is None:
                continue
            if decision == -1:
                # append if room
                if len(self.moves) < MoveSet.MAX:
                    self.moves.add(mv)
            else:
                if 0 <= decision < len(self.moves):
                    self.replace_move(decision, mv)

    def level_from_xp(self) -> int:
        return min(levelCap, self.xp // 100 + 1)

    def add_xp(self, amount: int) -> None:
        self.xp = max(0, min(self.xp + amount, levelCap * 100))

    def xp_to_next_level(self) -> int:
        lvl = self.level_from_xp()
        return 0 if lvl >= levelCap else (lvl * 100) - self.xp

    def apply_nature(self) -> None:
        if not self.nature or self.nature not in NATURES:
            return
        data = NATURES[self.nature]
        up, down = data["increase"], data["decrease"]
        mult_up, mult_down = data["mult"]["up"], data["mult"]["down"]
        s = self.stats.copy()
        if up in s:
            s[up] = _floor(s[up] * mult_up)
        if down in s:
            s[down] = _floor(s[down] * mult_down)
        self.stats.update(s)
        self.effStats = self.stats.copy()

    # in app/game/pokemon.py

    def recompute_effective_stats(self) -> None:
        # --- DEFENSIVE INIT: make sure self.stats has the 6 core keys ---
        if not isinstance(self.stats, dict) or not all(
                k in self.stats for k in ("HP", "Atk", "Def", "SpA", "SpD", "Spe")):
            # populate missing stats from current level/base/IVs
            recompute_stats(self)
            if not isinstance(self.stats, dict):
                self.stats = {}
            # after recompute_stats we should have them; if not, set sane fallbacks
            for k in ("HP", "Atk", "Def", "SpA", "SpD", "Spe"):
                self.stats.setdefault(k, 1)

        eff = {
            "HP": self.stats["HP"],
            "Atk": self.stats["Atk"],
            "Def": self.stats["Def"],
            "SpA": self.stats["SpA"],
            "SpD": self.stats["SpD"],
            "Spe": self.stats["Spe"],
        }

        # apply stages
        for key in ("Atk", "Def", "SpA", "SpD", "Spe"):
            st = int(self.statChanges.get(key, 0))
            eff[key] = max(1, int(eff[key] * stage_mult_stat(st)))

        # statuses after stages
        if self.statusConditions.get("Burn") and getattr(self, "ability", None) != "Guts":
            eff["Atk"] = max(1, eff["Atk"] // 2)
        if self.statusConditions.get("Paralyze"):
            eff["Spe"] = max(1, int(eff["Spe"] * 0.5))

        self.effStats = eff

    def applyStatStages(self, stat: str, stage: int, target: Optional["Pokemon"] = None):
        stage = max(-6, min(6, stage))
        if target is None:
            self.statChanges[stat] = stage
        else:
            target.statChanges[stat] = stage
        # after updating stages, recompute effective
        (target or self).recompute_effective_stats()

    def tick_status_start_of_turn(self) -> bool:
        sleep_left = int(self.statusConditions.get('Sleep', 0) or 0)
        frozen_left = int(self.statusConditions.get('Frozen', 0) or 0)

        if sleep_left > 0:
            sleep_left -= 1
            self.statusConditions['Sleep'] = sleep_left
            return True  # loses action this turn

        if frozen_left > 0:
            # stays frozen unless thawed by fire hit elsewhere
            return True

        # 25% fully paralyzed
        if self.statusConditions.get('Paralyze', False) and random.random() < 0.25:
            return True

        return False

    def tick_status_end_of_turn(self) -> None:
        # choose 1/16 chip (classic gens)
        dot = 1.0 / 16.0
        if self.statusConditions.get('Burn'):
            self.stats['HP'] = int(self.stats['HP'] - dot * self.max_hp)
        if self.statusConditions.get('Poison'):
            self.stats['HP'] = int(self.stats['HP'] - dot * self.max_hp)
        self.stats['HP'] = max(0, self.stats['HP'])


# --- helpers ---
def ranomizeIvs() -> dict[str, int]:
    randomIvs = DEFAULT_IVS.copy()
    for k in randomIvs:
        randomIvs[k] = random.randint(0, 31)
    return randomIvs

def createPokemon(name: str, moveset: list[PokemonMove] | MoveSet,
                  nickname: Optional[str] = None, nature: Optional[str] = None, shiny: bool = False) -> Pokemon:
    sp = POKEDEX[name]
    if nature is None:
        nature = random.choice(list(NATURES.keys()))
    ms = moveset if isinstance(moveset, MoveSet) else MoveSet(moveset)

    if not shiny and random.randint(1, 8192) == 1:
        shiny = True

    front = sp.shinyFront if shiny else sp.frontImg
    back = sp.shinyBack if shiny else sp.backImg

    pkmn = Pokemon(
        species=sp, xp=0, shiny=shiny, frontImg=front, backImg=back, moves=ms,
        nickname=nickname, nature=nature, ivs=ranomizeIvs()
    )
    pkmn.apply_nature()
    pkmn.effStats = pkmn.stats.copy()
    return pkmn

def clamp_stage(x: int) -> int:
    return max(-6, min(6, x))

def apply_effect_structured(effect: StageEffect | str | None, attacker: Pokemon, target: Pokemon):
    if isinstance(effect, StageEffect):
        who = attacker if effect.target == "user" else target
        who.statChanges[effect.stat] = clamp_stage(who.statChanges.get(effect.stat, 0) + effect.delta)
        attacker.applyStatStages(effect.stat, who.statChanges[effect.stat], who if who is not attacker else attacker)
        return True
    return False

def levelup_pool(species, level: int) -> List[PokemonMove]:
    pool = list(chain.from_iterable(
        moves for lvl, moves in getattr(species, "moves_lvl", {}).items() if lvl <= level
    ))
    seen = set()
    unique: List[PokemonMove] = []
    for mv in pool:
        if mv.name not in seen:
            unique.append(mv)
            seen.add(mv.name)
    return unique

def pick_random_levelup_moves(species, level: int, k: int = 2, rng: random.Random | None = None) -> List[PokemonMove]:
    pool = levelup_pool(species, level)
    if not pool:
        return []
    r = rng or random
    k = min(k, len(pool))
    return r.sample(pool, k)

def createWildPokemon(name: str, LzZone: int, shiny: bool = False) -> Pokemon:
    sp = POKEDEX[name]
    nature = random.choice(list(NATURES.keys()))

    if not shiny and random.randint(1, 8192) == 1:
        shiny = True

    front = sp.shinyFront if shiny else sp.frontImg
    back = sp.shinyBack if shiny else sp.backImg

    pkmn = Pokemon(
        species=sp, xp=0, shiny=shiny, nature=nature, frontImg=front, backImg=back, ivs=ranomizeIvs()
    )

    # randomize zone-based level via XP
    min_xp = LzZone * 100
    max_xp = (LzZone + 5) * 100
    pkmn.add_xp(random.randint(min_xp, max_xp))
    pkmn.recompute_effective_stats()

    # moves: level-up + a couple TMs up to 4 total
    ms = MoveSet(pick_random_levelup_moves(sp, pkmn.level_from_xp(), k=2))
    tm_list = list(getattr(sp, "moves_tm", []))
    random.shuffle(tm_list)
    for tm in tm_list:
        if len(ms) >= MoveSet.MAX:
            break
        if tm not in ms:
            ms.add(tm)
    pkmn.moves = ms

    pkmn.apply_nature()
    pkmn.effStats = pkmn.stats.copy()
    return pkmn

# ---------- Damage helpers ----------
def protect(dmg: float, target: Pokemon):
    """need a better way to do this but its supposed to be the ability for the moves like protect and such"""
    target.stats['HP'] += int(dmg)

def recoil(dmg: float, percentage: float) -> float:
    return dmg * percentage

def burnPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Burn'] = True
        target.recompute_effective_stats()

def paralyzePkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Paralyze'] = True
        target.recompute_effective_stats()

def sleepPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Sleep'] = random.randint(2, 5)

def freezePkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Frozen'] = 1

def poisonPkMn(target: Pokemon, chance: float):
    if random.random() < chance:
        target.statusConditions['Poison'] = True


def stab_power(move: PokemonMove, attacker: Pokemon) -> float:
    """Checks if a move should recieve the st=ame typbe attack bonys"""
    if move.type in attacker.species.types:
        return 2.0 if getattr(attacker, "ability", "") == "Adaptability" else 1.5
    return 1.0

def effectiveness(move: PokemonMove, target: Pokemon, chart=None) -> float and str:
    """Checks how effective the move is
    :returns a multiplier 0, 0.5, 1, 2, 4 and a rating attached to the number as a verbal description
    """
    chart = chart or type_chart
    row = chart.get(move.type, {})
    mult = 1.0
    rating = ""
    for def_type in target.species.types:
        mult *= row.get(def_type, 1.0)
        if mult > 1.0:
            rating = "super effective"
        elif mult < 1.0:
            rating = "not very effective"
        else:
            rating = ""
    return mult, rating

def _compute_hit(move: PokemonMove, attacker: Pokemon, target: Pokemon) -> bool:
    # Moves with 0 accuracy are treated as "always hit" here
    base_acc = getattr(move, "accuracy", 100) or 0
    if base_acc == 0:
        return True

    acc_st = int(attacker.statChanges.get("Acc", 0))
    eva_st = int(target.statChanges.get("Eva", 0))
    acc_mult = stage_mult_acc_eva(acc_st)
    eva_mult = stage_mult_acc_eva(eva_st)
    chance = base_acc * (acc_mult / eva_mult)
    chance = max(1.0, min(100.0, chance))
    return (random.random() * 100.0) <= chance

def _crit_multiplier(attacker: Pokemon, move: PokemonMove) -> float:
    # simple crit stage table; you can tweak to your liking
    # stage 0: 1/24, 1: 1/8, 2: 1/2, >=3: guaranteed
    extra = 0
    if isinstance(getattr(move, "effect", None), str) and "HighCrit" in move.effect:
        extra += 1
    st = max(0, attacker.crit_stage + extra)
    if st >= 3:
        return 1.5
    roll = random.random()
    if st == 2:
        return 1.5 if roll < 0.5 else 1.0
    if st == 1:
        return 1.5 if roll < (1/8) else 1.0
    # stage 0
    return 1.5 if roll < (1/24) else 1.0

def damageCalcs(level: int, power: int, A: float, D: float) -> int:
    s1 = floor((2 * level) / 5) + 2
    s2 = floor(s1 * power * A / max(1, D))
    s3 = floor(s2 / 50)
    return s3 + 2

def _normalize_move(m: PokemonMove | LearnedMove) -> tuple[PokemonMove, Optional[LearnedMove]]:
    if isinstance(m, LearnedMove):
        return m.move, m
    return m, None

def finalDamage(attacker: "Pokemon",
                target: "Pokemon",
                move: "PokemonMove | LearnedMove | None") -> tuple[int, str]:
    """
    Returns (damage, descriptor). Descriptor is a short battle log line.
    - Handles None -> 'dud' move upstream or here.
    - Consumes PP (on hit or miss) only when a LearnedMove is used.
    """
    # Normalize move shape into (base_move, learned)
    if move is None:
        # fall back to a harmless 'dud' move from your registry
        from app.game.pokemonMoves import MOVES
        base_move = MOVES["dud"]          # PokemonMove
        learned = None                    # no PP tracking
    else:
        if isinstance(move, LearnedMove):
            base_move = move.move         # PokemonMove
            learned = move                # LearnedMove
        elif isinstance(move, PokemonMove):
            base_move = move              # PokemonMove
            learned = None
        else:
            # unknown shape
            return 0, ""

    # PP guard (only for learned)
    if learned is not None and learned.pp <= 0:
        msg = f"{attacker.name} has no PP left for {base_move.name}!"
        return 0, msg

    # Make sure stats are up to date
    attacker.recompute_effective_stats()
    target.recompute_effective_stats()

    # Accuracy/evasion
    if not _compute_hit(base_move, attacker, target):
        # Miss still spends PP in mainline games
        if learned is not None:
            learned.pp = max(0, learned.pp - 1)
        return 0, f"{attacker.name}'s {base_move.name} missed!"

    # Pick A/D based on category
    is_physical = (getattr(base_move, "category", "") == "Physical")
    A = attacker.effStats["Atk"] if is_physical else attacker.effStats["SpA"]
    D = target.effStats["Def"] if is_physical else target.effStats["SpD"]

    level = attacker.level_from_xp()
    power = getattr(base_move, "base_power", getattr(base_move, "power", 0))
    base_dmg = damageCalcs(level, power, A, D)

    rand = random.randint(85, 100) / 100.0
    stab = stab_power(base_move, attacker)
    type_mult, rating = effectiveness(base_move, target)
    crit_mult = _crit_multiplier(attacker, base_move)

    modifier = rand * stab * type_mult * crit_mult

    # Fire move can thaw
    if target.statusConditions.get("Frozen") and base_move.type == "Fire":
        target.statusConditions["Frozen"] = 0

    # Apply structured or legacy effects
    if not apply_effect_structured(base_move.effect, attacker, target):
        if isinstance(base_move.effect, str):
            try:
                word, value = base_move.effect.split(" ")
                value = float(value)
            except Exception:
                word, value = base_move.effect, None
            if "Recoil" in word and value is not None:
                attacker.stats["HP"] = max(0, int(attacker.stats["HP"] - recoil(base_dmg, value)))
            elif "Burn" in word and value is not None:
                burnPkMn(target, value)
            elif "Poison" in word and value is not None:
                poisonPkMn(target, value)
            elif "Paralyze" in word and value is not None:
                paralyzePkMn(target, value)
            elif "Sleep" in word and value is not None:
                sleepPkMn(target, value)
            elif "Freeze" in word and value is not None:
                freezePkMn(target, value)

    # Spend PP last (hit)
    if learned is not None:
        learned.pp = max(0, learned.pp - 1)

    dmg = max(1, floor(base_dmg * modifier)) if power > 0 else 0
    desc = f"{attacker.name} used {base_move.name}. {rating}"
    return dmg, desc

# ---------- Trainer ----------
from app.spriteRelated.TrainerImgs import get_trainers, TRAINER_FRONT_IDX, TRAINER_BACK_IDX
TRAINERS = get_trainers()

class Trainer:
    """Trainer object essentially it is just a holder for pokemon"""
    def __init__(self, name: str, party: Sequence[Pokemon], box: Optional[list[Pokemon]] = None,
                 battled: Optional[bool] = False, ImgName: Optional[str] = None,
                 bag: Optional[dict[pkmnItems.Items, int]] = None, front: Optional[bool] = True) -> None:
        self.name = name
        self.party = party
        self.box = box or []
        self.battled = battled
        self.front = front
        self.ImgName = ImgName
        self.battleImg = TRAINERS.front(TRAINER_FRONT_IDX[self.ImgName]) if self.front else TRAINERS.back(TRAINER_BACK_IDX[self.ImgName])
        self.bag = bag or {}

    @property
    def party(self) -> list[Pokemon]:
        return self._party

    @party.setter
    def party(self, value: Sequence[Pokemon]) -> None:
        if get_origin(value) is not None:
            raise TypeError("Pass a real sequence of Pokemon instances, not a typing alias.")
        if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
            raise TypeError("party must be a sequence of Pokemon instances")
        seq = list(value)
        for i, p in enumerate(seq):
            if not hasattr(p, "name"):
                raise TypeError(f"party[{i}] missing required Pokemon attributes")
        self._party = seq

    def partySize(self) -> int:
        return len(self._party)

    def swap_pokemon(self, idx: int | None = None, interactive: bool = True) -> bool | None:
        if idx is not None:
            if not (0 <= idx < len(self.party)):
                return False
            if self.party[idx].stats["HP"] <= 0:
                return False
            if idx != 0:
                self.party[0], self.party[idx] = self.party[idx], self.party[0]
            return True

        if not interactive:
            for i, p in enumerate(self.party):
                if p.stats["HP"] > 0:
                    if i != 0:
                        self.party[0], self.party[i] = self.party[i], self.party[0]
                    return True
            return False

        # CLI fallback
        alive = [(i, p) for i, p in enumerate(self.party) if p.stats["HP"] > 0]
        if not alive:
            print("No Pokémon available!")
            return False

        while True:
            print("\nPick a starting Pokémon:")
            print("0. Cancel")
            for j, (_i, p) in enumerate(alive, start=1):
                print(f"{j}. {p.name} (HP: {p.stats['HP']})")
            raw = input(f"Enter a number 1-{len(alive)} (or q to cancel): ").strip().lower()
            if raw in {"q", "quit", "0"}:
                return False
            try:
                choice = int(raw) - 1
            except ValueError:
                print("Please enter a number.")
                continue
            if not (0 <= choice < len(alive)):
                print("Out of range.")
                continue
            idx = alive[choice][0]
            if idx != 0:
                self.party[0], self.party[idx] = self.party[idx], self.party[0]
            return True

    def add_pokemon(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        self.party.append(pokemon)

    def remove_pokemon(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        self.party.remove(pokemon)

    def move_to_box(self, pokemon: Pokemon):
        if not isinstance(pokemon, Pokemon):
            raise TypeError(f"pokemon must be Pokemon, got {type(pokemon).__name__}")
        if pokemon not in self.party:
            raise IndexError(f"pokemon[{pokemon}] not in your party")
        self.box.append(pokemon)
        self.party.remove(pokemon)

    def party_wiped(self) -> bool:
        return not any(p.stats["HP"] > 0 for p in self.party)

    def ai_send_next(self) -> Optional[Pokemon]:
        for i, p in enumerate(self.party):
            if p and p.stats["HP"] > 0:
                self.swap_pokemon(i, False)
                return self.party[0]
        return None

    def catchPkMn(self, pokemon: Pokemon, ballChosen: pkmnItems.Items) -> bool | None:
        from app.engine import world as Gl
        if Gl.gameState == 'battle':
            print("You cannot catch another Trainer's Pokémon.")
            return None
        if ballChosen.itemType != 'pokeball':
            print(f"not a pokeball, {ballChosen.itemType}")
            return None

        count = self.bag.get(ballChosen, 0)
        if count <= 0:
            self.bag[ballChosen] = 0
            print(f"You have no {ballChosen.name}")
            return None

        # spend the ball
        self.bag[ballChosen] = count - 1

        catchRate = pokemon.species.catchRate
        rng = (catchRate * (ballChosen.catchRateModifier or 1.0)) / 225.0

        if random.random() < rng:
            if self.partySize() < 6:
                self.add_pokemon(pokemon)
            else:
                self.move_to_box(pokemon)
            return True
        return False

    def healPkMn(self, potionChosen: pkmnItems.Items, chosenPokemon: int = 0):
        if potionChosen.itemType != 'potion':
            return
        count = self.bag.get(potionChosen, 0)
        if count <= 0:
            self.bag[potionChosen] = 0
            return

        mon = self.party[chosenPokemon]
        healed = False
        if potionChosen.healPercentage is not None:
            healAmount = int(mon.max_hp * (potionChosen.healPercentage / 100.0))
            mon.stats["HP"] = int(clamp(mon.stats["HP"] + healAmount, 0, mon.max_hp))
            healed = True
        elif potionChosen.healValue is not None:
            mon.stats["HP"] = int(clamp(mon.stats["HP"] + potionChosen.healValue, 0, mon.max_hp))
            healed = True

        if healed:
            self.bag[potionChosen] = count - 1

    def revivePkMn(self, reviveChosen: pkmnItems.Items, chosenPokemon: int):
        if reviveChosen.itemType != 'revive':
            return
        count = self.bag.get(reviveChosen, 0)
        if count <= 0:
            self.bag[reviveChosen] = 0
            return
        mon = self.party[chosenPokemon]
        if mon.stats["HP"] != 0:
            return
        if reviveChosen.name.lower() == 'max revive':
            mon.stats["HP"] = mon.max_hp
        else:
            mon.stats["HP"] = int(mon.max_hp * 0.5)
        self.bag[reviveChosen] = count - 1

    def teachMove(self, move: PokemonMove) -> None:
        self.party[0]._default_learn_prompt(move)

    def did_party_die(self) -> bool:
        """Did the party die...."""
        party = [p for p in getattr(self, "party", []) if p is not None]
        if not party:
            return True
        if not any(p.stats["HP"] > 0 for p in party):
            return True
        if party[0].stats["HP"] <= 0:
            nxt = check_if_pokemon_ded(party[0], self)
            return nxt is None
        return False

def check_if_pokemon_ded(pokemon: Pokemon, trainer: Trainer) -> Optional[Pokemon]:
    """Did the pokemon die...."""
    if pokemon.stats["HP"] <= 0:
        # try to send next; if none, return None
        if not trainer.swap_pokemon(None, False):
            return None
        return trainer.party[0]
    return pokemon