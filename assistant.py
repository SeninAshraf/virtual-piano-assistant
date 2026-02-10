import random
from collections import deque

class Assistant:
    def __init__(self):
        self.note_history = deque(maxlen=10)
        self.mode = "FREE" # FREE or SONG
        self.song_name = ""
        self.song_notes = []
        self.song_idx = 0
        
        self.last_suggestion = {
            "Next": "",
            "Chord": "None",
            "Tip": "Start playing!"
        }
        
        # Knowledge Base
        self.scale_notes = ["C", "D", "E", "F", "G", "A", "B"] 
        self.chords = {
            "C Major": {"C", "E", "G"},
            "F Major": {"F", "A", "C"},
            "G Major": {"G", "B", "D"},
            "A Minor": {"A", "C", "E"},
            "D Minor": {"D", "F", "A"}
        }
        self.tips = [
            "Keep a steady rhythm.",
            "Relax your wrists.",
            "Curve your fingers slightly.",
            "Try playing a full scale.",
            "Listen to the note duration."
        ]
        
        # Song Data
        self.songs = {
            "Twinkle": ["C", "C", "G", "G", "A", "A", "G", "F", "F", "E", "E", "D", "D", "C"],
            "Jingle": ["E", "E", "E", "E", "E", "E", "E", "G", "C", "D", "E"]
        }

        # Game State
        self.falling_notes = [] # List of dicts: {'note': 'C', 'y': 0, 'x': 0, 'color': (R, G, B)}
        self.particles = [] # List of dicts: {'x', 'y', 'dx', 'dy', 'life', 'color'}
        self.score = 0
        self.misses = 0
        self.total_spawned = 0
        self.game_over = False
        self.game_speed = 5 # Pixels per frame
        self.spawn_timer = 0
        
    def set_mode(self, mode, song_name=""):
        self.mode = mode
        if mode == "SONG" and song_name in self.songs:
            self.song_name = song_name
            self.song_notes = self.songs[song_name]
            self.song_idx = 0
            self.spawn_idx = 0 # SEPARATE index for spawning
            self.score = 0
            self.misses = 0
            self.total_spawned = 0
            self.game_over = False
            self.falling_notes = []
            self.spawn_timer = 0
            self.last_suggestion["Tip"] = f"Get Ready! Playing {song_name}"
            self.last_suggestion["Next"] = ""
        else:
            self.mode = "FREE"
            self.falling_notes = []
            self.last_suggestion["Tip"] = "Free Play Mode"

    def update_game(self, key_centers):
        """
        Updates positions of falling notes. Returns list of notes to draw.
        key_centers: dict { 'NoteName': x_center } to spawn notes at correct X.
        """
        if self.mode != "SONG":
            return []

        # Move Logic
        pixel_speed = self.game_speed
        
        # Spawn Logic
        if self.spawn_timer <= 0:
            if self.spawn_idx < len(self.song_notes):
                note = self.song_notes[self.spawn_idx]
                if note in key_centers:
                    self.falling_notes.append({
                        'note': note,
                        'x': key_centers[note],
                        'y': 0,
                        'hit': False
                    })
                    self.spawn_idx += 1
                    self.total_spawned += 1
                    # Reset timer (space out notes)
                    self.spawn_timer = 40 # Frames between notes
            else:
                # End of song check
                if not self.falling_notes:
                    self.last_suggestion["Tip"] = f"Song Complete! Score: {self.score}"
        else:
            self.spawn_timer -= 1

        # Move Logic
        pixel_speed = self.game_speed
        target_y = 720 - 350 # Approximate hit line (piano top)
        
        for obj in self.falling_notes:
            obj['y'] += pixel_speed
            
            # Miss detection (passed the keys)
            if obj['y'] > 720 and not obj['hit']:
                obj['hit'] = True # Mark as processed
                self.misses += 1
                self.last_suggestion["Tip"] = "Miss!"
                
                # Check Game Over
                if self.misses >= 3:
                    self.game_over = True
                    self.last_suggestion["Tip"] = "GAME OVER"

        # Remove old notes
        self.falling_notes = [n for n in self.falling_notes if n['y'] < 800]
        
        # Update Particles
        self._update_particles()
        
        return self.falling_notes

    def _update_particles(self):
        for p in self.particles:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            p['dy'] += 0.5 # Gravity
        self.particles = [p for p in self.particles if p['life'] > 0]

    def spawn_particles(self, x, y, color=(0, 255, 255)):
        for _ in range(15):
            self.particles.append({
                'x': x,
                'y': y,
                'dx': random.uniform(-5, 5),
                'dy': random.uniform(-8, -2),
                'life': random.randint(10, 25),
                'color': color
            })

    def check_hit(self, played_note):
        """
        Called when user plays a note. Checks if it matches a falling note in the target zone.
        """
        if self.mode != "SONG" or self.game_over:
            return

        target_y_start = 720 - 400
        target_y_end = 720 - 250
        hit = False
        
        for obj in self.falling_notes:
            if not obj['hit'] and obj['note'] == played_note:
                if target_y_start < obj['y'] < target_y_end:
                    obj['hit'] = True # Visual feedback needed?
                    self.score += 10
                    self.last_suggestion["Tip"] = "Perfect!"
                    hit = True
                    self.spawn_particles(obj['x'], obj['y'], color=(50, 255, 50)) # Green burst
                    # Remove immediately or change color? Let's remove for now
                    obj['y'] = 1000 # Move off screen
                    break
        
        if not hit:
            self.score = max(0, self.score - 1)
            self.last_suggestion["Tip"] = "Oops!"

    def _clean_note(self, note):
        # Remove octave number (e.g. "C5" -> "C", "C#4" -> "C#")
        # Just remove digits
        return ''.join([c for c in note if not c.isdigit()])

    def analyze(self, new_note):
        """
        Updates context with new note and returns guidance.
        """
        cleaned = self._clean_note(new_note) if new_note else None
        
        if self.mode == "SONG":
            # In Rhythm Game Mode, 'analyze' is less relevant because 
            # the game flow is driven by falling notes, not user stepping through.
            # We just return the current state to avoid crashing.
            return self.last_suggestion
            
        else: # FREE MODE
            if cleaned:
                self.note_history.append(cleaned)
                
                # Chord
                detected_chord = "None"
                recent_unique = set(self.note_history)
                for chord_name, notes in self.chords.items():
                    if notes.issubset(recent_unique):
                        detected_chord = chord_name
                        break
                
                # Predict Next (Scale loop)
                try:
                    # Naively find in C Major scale for prediction
                    # If not in C Major (like F#), just suggest C
                    if cleaned in self.scale_notes:
                        idx = self.scale_notes.index(cleaned)
                        next_indices = [(idx + 1) % 7, (idx + 2) % 7, (idx + 3) % 7]
                        next_notes = [self.scale_notes[i] for i in next_indices]
                        prediction = " ".join(next_notes)
                    else:
                        prediction = "C D E"
                except:
                    prediction = " "

                # Tip
                tip = random.choice(self.tips)
                
                self.last_suggestion = {
                    "Next": prediction,
                    "Chord": detected_chord,
                    "Tip": tip
                }
        
        return self.last_suggestion
