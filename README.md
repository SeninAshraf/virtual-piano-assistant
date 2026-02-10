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

## 🚀 Installation & Setup

### Prerequisites
*   Python 3.8 or higher installed on your system.
*   A webcam.

### Step-by-Step Guide

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/SeninAshraf/virtual-piano-assistant.git
    cd virtual-piano-assistant
    ```

2.  **Create a Virtual Environment (Recommended)**
    *   **Mac/Linux**:
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```
    *   **Windows**:
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## 🎮 How to Play

1.  **Run the Application**
    ```bash
    python main.py
    ```
    *(Use `python3 main.py` if on Mac/Linux)*

2.  **Controls**:
    *   **Play**: Strike down firmly with your **Index Finger** to play a key.
    *   **'s'**: Start **Song Mode** (Rhythm Game).
    *   **'f'**: Return to **Free Play**.
    *   **'r'**: **Restart** (during Game Over).
    *   **'q'**: **Quit** the app.

## 🛠️ Technology Stack
*   **Python 3**: Core logic.
*   **OpenCV (`cv2`)**: Image processing and drawing.
*   **MediaPipe**: High-performance hand tracking.
*   **Pygame**: Low-latency sound playback.
*   **NumPy**: Math and sound wave generation.

## ❓ Troubleshooting
*   **App crashes immediately?** Ensure your webcam is connected and allowed.
*   **"Module not found"?** Make sure you activated your virtual environment and ran `pip install -r requirements.txt`.
*   **Keys not playing?** Try tapping faster and more vertically, like pressing a real button. The app uses velocity detection to prevent accidental slides.

## 📸 Screenshots
*(Add your screenshots here!)*

---
*Created with ❤️ by Millu & Senin*
