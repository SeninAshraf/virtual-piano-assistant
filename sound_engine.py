import pygame
import numpy as np

class SoundEngine:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.sample_rate = 44100
        self.sounds = {}
        self._generate_sounds()

    def _generate_wave(self, frequency, duration=1.0):
        """Generates a piano-like sound wave (damped sine wave)."""
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)
        # Fundamental frequency
        wave = 0.6 * np.sin(2 * np.pi * frequency * t)
        # Harmonics for richness
        wave += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)
        wave += 0.1 * np.sin(2 * np.pi * frequency * 3 * t)
        
        # Envelope: Attack (fast) -> Decay (exponential)
        envelope = np.exp(-3 * t) 
        wave *= envelope
        
        # Normalize to 16-bit range
        audio = wave * 32767 / np.max(np.abs(wave))
        return audio.astype(np.int16)

    def _generate_sounds(self):
        # Frequencies for C Major Scale (C4 to C5) + Sharps
        frequencies = {
            "C": 261.63,
            "C#": 277.18,
            "D": 293.66,
            "D#": 311.13,
            "E": 329.63,
            "F": 349.23,
            "F#": 369.99,
            "G": 392.00,
            "G#": 415.30,
            "A": 440.00,
            "A#": 466.16,
            "B": 493.88,
            "C5": 523.25
        }
        
        for note, freq in frequencies.items():
            wave = self._generate_wave(freq)
            # Stereo duplication
            stereo_wave = np.column_stack((wave, wave))
            sound = pygame.sndarray.make_sound(stereo_wave)
            self.sounds[note] = sound

    def play(self, note):
        if note in self.sounds:
            self.sounds[note].play()
