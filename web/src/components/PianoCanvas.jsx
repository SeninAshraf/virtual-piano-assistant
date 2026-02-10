import React, { useRef, useEffect, useState } from 'react';
import { WHITE_KEYS, BLACK_KEYS, BLACK_KEY_POSITIONS, COLORS, SONGS } from '../utils/constants';
import soundEngine from '../audio/SoundEngine';

const PianoCanvas = ({ fingerPosition, mode, songName, onScoreUpdate }) => {
    const canvasRef = useRef(null);
    const [keys, setKeys] = useState([]);

    // Game State Refs
    const gameState = useRef({
        fallingNotes: [],
        particles: [],
        score: 0,
        misses: 0,
        totalSpawned: 0,
        songIdx: 0,
        spawnIdx: 0,
        spawnTimer: 0,
        gameOver: false,
        lastTime: 0
    });

    // Initialize Keys
    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const keyWidth = canvas.width / WHITE_KEYS.length;
        const keyHeight = 300;
        const y = canvas.height - keyHeight;

        const newKeys = [];

        WHITE_KEYS.forEach((note, i) => {
            newKeys.push({
                note, x: i * keyWidth, y: y, w: keyWidth, h: keyHeight,
                color: COLORS.WHITE, type: 'white', pressed: false
            });
        });

        BLACK_KEY_POSITIONS.forEach((posIndex, i) => {
            const whiteKey = newKeys[posIndex];
            const blackKeyWidth = keyWidth * 0.6;
            const blackKeyHeight = keyHeight * 0.6;
            newKeys.push({
                note: BLACK_KEYS[i],
                x: whiteKey.x + whiteKey.w - (blackKeyWidth / 2),
                y: y, w: blackKeyWidth, h: blackKeyHeight,
                color: COLORS.BLACK, type: 'black', pressed: false
            });
        });

        setKeys(newKeys);

        const handleResize = () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        };
        window.addEventListener('resize', handleResize);
        return () => window.removeEventListener('resize', handleResize);
    }, []);

    // --- Logic Helpers ---

    const spawnParticles = (x, y) => {
        for (let i = 0; i < 15; i++) {
            gameState.current.particles.push({
                x, y,
                dx: (Math.random() - 0.5) * 8,
                dy: (Math.random() - 0.5) * 8 - 2,
                life: 40,
                color: `hsl(${Math.random() * 60 + 180}, 100%, 70%)` // Cyan/Blueish
            });
        }
    };

    const checkHit = (playedNote) => {
        if (mode !== 'SONG' || gameState.current.gameOver) return;

        const state = gameState.current;
        const hitZoneY = window.innerHeight - 300;
        const hitZoneH = 150;

        const target = state.fallingNotes.find(n =>
            !n.hit && n.note === playedNote &&
            n.y > hitZoneY - 50 && n.y < hitZoneY + hitZoneH
        );

        if (target) {
            target.hit = true;
            state.score += 10;
            state.fallingNotes = state.fallingNotes.filter(n => n !== target);
            spawnParticles(target.x, target.y);
            onScoreUpdate(state.score, state.misses, false);
        }
    };

    const updateGame = (canvasHeight, keys) => {
        const state = gameState.current;

        // Spawn
        if (state.spawnTimer <= 0) {
            const songNotes = SONGS[songName];
            if (songNotes && state.spawnIdx < songNotes.length) {
                const noteChar = songNotes[state.spawnIdx];
                const key = keys.find(k => k.note === noteChar); // Exact match first

                if (key) {
                    state.fallingNotes.push({
                        note: noteChar,
                        x: key.x + key.w / 2,
                        y: -50,
                        hit: false,
                        color: COLORS.CYAN
                    });
                    state.spawnIdx++;
                    state.totalSpawned++;
                    state.spawnTimer = 50;
                }
            }
        } else {
            state.spawnTimer--;
        }

        // Move
        const speed = 5;
        state.fallingNotes.forEach(n => n.y += speed);

        // Miss
        state.fallingNotes.forEach(n => {
            if (n.y > canvasHeight - 150 && !n.hit) {
                n.hit = true;
                state.misses++;
                if (state.misses >= 3) {
                    state.gameOver = true;
                    onScoreUpdate(state.score, state.misses, true);
                } else {
                    onScoreUpdate(state.score, state.misses, false);
                }
            }
        });
        state.fallingNotes = state.fallingNotes.filter(n => n.y < canvasHeight + 100);

        // Particles
        state.particles.forEach(p => {
            p.x += p.dx; p.y += p.dy; p.life--; p.dy += 0.3;
        });
        state.particles = state.particles.filter(p => p.life > 0);
    };

    // --- Drawing Helpers ---

    const drawKey = (ctx, key) => {
        const isWhite = key.type === 'white';
        let color = key.color;
        if (key.pressed) color = isWhite ? COLORS.PRESSED_WHITE : COLORS.PRESSED_BLACK;

        const grad = ctx.createLinearGradient(key.x, key.y, key.x, key.y + key.h);
        if (isWhite) { grad.addColorStop(0, "#FFF"); grad.addColorStop(1, "#DDD"); }
        else { grad.addColorStop(0, "#444"); grad.addColorStop(1, "#000"); }

        ctx.fillStyle = key.pressed ? color : grad;
        const yOffset = key.pressed ? 5 : 0;

        ctx.beginPath();
        // Round rect polyfill if needed, mostly supported
        if (ctx.roundRect) ctx.roundRect(key.x, key.y + yOffset, key.w, key.h, [0, 0, 8, 8]);
        else ctx.rect(key.x, key.y + yOffset, key.w, key.h);
        ctx.fill();

        ctx.strokeStyle = "#888";
        ctx.lineWidth = 1;
        ctx.stroke();

        ctx.fillStyle = isWhite ? '#333' : '#eee';
        ctx.font = "bold 16px sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(key.note, key.x + key.w / 2, key.y + key.h - 20 + yOffset);
    };

    const drawNote = (ctx, note) => {
        ctx.fillStyle = note.hit ? COLORS.GREEN : note.color;
        ctx.shadowBlur = 15;
        ctx.shadowColor = note.color;
        ctx.beginPath();
        if (ctx.roundRect) ctx.roundRect(note.x - 20, note.y - 40, 40, 40, 8);
        else ctx.rect(note.x - 20, note.y - 40, 40, 40);
        ctx.fill();
        ctx.shadowBlur = 0;

        ctx.fillStyle = "black";
        ctx.font = "bold 14px sans-serif";
        ctx.fillText(note.note, note.x, note.y - 15);
    };

    const drawParticles = (ctx) => {
        gameState.current.particles.forEach(p => {
            ctx.globalAlpha = p.life / 40;
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
            ctx.fill();
            ctx.globalAlpha = 1.0;
        });
    };

    // --- Main Loop ---
    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        let animationId;

        const loop = (time) => {
            const state = gameState.current;

            ctx.clearRect(0, 0, canvas.width, canvas.height); // Clear

            // 1. Interaction
            let fingerDown = false;
            let fingerX = 0, fingerY = 0;

            if (fingerPosition) {
                fingerX = fingerPosition.x * canvas.width;
                fingerY = fingerPosition.y * canvas.height;
                // Strike threshold: Below top of keys
                if (fingerY > canvas.height - 300 + 50) fingerDown = true;
            }

            keys.forEach(key => {
                if (fingerDown &&
                    fingerX > key.x && fingerX < key.x + key.w &&
                    fingerY > key.y && fingerY < key.y + key.h) {

                    if (!key.pressed) {
                        key.pressed = true;
                        soundEngine.play_note(key.note);
                        spawnParticles(key.x + key.w / 2, key.y + key.h / 2);
                        checkHit(key.note);
                    }
                } else {
                    key.pressed = false;
                }
            });

            // 2. Game Logic
            if (mode === 'SONG' && !state.gameOver) {
                updateGame(canvas.height, keys);
            }

            // 3. Drawing

            // Draw Keys
            keys.forEach(k => drawKey(ctx, k));

            // Draw Notes
            if (mode === 'SONG') {
                // Hit Line
                const hitY = canvas.height - 300;
                ctx.strokeStyle = COLORS.HIT_LINE;
                ctx.lineWidth = 3;
                ctx.beginPath();
                ctx.moveTo(0, hitY); ctx.lineTo(canvas.width, hitY);
                ctx.stroke();

                state.fallingNotes.forEach(n => drawNote(ctx, n));
            }

            drawParticles(ctx);

            // Draw Finger
            if (fingerPosition) {
                ctx.beginPath();
                ctx.arc(fingerX, fingerY, 15, 0, Math.PI * 2);
                ctx.fillStyle = "rgba(0, 255, 255, 0.8)";
                ctx.fill();
                ctx.strokeStyle = "white";
                ctx.lineWidth = 3;
                ctx.stroke();
            }

            animationId = requestAnimationFrame(loop);
        };

        animationId = requestAnimationFrame(loop);
        return () => cancelAnimationFrame(animationId);
    }, [fingerPosition, keys, mode]);

    return <canvas ref={canvasRef} className="absolute top-0 left-0 w-full h-full z-20" />;
};

export default PianoCanvas;
