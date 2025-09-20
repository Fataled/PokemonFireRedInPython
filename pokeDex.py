from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Dict, Optional

import pygame


@dataclass(frozen=True)
class Species:
    name: str
    types: Tuple[str, ...]
    base_hp: int
    base_atk: int
    base_def: int
    base_spa: int
    base_spd: int
    base_spe: int
    evolves_at: int | None = None
    evolves_to: str | None = None
    ability: str | None = None
    moves_level: Tuple[str, ...] = ()
    moves_tm: Tuple[str, ...] = ()
    moves_hm: Tuple[str, ...] = ()
    frontImg: Optional[pygame.Surface] = None
    backImg: Optional[pygame.Surface] = None

    def stats(self) -> dict[str, int]:
        return {
            'HP': self.base_hp,
            'Atk': self.base_atk,
            'SpA': self.base_spa,
            'Def': self.base_def,
            'SpD': self.base_spd,
            'Spe': self.base_spe,
        }

import spriteSheet as Ss

def PkMnBackFrames(fw: int, fh: int ):
    w, h = 33, 33
    SCALE = 1
    Color = (248,232,248)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Back).png")
    sprite_sheet = Ss.SpriteSheet(sheet_img)
    img = Ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h, SCALE)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

def PkMnFrontFrames(fw: int, fh: int ):
    w, h = 58, 58
    Color = (255, 0, 0)
    sheet_img = pygame.image.load("png_Files/Game Boy _ GBC - Pokemon Red _ Blue - Pokemon - Pokemon (Color Front).png")
    sprite_sheet = Ss.SpriteSheet(sheet_img)
    img = Ss.SpriteSheet.get_image(sprite_sheet, fw, fh, w, h,origin_col=-0.05, origin_row=0.345*fh)
    scaled_img = pygame.transform.scale(img, (180, 180))
    scaled_img.set_colorkey(Color)
    return scaled_img

POKEDEX: Dict[str, Species] = {
    # ————— Grass line —————
    "Bulbasaur": Species(
        "Bulbasaur", ("Grass","Poison"),
        45, 49, 65, 49, 65, 45,
        16, "Ivysaur", None,
        # level-up
        ("Growl","Tackle","Leech Seed","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        # TMs
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
         "Rest","Substitute"),
        # HMs (R/B)
        ("Cut",),
        frontImg=PkMnFrontFrames(1,0),
        backImg=PkMnBackFrames(0,11)
    ),
    "Ivysaur": Species(
        "Ivysaur", ("Grass","Poison"),
        60, 62, 80, 63, 65, 60,
        32, "Venusaur", None,
        ("Growl","Leech Seed","Tackle","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Mega Drain","SolarBeam","Mimic","Double Team","Reflect","Bide",
         "Rest","Substitute"),
        ("Cut",),
        frontImg=PkMnFrontFrames(3,0),
        backImg=PkMnBackFrames(1,11)
    ),
    "Venusaur": Species(
        "Venusaur", ("Grass","Poison"),
        80, 82, 100, 83, 100, 80,
        None, None, None,
        ("Growl","Leech Seed","Tackle","Vine Whip","PoisonPowder",
         "Razor Leaf","Growth","Sleep Powder","SolarBeam"),
        ("Swords Dance","Toxic","Body Slam","Take Down","Double-Edge","Rage",
         "Hyper Beam","Mega Drain","SolarBeam","Mimic","Double Team",
         "Reflect","Bide","Rest","Substitute"),
        ("Cut",),
        frontImg=PkMnFrontFrames(5,0),
        backImg=PkMnBackFrames(2,11)
    ),

    # ————— Fire line —————
    "Charmander": Species(
        "Charmander", ("Fire",),
        39, 52, 60, 43, 50, 65,
        16, "Charmeleon", None,
        ("Growl","Scratch","Ember","Leer","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Submission","Counter","Seismic Toss","Rage","Dragon Rage",
         "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
         "Skull Bash","Rest","Substitute"),
        ("Cut","Strength"),
        frontImg=PkMnFrontFrames(7,0),
        backImg=PkMnBackFrames(3, 11)
        # (Yellow also allows Fly, but not in R/B)
    ),
    "Charmeleon": Species(
        "Charmeleon", ("Fire",),
        58, 64, 80, 58, 65, 80,
        36, "Charizard", None,
        ("Ember","Growl","Scratch","Leer","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Submission","Counter","Seismic Toss","Rage","Dragon Rage",
         "Dig","Mimic","Double Team","Reflect","Bide","Fire Blast","Swift",
         "Skull Bash","Rest","Substitute"),
        ("Cut","Strength"),
        frontImg=PkMnFrontFrames(9,0),
        backImg=PkMnBackFrames(4, 11)
        # (Yellow: still no Fly until Charizard)
    ),
    "Charizard": Species(
        "Charizard", ("Fire","Flying"),
        78, 84, 109, 78, 85, 100,
        None, None, None,
        ("Ember","Growl","Leer","Scratch","Rage","Slash","Flamethrower","Fire Spin"),
        ("Mega Punch","Swords Dance","Mega Kick","Toxic","Body Slam","Take Down",
         "Double-Edge","Hyper Beam","Submission","Counter","Seismic Toss","Rage",
         "Dragon Rage","Earthquake","Fissure","Dig","Mimic","Double Team",
         "Reflect","Bide","Fire Blast","Swift","Skull Bash","Rest","Substitute"),
        ("Cut","Strength"),
        frontImg=PkMnFrontFrames(11,0),
        backImg=PkMnBackFrames(5, 11)
        # (Yellow ALSO: "Fly")
    ),

    # ————— Water line —————
    "Squirtle": Species(
        "Squirtle", ("Water",),
        44, 48, 50, 65, 64, 43,
        16, "Wartortle", None,
        ("Tackle","Tail Whip","Bubble","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
         "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
         "Skull Bash","Rest","Substitute"),
        ("Surf","Strength"),
        frontImg=PkMnFrontFrames(13,0),
        backImg=PkMnBackFrames(6, 11)
    ),
    "Wartortle": Species(
        "Wartortle", ("Water",),
        59, 63, 65, 80, 80, 58,
        36, "Blastoise", None,
        ("Bubble","Tackle","Tail Whip","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "BubbleBeam","Water Gun","Ice Beam","Blizzard","Submission","Counter",
         "Seismic Toss","Rage","Dig","Mimic","Double Team","Reflect","Bide",
         "Skull Bash","Rest","Substitute"),
        ("Surf","Strength"),
        frontImg=PkMnFrontFrames(15,0),
        backImg=PkMnBackFrames(7, 11)
    ),
    "Blastoise": Species(
        "Blastoise", ("Water",),
        79, 83, 85, 100, 105, 78,
        None, None, None,
        ("Bubble","Tackle","Tail Whip","Water Gun","Bite","Withdraw",
         "Skull Bash","Hydro Pump"),
        ("Mega Punch","Mega Kick","Toxic","Body Slam","Take Down","Double-Edge",
         "Counter","Seismic Toss","Rage","Earthquake","Fissure","Dig",
         "Mimic","Double Team","Reflect","Bide","Skull Bash","Rest","Substitute"),
        ("Surf","Strength"),
        frontImg=PkMnFrontFrames(16,0),
        backImg=PkMnBackFrames(8, 11)
    ),
}