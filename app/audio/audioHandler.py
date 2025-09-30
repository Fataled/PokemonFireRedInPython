from pathlib import Path

import pygame

pygame.mixer.init()

backgroundMusicFiles = [Path("musicFiles/Overworld/1-06. Pallet Town.mp3"), Path("musicFiles/Overworld/1-08. Professor Oak's Laboratory.mp3")]
class AudioHandler:
    def __init__(self):
        self.backgroundMusicFiles = backgroundMusicFiles
        self.activeMusic = None

    def playBGMusic(self, track: int):
        if self.activeMusic == track and pygame.mixer.music.get_busy():
            return
        pygame.mixer.music.load(backgroundMusicFiles[track])
        pygame.mixer.music.play(loops=-1)
        self.activeMusic = track

def playSFX(self, sfx: str):
    #TODO Go through the audio sfx and get the files needed
    regSFXChannel = pygame.mixer.Channel(0)
    SFX = {
        "walking": 0,
        "hit": 1,
        "miss": 2,
        "bagOpen": 3,
        "switch": 4,
        "heal": 5,
        "run": 6,
        "win": 7,
        "lose": 8
    }
    if regSFXChannel.get_busy():
        regSFXChannel.stop()

    regSFXChannel.play(SFX[sfx], loops=0)



