import cv2
import time
import math
import random
import traceback
from hand_tracker import HandTracker
from piano import Piano
from sound_engine import SoundEngine
from assistant import Assistant
from utils import *

def main():
    # Initialize Modules
    tracker = HandTracker(detection_con=0.7, max_hands=1)
    piano = Piano()
    sound = SoundEngine()
    assistant = Assistant()

    # Camera Setup
    cap = cv2.VideoCapture(0)
    # macOS issue fix for some webcams
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    last_notes = set()
    assistant_info = {
        "Next": "",
        "Chord": "None",
        "Tip": "Start playing!"
    }

    # Velocity Tracking
    prev_finger_positions = [] # List of dicts, similar to current
    
    print("Virtual Piano Assistant Started. Press 'q' to quit.")

    while True:
        success, img = cap.read()
        if not success:
            break

        # Flip for mirror view
        img = cv2.flip(img, 1)
        # Resize to standard if needed
        img = cv2.resize(img, (WIDTH, HEIGHT))

        # 1. Track Hands
        tracker.find_hands(img)
        finger_positions = tracker.get_positions(img)
        
        # Calculate Velocities
        velocities = []
        for i, hand in enumerate(finger_positions):
            hand_vel = {}
            if i < len(prev_finger_positions):
                prev_hand = prev_finger_positions[i]
                for id, pos in hand.items():
                    if id in prev_hand:
                        # dy = current_y - prev_y
                        # Positive = Downward
                        hand_vel[id] = pos[1] - prev_hand[id][1]
            velocities.append(hand_vel)
        
        prev_finger_positions = finger_positions

        # 2. Check Piano Interaction
        # Check interaction using velocity (TAP DETECTION)
        current_notes_list = piano.check_interaction(finger_positions, velocities)
        current_notes = set(current_notes_list)

        # 3. Detect New Key Presses (Note On)
        new_notes = current_notes - last_notes
        
        # 4. Process Logic for New Notes
        for note in new_notes:
            sound.play(note)
            assistant.analyze(note) # Standard analysis
            assistant.check_hit(note) # Game mode hit check
            
        last_notes = current_notes

        # 5. Draw Piano
        piano.draw(img)
        
        # 5.5 Draw Game Elements (Falling Notes)
        if assistant.mode == "SONG":
            # Optimization: Only draw heavy overlay if not game over
            if not assistant.game_over:
                # Overlay "Highway" - Optimized: Draw directly on image instead of full copy+addWeighted every frame if possible
                # But for transparency we need weighted. Let's stick to it but maybe reduce resolution or frequency?
                # Actually, drawing a single semi-transparent rect is fine.
                
                # Create a reusable overlay for the top track
                overlay = img.copy()
                cv2.rectangle(overlay, (0, 0), (WIDTH, 720-300), (20, 10, 30), cv2.FILLED)
                cv2.addWeighted(overlay, 0.6, img, 0.4, 0, img)
                
                # Update and Draw Falling Notes
                key_centers = piano.get_key_centers()
                falling_notes = assistant.update_game(key_centers)
                
                # Hit Line (Glowing)
                target_y_end = 720 - 250
                cv2.line(img, (0, target_y_end), (WIDTH, target_y_end), (255, 255, 0), 3) 
                cv2.putText(img, "HIT LINE", (10, target_y_end - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

                for obj in falling_notes:
                    x, y = obj['x'], int(obj['y'])
                    # Draw Note Bar with 3D look
                    color = (255, 255, 0) # Cyan
                    if obj['hit']: color = (50, 255, 50) # Green
                    
                    cv2.rectangle(img, (x - 20, y - 40), (x + 20, y), color, cv2.FILLED)
                    cv2.rectangle(img, (x - 20, y - 40), (x + 20, y), (255, 255, 255), 2)
                    draw_text(img, obj['note'], (x - 10, y - 10), (0, 0, 0), 0.6)

                # Draw Particles
                for p in assistant.particles:
                    cv2.circle(img, (int(p['x']), int(p['y'])), random.randint(2, 5), p['color'], cv2.FILLED)

            else:
                # GAME OVER SCREEN - Premium Polish
                # Darken everything deeply
                overlay = img.copy()
                cv2.rectangle(overlay, (0, 0), (WIDTH, HEIGHT), (10, 5, 5), cv2.FILLED)
                cv2.addWeighted(overlay, 0.85, img, 0.15, 0, img)
                
                # 1. "GAME OVER" with Drop Shadow
                # Shadow
                cv2.putText(img, "GAME OVER", (WIDTH//2 - 250 + 5, HEIGHT//2 - 50 + 5), 
                            cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 50), 5, cv2.LINE_AA)
                # Main Text
                cv2.putText(img, "GAME OVER", (WIDTH//2 - 250, HEIGHT//2 - 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 3, (50, 50, 255), 5, cv2.LINE_AA)
                
                # 2. Score Box
                score_text = f"Final Score: {assistant.score}"
                (w_text, h_text), _ = cv2.getTextSize(score_text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 2)
                
                # Draw Box background
                box_x1 = WIDTH//2 - w_text//2 - 20
                box_y1 = HEIGHT//2 + 50 - h_text - 10
                box_x2 = WIDTH//2 + w_text//2 + 20
                box_y2 = HEIGHT//2 + 50 + 10
                
                cv2.rectangle(img, (box_x1, box_y1), (box_x2, box_y2), (50, 50, 50), cv2.FILLED)
                cv2.rectangle(img, (box_x1, box_y1), (box_x2, box_y2), (255, 255, 255), 2)
                
                cv2.putText(img, score_text, (WIDTH//2 - w_text//2, HEIGHT//2 + 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2, cv2.LINE_AA)
                
                # 3. Pulsing "Restart" Text
                # Simple pulse using time
                pulse = (math.sin(time.time() * 5) + 1) / 2 # 0 to 1
                gray_val = int(100 + 155 * pulse) # 100 to 255
                pulse_color = (gray_val, gray_val, gray_val)
                
                restart_text = "Press 'r' to Restart"
                (w_r, h_r), _ = cv2.getTextSize(restart_text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
                cv2.putText(img, restart_text, (WIDTH//2 - w_r//2, HEIGHT//2 + 130), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, pulse_color, 2, cv2.LINE_AA)

        # 5.6 Draw Finger Pointer (Visual Feedback)
        for hand in finger_positions:
            if 8 in hand:
                cx, cy = hand[8]
                # High-tech Glow effect
                # Outer ring
                cv2.circle(img, (cx, cy), 20, (255, 255, 0), 2)
                # Inner dot
                cv2.circle(img, (cx, cy), 8, (255, 200, 0), cv2.FILLED)
                # Connecting lines to nearby keys? No, too cluttered.

        # 6. Draw Assistant Info
        # Info Panel - Glassy Look
        # Draw dark rect
        header_height = 80
        overlay_header = img.copy()
        cv2.rectangle(overlay_header, (0, 0), (WIDTH, header_height), (30, 30, 30), cv2.FILLED)
        cv2.addWeighted(overlay_header, 0.8, img, 0.2, 0, img)
        
        # Bottom decorative line
        cv2.line(img, (0, header_height), (WIDTH, header_height), (255, 100, 0), 2)

        
        mode_str = "SONG MODE" if assistant.mode == "SONG" else "FREE PLAY"
        
        # Dynamic Scoreboard for Song Mode
        if assistant.mode == "SONG":
            # Show "Missed: X / Total: Y"
            score_str = f"Score: {assistant.score} | Missed: {assistant.misses} / {assistant.total_spawned}"
            draw_text(img, score_str, (WIDTH - 400, 50), YELLOW, 0.8, 2)
            
            # POPUP ALERT Logic
            if "Miss!" in assistant.last_suggestion.get("Tip", ""):
                 # Draw Big Red Text Center Screen
                 cv2.putText(img, "MISSED!", (WIDTH//2 - 150, HEIGHT//2), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 255), 5)
            elif "Perfect!" in assistant.last_suggestion.get("Tip", ""):
                 cv2.putText(img, "PERFECT!", (WIDTH//2 - 200, HEIGHT//2), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 255, 0), 5)

        info_str = f"[{mode_str}] {assistant_info.get('Tip', '')}"
        if assistant.mode != "SONG":
             info_str += f" | Next: {assistant_info.get('Next', '')} | Chord: {assistant_info.get('Chord', 'None')}"

        draw_text(img, info_str, (20, 50), color=WHITE, scale=0.7, thickness=2)
        
        # Instructions
        draw_text(img, "Press 's' for Song Mode, 'f' for Free Play, 'q' to Quit", (20, 75), color=GRAY, scale=0.5)

        # 7. Display
        cv2.imshow("Virtual Piano Assistant", img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            assistant.set_mode("SONG", "Twinkle")
        elif key == ord('f'):
            assistant.set_mode("FREE")
        elif key == ord('r') and assistant.mode == "SONG":
             assistant.set_mode("SONG", "Twinkle")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Application crashed with error: {e}")
        traceback.print_exc()
        # Optionally restart main() here if desired, but user might want to see error
        # print("Restarting...")
        # main()
