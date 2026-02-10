import { useRef, useEffect, useState } from 'react';
import * as handPoseDetection from '@tensorflow-models/hand-pose-detection';
import '@tensorflow/tfjs-backend-webgl';

export const useHandTracking = (videoRef) => {
    const [detector, setDetector] = useState(null);
    const [fingerPosition, setFingerPosition] = useState(null); // { x, y } normalized 0-1
    const [isReady, setIsReady] = useState(false);

    useEffect(() => {
        const loadModel = async () => {
            const model = handPoseDetection.SupportedModels.MediaPipeHands;
            const detectorConfig = {
                runtime: 'tfjs', // Switched to tfjs for better stability
                modelType: 'full',
                maxHands: 1
            };

            try {
                const newDetector = await handPoseDetection.createDetector(model, detectorConfig);
                setDetector(newDetector);
                setIsReady(true);
                console.log("Hand Detector Loaded");
            } catch (err) {
                console.error("Failed to load hand detector", err);
            }
        };

        loadModel();
    }, []);

    useEffect(() => {
        let animationFrameId;

        const detect = async () => {
            if (detector && videoRef.current && videoRef.current.video.readyState === 4) {
                const video = videoRef.current.video;
                const hands = await detector.estimateHands(video);

                if (hands.length > 0) {
                    // Get Index Finger Tip (Index 8)
                    const keypoint = hands[0].keypoints.find(kp => kp.name === 'index_finger_tip');
                    if (keypoint) {
                        // Normalize coordinates (0-1) based on video size
                        // Note: MediaPipe returns absolute pixel coordinates relative to video size
                        setFingerPosition({
                            x: keypoint.x / video.videoWidth,
                            y: keypoint.y / video.videoHeight,
                            z: keypoint.z // depth if needed
                        });
                    }
                } else {
                    setFingerPosition(null);
                }
            }
            animationFrameId = requestAnimationFrame(detect);
        };

        if (isReady) {
            detect();
        }

        return () => cancelAnimationFrame(animationFrameId);
    }, [detector, isReady, videoRef]);

    return { fingerPosition, isReady };
};
