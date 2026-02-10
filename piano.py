import cv2
import numpy as np
from utils import *

class Key:
    def __init__(self, note, x, y, w, h, is_black=False):
        self.note = note
        self.rect = (x, y, w, h)
        self.is_black = is_black
        self.pressed = False
        self.color = BLACK_KEY if is_black else WHITE
        if is_black:
            self.pressed_color = (80, 80, 100) # Lighter black/gray
        else:
            self.pressed_color = (200, 200, 255) # Light Blue

    def is_touched(self, finger_pos):
        x, y, w, h = self.rect
        fx, fy = finger_pos
        return x < fx < x + w and y < fy < y + h

class Piano:
    def __init__(self):
        self.white_keys = []
        self.black_keys = []
        self._create_keys()

    def _create_keys(self):
        # White Keys: C, D, E, F, G, A, B, C5 (8 keys)
        white_notes = ["C", "D", "E", "F", "G", "A", "B", "C5"]
        num_white = len(white_notes)
        
        # Calculate key dimensions
        # Leave some margin on sides
        margin_x = 50
        total_width = WIDTH - (2 * margin_x)
        key_w = int(total_width / num_white)
        key_h = 300
        start_y = HEIGHT - key_h - 20
        start_x = margin_x

        # Create White Keys
        for i, note in enumerate(white_notes):
            # i * key_w is correct for contiguous white keys
            wx = start_x + (i * key_w)
            self.white_keys.append(Key(note, wx, start_y, key_w, key_h, is_black=False))

        # Create Black Keys based on White Key positions
        # Notes: C#, D#, F#, G#, A#
        # They sit between: C-D, D-E, F-G, G-A, A-B
        # Indices of white keys AFTER which a black key exists:
        # 0(C)->1(D), 1(D)->2(E), 3(F)->4(G), 4(G)->5(A), 5(A)->6(B)
        black_indices = {
            0: "C#",
            1: "D#",
            3: "F#",
            4: "G#",
            5: "A#"
        }
        
        black_key_w = int(key_w * 0.6)
        black_key_h = int(key_h * 0.6)

        for i, note_name in black_indices.items():
            ref_key = self.white_keys[i]
            # Center on the boundary between this key and next
            # Boundary X is ref_key.x + ref_key.w
            boundary_x = ref_key.rect[0] + ref_key.rect[2]
            bx = boundary_x - int(black_key_w / 2)
            by = start_y
            self.black_keys.append(Key(note_name, bx, by, black_key_w, black_key_h, is_black=True))

    def draw(self, img):
        # Draw White Keys first
        for key in self.white_keys:
            self._draw_key(img, key)
            
        # Draw Black Keys on top
        for key in self.black_keys:
            self._draw_key(img, key)
        
        return img

    def _draw_key(self, img, key):
        x, y, w, h = key.rect
        
        # Determine color
        if key.pressed:
            color = key.pressed_color
        else:
            color = key.color
            
        # Draw 3D Rect
        bx, by, bh = draw_3d_rect(img, x, y, w, h, color, pressed=key.pressed, is_black=key.is_black)

        # Draw Note Name
        # Only show note names on white keys for clarity, or small on black
        text_col = BLACK
        if key.is_black:
            text_col = WHITE
            
        label = key.note
        # Adjust position based on 3D body
        cx = x + int(w/2)
        cy = by + bh - 15 # Position relative to the movable body
        
        scale = 0.6
        if key.is_black:
            scale = 0.5
            cy = by + bh - 10
            
        draw_text(img, label, (cx - 10, cy), color=text_col, scale=scale)

    def get_key_centers(self):
        """Returns dictionary of center X coordinates for all keys."""
        centers = {}
        for key in self.white_keys + self.black_keys:
            centers[key.note] = key.rect[0] + int(key.rect[2] / 2)
        return centers

    def check_interaction(self, finger_positions, velocities):
        """
        finger_positions: list of dicts {id: (x,y)}
        velocities: list of dicts {id: dy} (change in Y)
        """
        played_notes = []
        
        # Reset all keys
        all_keys = self.white_keys + self.black_keys
        for key in all_keys:
            # Decay pressed state visual? Or just reset.
            if key.pressed:
                pass # Maybe add a timer to unpress? For now reset.
            key.pressed = False
            
        for i, hand in enumerate(finger_positions):
            if 8 in hand: # Index tip
                finger_pos = hand[8]
                fx, fy = finger_pos
                
                # Velocity Check
                # Positive dy means moving DOWN (Y increases downwards)
                dy = 0
                if len(velocities) > i and 8 in velocities[i]:
                    dy = velocities[i][8]

                # Threshold for a "Tap"
                TAP_THRESHOLD = 5 # Pixels per frame moving down needed
                
                if dy < TAP_THRESHOLD:
                    continue # Not a tap, just hovering/sliding
                
                # Check Black keys FIRST
                hit_black = False
                for key in self.black_keys:
                    if key.is_touched(finger_pos):
                        key.pressed = True
                        played_notes.append(key.note)
                        hit_black = True
                        break 
                
                if not hit_black:
                    # Check White keys
                    for key in self.white_keys:
                        if key.is_touched(finger_pos):
                            key.pressed = True
                            played_notes.append(key.note)
                            break
                            
        return played_notes
