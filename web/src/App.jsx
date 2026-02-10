import React, { useState, useRef, useEffect } from 'react';
import Webcam from 'react-webcam';
import { useHandTracking } from './hooks/useHandTracking';
import PianoCanvas from './components/PianoCanvas';
import GameOverlay from './components/GameOverlay';
import soundEngine from './audio/SoundEngine';

function App() {
  const webcamRef = useRef(null);
  const [started, setStarted] = useState(false);

  // Game State
  const [mode, setMode] = useState('FREE'); // 'FREE' | 'SONG'
  const [score, setScore] = useState(0);
  const [misses, setMisses] = useState(0);
  const [gameOver, setGameOver] = useState(false);

  // Hand Tracking Hook
  const { fingerPosition, isReady } = useHandTracking(webcamRef);

  const handleStart = async () => {
    await soundEngine.start();
    setStarted(true);
  };

  const handleScoreUpdate = (newScore, newMisses, isGameOver) => {
    setScore(newScore);
    setMisses(newMisses);
    if (isGameOver) setGameOver(true);
  };

  const handleRestart = () => {
    setScore(0);
    setMisses(0);
    setGameOver(false);
    // Reset logic is handled inside PianoCanvas effect dependency on gameOver state or mode re-set
    // We might need to force a reset by toggling mode or using a key
    setMode('FREE');
    setTimeout(() => setMode('SONG'), 50);
  };

  return (
    <div className="relative w-screen h-screen bg-black overflow-hidden">
      {/* Background Cam */}
      <Webcam
        ref={webcamRef}
        className="absolute top-0 left-0 w-full h-full object-cover opacity-50"
        mirrored={true}
      />

      {!started ? (
        // Start Screen
        <div className="absolute inset-0 flex flex-col items-center justify-center z-50 bg-black/90">
          <h1 className="text-5xl font-bold bg-gradient-to-r from-cyan-400 to-purple-600 bg-clip-text text-transparent mb-8">
            Virtual Piano AI
          </h1>
          <button
            onClick={handleStart}
            className="px-8 py-4 bg-white text-black font-bold rounded-full hover:bg-cyan-400 transition-all transform hover:scale-105"
          >
            Start Experience
          </button>
          <p className="mt-4 text-gray-500">Allow camera access to play</p>
        </div>
      ) : (
        <>
          {/* Game Layer */}
          <PianoCanvas
            fingerPosition={fingerPosition}
            mode={mode}
            songName="Twinkle"
            onScoreUpdate={handleScoreUpdate}
          // Passing key to force re-mount on restart if needed, 
          // but handling state inside is better. 
          // We pass gameOver status to let canvas know to stop using effect.
          />

          {/* UI Layer */}
          <GameOverlay
            mode={mode}
            score={score}
            misses={misses}
            gameOver={gameOver}
            onRestart={handleRestart}
            onModeChange={(m) => {
              setMode(m);
              setScore(0);
              setMisses(0);
              setGameOver(false);
            }}
          />
        </>
      )}

      {/* Loading Indicator */}
      {!isReady && started && (
        <div className="absolute top-4 right-4 text-cyan-400 font-mono text-xs animate-pulse">
          AI Model Loading...
        </div>
      )}
    </div>
  );
}

export default App;
