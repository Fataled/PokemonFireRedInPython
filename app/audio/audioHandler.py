from pathlib import Path

import pygame

pygame.mixer.init()

class AudioHandler:
    def __init__(self):
        self.activeMusic = None

    def playBGMusic(self, track: str, loop: int = 0):
        """
        Handles the playback of music for certain zones
        :param track: The track to play
        :param loop: How many times to loop the playback defaults to 0. -1 to loop indefinitely
        """
        if self.activeMusic == track and pygame.mixer.music.get_busy():
            return
        SoundTracks = {
            "PalletTown": Path("musicFiles/Overworld/1-06. Pallet Town.mp3"),
            "OakLab": Path("musicFiles/Overworld/1-08. Professor Oak's Laboratory.mp3"),
            "Battle": Path("musicFiles/Battle/Battle(trainer).mp3"),
            "Victory": Path("musicFiles/Battle/Victory(trainer).mp3"),
            "Route01": Path("musicFiles/Overworld/Routes.mp3"),
            "ViridianCity": Path("musicFiles/Overworld/ViridianCity.mp3"),
            "PokeCentre": Path("musicFiles/Overworld/PokeCentre.mp3"),
            "Route02": Path("musicFiles/Overworld/ViridianForest.mp3"),
            "Route02Gate": Path("musicFiles/Overworld/ViridianForest.mp3"),
            "ViridianForest": Path("musicFiles/Overworld/ViridianForest.mp3"),
            "PewterCity": Path("musicFiles/Overworld/PokeCentre.mp3"),
            "PewterCityGym": Path("musicFiles/Overworld/PokeGym.mp3"),
        }
        pygame.mixer.music.load(SoundTracks[track])
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(loops=loop)
        self.activeMusic = track

class SXF:
    def __init__(self):
       self.currentSFX = None

    def playSFX(self, sfx: str):
        """
        currently unused but designed to make the game more polished via the use of SFX
        :param sfx: name of the SFX you want to play
        """
        #TODO Go through the audio sfx and get the files needed
        regSFXChannel = pygame.mixer.Channel(0)
        SFX = {
            "walking": 0,
            "hit": 1,
            "crit": pygame.mixer.Sound("SFX/Battle/crit.wav"),
            "miss": 2,
            "bagOpen": 3,
            "switch": 4,
            "heal": pygame.mixer.Sound("SFX/Battle/Heal.wav"),
            "run": 6,
            "win": 7,
            "lose": 8,
            "statDrop": pygame.mixer.Sound("SFX/Battle/statDrop.wav"),
            "statRaise": pygame.mixer.Sound("SFX/Battle/statRaise.wav"),
            "obtainedPkMn": pygame.mixer.Sound("SFX/Battle/obtainedPkMn.mp3"),
            "sendOut": pygame.mixer.Sound("SFX/Battle/sendOut.wav"),
            "lowHP": pygame.mixer.Sound("SFX/Battle/lowHP.wav"),
        }
        if regSFXChannel.get_busy():
            regSFXChannel.stop()

        regSFXChannel.play(SFX[sfx], loops=0)



