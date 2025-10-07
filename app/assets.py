from __future__ import annotations

"""
Centralized asset loader.

Usage (package import style):
    from .spriteRelated import load_all, get_asset
    ASSETS = load_all()
    img = get_asset("pokeball")

This module is resilient:
- Tries multiple base folders ("png_Files/", "app/data/png_Files/")
- Uses convert_alpha() when a display is available
- Scales and transforms common UI sprites
- Returns a dict you can pass around, and also caches for get_asset()

However I barely use this because it's just eaier for each file to just 
import it and its not needed however it was fun to make and learn about
"""

import os
from typing import Dict, Optional, Tuple, Iterable

import pygame

# ————————————————————————————————————————————
# Configurable search roots for your repo layout
# ————————————————————————————————————————————
_SEARCH_ROOTS: Tuple[str, ...] = (
    "png_Files",               # current project root style
    "data/png_Files",     # legacy path used in older files
)

# Optional subfolders we know about
_UI_SUB = (
    "ui_files",
)

# Global cache once loaded
_CACHE: Dict[str, pygame.Surface] = {}


def _display_ready() -> bool:
    try:
        return pygame.display.get_init() and pygame.display.get_surface() is not None
    except Exception:
        return False


def _first_existing(path_variants: Iterable[str]) -> Optional[str]:
    for p in path_variants:
        if os.path.exists(p):
            return p
    return None


def _candidates(rel_path: str) -> Tuple[str, ...]:
    """Build candidate absolute/relative paths across known roots & ui subfolders."""
    # Direct under each root
    out = [os.path.join(root, rel_path) for root in _SEARCH_ROOTS]
    # Try with ui subfolders (e.g., ui_files/_arrowPointerRight.png)
    for root in _SEARCH_ROOTS:
        for sub in _UI_SUB:
            out.append(os.path.join(root, sub, rel_path))
    # As-is (allow fully specified rel_path)
    out.append(rel_path)
    return tuple(dict.fromkeys(out))  # dedupe, keep order


def _load_image(rel_path: str) -> pygame.Surface:
    """Load an image trying multiple candidate roots. Raises FileNotFoundError if not found."""
    cands = _candidates(rel_path)
    found = _first_existing(cands)
    if not found:
        raise FileNotFoundError(f"Asset not found for '{rel_path}'. Tried: {cands}")
    img = pygame.image.load(found)
    if _display_ready():
        try:
            img = img.convert_alpha()
        except Exception:
            img = img.convert()
    return img


def _scale_by(img: pygame.Surface, factor: float) -> pygame.Surface:
    # pygame 2.1+ has scale_by; fallback if older
    if hasattr(pygame.transform, "scale_by"):
        return pygame.transform.scale_by(img, factor)
    w, h = img.get_size()
    return pygame.transform.scale(img, (int(w * factor), int(h * factor)))


# ————————————————————————————————————————————
# Public API
# ————————————————————————————————————————————

def load_all() -> Dict[str, pygame.Surface]:
    """Load and return all commonly used battle/UI spriteRelated.

    Also stores them in a global cache for get_asset().
    """
    global _CACHE

    # — Basic battle UI bars & overlays —
    pokeballbar = _load_image("PokeballBar.png")
    pokeballbar = _scale_by(pokeballbar, 2)

    pokeballbarE = pygame.transform.rotate(pokeballbar, 180)
    pokeballbarE = pygame.transform.flip(pokeballbarE, False, True)

    pokeball = _load_image("pokeballNew.png")
    pokeball20 = pygame.transform.scale(pokeball, (20, 20))

    hp_cover = _load_image("HPCover.png")
    hp_cover = _scale_by(hp_cover, 2.2)

    battle_bar = _load_image("MainUIBaNewr.png")
    move_overlay = _load_image("BattleUIOverlay.png")

    # — Arrows / cursors — (multiple legacy names supported)
    arrow_right = None
    for name in ("_arrowPointerRight.png", "arrow_right.png"):
        try:
            arrow_right = _load_image(name)
            break
        except FileNotFoundError:
            continue
    if arrow_right is None:
        # fallback: reuse pokeball as placeholder to avoid crashes
        arrow_right = pokeball20.copy()

    arrow_down = None
    for name in ("_arrowPointerDown.png", "arrow_down.png"):
        try:
            arrow_down = _load_image(name)
            break
        except FileNotFoundError:
            continue
    if arrow_down is None:
        arrow_down = pokeball20.copy()

    # derive up/left from down
    arrow_up = pygame.transform.rotate(arrow_down, 180)
    arrow_left = pygame.transform.rotate(arrow_up, 90)

    # — Selection buttons (party selection) —
    select_img = None
    for name in ("PokemonNotSelected.png",):
        try:
            select_img = _load_image(name)
            select_img = pygame.transform.scale(select_img, (245, 53))
            select_img.set_colorkey((0, 128, 0))
            break
        except FileNotFoundError:
            continue

    selected_img = None
    for name in ("PokemonSelectedButton.png",):
        try:
            selected_img = _load_image(name)
            selected_img = pygame.transform.scale(selected_img, (245, 53))
            break
        except FileNotFoundError:
            continue

    # — Dialogue / text box overlays —
    dialogue_box = None
    for name in ("DiaglogueBox.png", "DialogueBox.png", "DialogueBoxLarge.png"):
        try:
            dialogue_box = _load_image(name)
            break
        except FileNotFoundError:
            continue

    # Build dictionary
    assets: Dict[str, pygame.Surface] = {
        "pokeballbar": pokeballbar,
        "pokeballbarE": pokeballbarE,
        "pokeball": pokeball20,
        "hp_cover": hp_cover,
        "battle_bar": battle_bar,
        "move_overlay": move_overlay,
        "arrow_right": arrow_right,
        "arrow_down": arrow_down,
        "arrow_up": arrow_up,
        "arrow_left": arrow_left,
    }

    if select_img is not None:
        assets["select_img"] = select_img
    if selected_img is not None:
        assets["selected_img"] = selected_img
    if dialogue_box is not None:
        assets["dialogue_box"] = dialogue_box

    # Update global cache
    _CACHE.update(assets)
    return assets


def get_asset(key: str) -> pygame.Surface:
    if key not in _CACHE:
        # Attempt to lazy-load known keys if missing
        # (We keep it simple: reload all rather than guessing single file path)
        load_all()
    return _CACHE[key]


def register_asset(key: str, surf: pygame.Surface) -> None:
    """Allow game code to inject/override spriteRelated at runtime (e.g., reskins)."""
    _CACHE[key] = surf
