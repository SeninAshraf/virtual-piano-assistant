import * as Tone from 'tone';

class SoundEngine {
    constructor() {
        this.synth = new Tone.PolySynth(Tone.Synth, {
            oscillator: {
                type: "triangle"
            },
            envelope: {
                attack: 0.005,
                decay: 0.1,
                sustain: 0.3,
                release: 1
            }
        }).toDestination();

        // Add some reverb for "Premium" feel
        this.reverb = new Tone.Reverb({
            decay: 2,
            wet: 0.2
        }).toDestination();

        this.synth.connect(this.reverb);
    }

    async start() {
        await Tone.start();
        console.log("Audio Context Started");
    }

    play_note(note) {
        // Convert "C" to "C4" unless it has a number
        // "C5" stays "C5"
        let fullNote = note;
        if (!/\d/.test(note)) {
            fullNote += "4";
        }

        // Tone.js uses # for sharp, which matches our data
        try {
            this.synth.triggerAttackRelease(fullNote, "8n");
        } catch (e) {
            console.error("Error playing note:", note, e);
        }
    }
}

export default new SoundEngine();
