import React from 'react';

const GameOverlay = ({ mode, score, misses, gameOver, onRestart, onModeChange }) => {
    return (
        <div className="absolute top-0 left-0 w-full h-full pointer-events-none z-30 flex flex-col justify-between p-4">
            {/* HUD Top Bar */}
            <div className="flex justify-between items-start">
                <div className="bg-black/50 backdrop-blur-md p-4 rounded-xl border border-white/10 text-white pointer-events-auto">
                    <h1 className="text-2xl font-bold bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent">
                        Virtual Piano
                    </h1>
                    <div className="mt-2 text-sm text-gray-300">
                        Mode: <span className="font-bold text-white">{mode}</span>
                    </div>
                    <div className="mt-4 flex gap-2">
                        <button
                            onClick={() => onModeChange('FREE')}
                            className={`px-3 py-1 rounded text-sm transition-colors ${mode === 'FREE' ? 'bg-cyan-600 text-white' : 'bg-gray-700 hover:bg-gray-600'}`}
                        >
                            Free Play
                        </button>
                        <button
                            onClick={() => onModeChange('SONG')}
                            className={`px-3 py-1 rounded text-sm transition-colors ${mode === 'SONG' ? 'bg-purple-600 text-white' : 'bg-gray-700 hover:bg-gray-600'}`}
                        >
                            Song Mode
                        </button>
                    </div>
                </div>

                {mode === 'SONG' && (
                    <div className="bg-black/50 backdrop-blur-md p-4 rounded-xl border border-white/10 text-white text-right">
                        <div className="text-3xl font-bold text-cyan-400">{score}</div>
                        <div className="text-sm text-gray-400">SCORE</div>
                        <div className="mt-2 text-red-400 font-bold">Misses: {misses} / 3</div>
                    </div>
                )}
            </div>

            {/* Game Over Screen */}
            {gameOver && (
                <div className="absolute inset-0 bg-black/80 flex flex-col items-center justify-center pointer-events-auto z-50">
                    <h1 className="text-6xl font-black text-red-500 drop-shadow-[0_0_15px_rgba(255,0,0,0.5)] animate-bounce">
                        GAME OVER
                    </h1>
                    <div className="mt-8 bg-gray-900 border-2 border-white/20 p-8 rounded-2xl text-center">
                        <div className="text-gray-400 uppercase tracking-widest text-sm mb-2">Final Score</div>
                        <div className="text-5xl font-bold text-white mb-6">{score}</div>
                        <button
                            onClick={onRestart}
                            className="px-8 py-3 bg-white text-black font-bold rounded-full hover:bg-cyan-400 hover:scale-105 transition-all"
                        >
                            Try Again
                        </button>
                    </div>
                </div>
            )}

            {/* Controls Hint */}
            {!gameOver && (
                <div className="text-center text-white/50 text-sm mb-20 pointer-events-none">
                    Use your index finger to play. Tap keys strictly downwards.
                </div>
            )}
        </div>
    );
};

export default GameOverlay;
