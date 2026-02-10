import cv2

# Colors (B, G, R)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (0, 0, 255)
GREEN = (0, 255, 0)
BLUE = (255, 0, 0)
YELLOW = (0, 255, 255)
PURPLE = (255, 0, 255)
CYAN = (255, 255, 0)

# Screen Dimensions
WIDTH = 1280
HEIGHT = 720

# Piano Configuration
# C4 to C5 (Chromatic)
# Octave: C, C#, D, D#, E, F, F#, G, G#, A, A#, B, C5
NOTE_NAMES_FULL = [
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "C5"
]

BLACK_KEY = (30, 30, 30)


def draw_text(img, text, pos, color=BLACK, scale=1, thickness=1):
    cv2.putText(img, text, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)

def draw_3d_rect(img, x, y, w, h, color, pressed=False, is_black=False):
    """Draws a rectangle involved with 3D button styling."""
    
    # Shadow offset
    shadow_h = 0 if pressed else 8
    if is_black and not pressed: shadow_h = 5
    
    # Draw Shadow (Base)
    if shadow_h > 0:
        shadow_col = (10, 10, 10) if is_black else (150, 150, 150)
        cv2.rectangle(img, (x, y + h - shadow_h), (x + w, y + h), shadow_col, cv2.FILLED)
    
    # Draw Main Face
    offset = 6 if pressed else 0
    body_h = h - 10 # Reserve space for max shadow
    
    # Actual coordinates
    bx, by = x, y + offset
    
    # Main Body
    cv2.rectangle(img, (bx, by), (bx + w, by + body_h), color, cv2.FILLED)
    
    # Highlight (Top Bevel) - lighter
    if not is_black:
        cv2.rectangle(img, (bx, by), (bx + w, by + 5), (255, 255, 255), cv2.FILLED)
    else:
        cv2.rectangle(img, (bx, by), (bx + w, by + 5), (60, 60, 60), cv2.FILLED)
        
    # Border
    border_col = (0, 0, 0) if not is_black else (50, 50, 50)
    cv2.rectangle(img, (bx, by), (bx + w, by + body_h), border_col, 2)
    
    return bx, by, body_h # Return useful info for text placement
