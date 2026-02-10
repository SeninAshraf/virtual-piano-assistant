export const WHITE_KEYS = ["C", "D", "E", "F", "G", "A", "B", "C5"];
export const BLACK_KEYS = ["C#", "D#", "F#", "G#", "A#"]; // Relative to white key index

// Map black keys to their position relative to white keys (0-based index of white keys)
// C# is after C (0), D# after D (1), etc.
export const BLACK_KEY_POSITIONS = [0, 1, 3, 4, 5];

export const COLORS = {
    WHITE: "#FFFFFF",
    BLACK: "#000000",
    PRESSED_WHITE: "#DDDDDD",
    PRESSED_BLACK: "#333333",
    CYAN: "#00FFFF",
    GREEN: "#00FF00",
    RED: "#FF0000",
    PARTICLE: "#00FFFF",
    HIT_LINE: "#FFFF00",
};

export const SONGS = {
    Twinkle: ["C", "C", "G", "G", "A", "A", "G", "F", "F", "E", "E", "D", "D", "C"],
    Jingle: ["E", "E", "E", "E", "E", "E", "E", "G", "C", "D", "E"],
};
