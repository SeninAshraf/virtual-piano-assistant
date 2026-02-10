# 🎹 Virtual Piano Assistant (AI & CV)

**Turn your webcam into a Virtual Piano!**

This project uses **OpenCV** and **MediaPipe** to track your fingers in real-time, allowing you to play a virtual piano projected on your screen. It features a realistic 3D interface, intelligent tap detection, and a full-fledged **Rhythm Game Mode**.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Hand%20Tracking-orange)

## ✨ Key Features

*   **🎹 Realistic 3D Piano**: Full chromatic scale (C4-C5) with 3D keys that visually press down.
*   **👆 Smart Interaction**: Velocity-based tap detection prevents accidental "sliding" key presses. You must physically *strike* the key.
*   **🎮 Rhythm Game Mode**:
    *   **Falling Notes**: Play along with songs like "Twinkle Twinkle Little Star".
    *   **Scoring System**: Earn points for perfect timing.
    *   **Visual Effects**: Particle explosions and neon glow effects.
    *   **Game Over**: 3-strike survival system.
*   **🤖 AI Assistant**:
    *   **Chord Detection**: Identifies chords as you play (C Major, F Major, etc.).
    *   **Next Note Prediction**: Suggests the next note in the scale.
    *   **Tips**: Provides real-time advice on your playing.

## 🚀 Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/your-username/virtual-piano-assistant.git
    cd virtual-piano-assistant
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## 🎮 How to Play

1.  **Run the App**:
    ```bash
    python main.py
    ```

2.  **Controls**:
    *   **Play**: Use your **Index Finger** to tap keys on the screen.
    *   **'s'**: Switch to **Song Mode** (Rhythm Game).
    *   **'f'**: Switch to **Free Play**.
    *   **'r'**: Restart (when in Game Over).
    *   **'q'**: Quit.

## 🛠️ Technology Stack
*   **Python 3**: Core logic.
*   **OpenCV (`cv2`)**: Image processing and drawing.
*   **MediaPipe**: High-performance hand tracking.
*   **Pygame**: Low-latency sound playback.
*   **NumPy**: Math and sound wave generation.

## 📸 Screenshots
*(Add your screenshots here!)*

---
*Created with ❤️ by [Millu]*
