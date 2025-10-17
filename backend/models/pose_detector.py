"""
Pose Detection Module using MediaPipe
Optimized for mobile devices with injury prevention focus
"""

import mediapipe as mp
import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import json

class PoseDetector:
    def __init__(self):
        """Initialize MediaPipe pose detection"""
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,  # Balanced accuracy/speed
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # MediaPipe keypoint mapping (33 keypoints)
        self.keypoint_names = [
            'nose', 'left_eye_inner', 'left_eye', 'left_eye_outer',
            'right_eye_inner', 'right_eye', 'right_eye_outer',
            'left_ear', 'right_ear', 'mouth_left', 'mouth_right',
            'left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
            'left_wrist', 'right_wrist', 'left_pinky', 'right_pinky',
            'left_index', 'right_index', 'left_thumb', 'right_thumb',
            'left_hip', 'right_hip', 'left_knee', 'right_knee',
            'left_ankle', 'right_ankle', 'left_heel', 'right_heel',
            'left_foot_index', 'right_foot_index'
        ]
    
    def detect_pose(self, frame: np.ndarray) -> Optional[Dict]:
        """
        Extract pose keypoints from frame
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Dictionary with keypoints, confidence, and metadata
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if results.pose_landmarks:
            keypoints = self._extract_keypoints(results.pose_landmarks)
            confidence = self._calculate_confidence(results.pose_landmarks)
            
            return {
                'keypoints': keypoints,
                'confidence': confidence,
                'landmarks': results.pose_landmarks,
                'timestamp': cv2.getTickCount() / cv2.getTickFrequency()
            }
        return None
    
    def _extract_keypoints(self, landmarks) -> np.ndarray:
        """Convert MediaPipe landmarks to keypoint array"""
        keypoints = []
        for landmark in landmarks.landmark:
            keypoints.extend([landmark.x, landmark.y, landmark.z])
        return np.array(keypoints)
    
    def _calculate_confidence(self, landmarks) -> float:
        """Calculate overall pose confidence"""
        confidences = [landmark.visibility for landmark in landmarks.landmark]
        return np.mean(confidences)
    
    def get_keypoint_by_name(self, keypoints: np.ndarray, name: str) -> np.ndarray:
        """Get specific keypoint by name"""
        if name in self.keypoint_names:
            idx = self.keypoint_names.index(name)
            return keypoints[idx*3:(idx+1)*3]
        return None
    
    def visualize_pose(self, frame: np.ndarray, landmarks) -> np.ndarray:
        """Draw pose landmarks on frame"""
        annotated_frame = frame.copy()
        self.mp_drawing.draw_landmarks(
            annotated_frame, landmarks, self.mp_pose.POSE_CONNECTIONS)
        return annotated_frame
