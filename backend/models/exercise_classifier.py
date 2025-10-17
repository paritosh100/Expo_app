"""
Lightweight Exercise Classifier
Optimized for mobile deployment with minimal model size
"""

import numpy as np
import json
from typing import Dict, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler
import joblib
import os

class ExerciseClassifier:
    def __init__(self, model_path: str = None):
        """
        Initialize exercise classifier
        
        Args:
            model_path: Path to trained model file
        """
        self.exercise_names = ['pushup', 'squat', 'lunge', 'side_lunge', 'plank', 'chair_dip']
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            # Initialize with simple rule-based classifier
            self._initialize_rule_based_classifier()
    
    def _initialize_rule_based_classifier(self):
        """Initialize with simple rule-based classification"""
        self.model_type = 'rule_based'
        print("Using rule-based exercise classifier")
    
    def extract_features(self, keypoints_sequence: List[np.ndarray]) -> np.ndarray:
        """
        Extract features from sequence of keypoints
        
        Args:
            keypoints_sequence: List of keypoint arrays
            
        Returns:
            Feature vector for classification
        """
        if len(keypoints_sequence) < 3:
            # Pad with zeros if sequence too short
            while len(keypoints_sequence) < 3:
                keypoints_sequence.append(np.zeros(33 * 3))
        
        features = []
        
        # Use last 3 frames for classification
        recent_frames = keypoints_sequence[-3:]
        
        for frame_keypoints in recent_frames:
            # Extract key joint positions
            features.extend(self._extract_joint_positions(frame_keypoints))
            features.extend(self._extract_joint_angles(frame_keypoints))
        
        # Add temporal features
        if len(keypoints_sequence) >= 2:
            features.extend(self._extract_temporal_features(keypoints_sequence[-2:]))
        
        return np.array(features)
    
    def _extract_joint_positions(self, keypoints: np.ndarray) -> List[float]:
        """Extract normalized joint positions"""
        positions = []
        
        # Key joints for exercise classification
        key_joints = ['left_shoulder', 'right_shoulder', 'left_elbow', 'right_elbow',
                     'left_wrist', 'right_wrist', 'left_hip', 'right_hip',
                     'left_knee', 'right_knee', 'left_ankle', 'right_ankle']
        
        joint_indices = {
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_elbow': 13, 'right_elbow': 14,
            'left_wrist': 15, 'right_wrist': 16,
            'left_hip': 23, 'right_hip': 24,
            'left_knee': 25, 'right_knee': 26,
            'left_ankle': 27, 'right_ankle': 28
        }
        
        for joint in key_joints:
            if joint in joint_indices:
                idx = joint_indices[joint]
                x, y, z = keypoints[idx*3:(idx+1)*3]
                positions.extend([x, y])  # Use only x, y for 2D classification
        
        return positions
    
    def _extract_joint_angles(self, keypoints: np.ndarray) -> List[float]:
        """Extract key joint angles"""
        angles = []
        
        # Calculate key angles
        try:
            # Elbow angles
            left_elbow_angle = self._calculate_angle(
                keypoints[11*3:11*3+2], keypoints[13*3:13*3+2], keypoints[15*3:15*3+2]
            )
            right_elbow_angle = self._calculate_angle(
                keypoints[12*3:12*3+2], keypoints[14*3:14*3+2], keypoints[16*3:16*3+2]
            )
            
            # Knee angles
            left_knee_angle = self._calculate_angle(
                keypoints[23*3:23*3+2], keypoints[25*3:25*3+2], keypoints[27*3:27*3+2]
            )
            right_knee_angle = self._calculate_angle(
                keypoints[24*3:24*3+2], keypoints[26*3:26*3+2], keypoints[28*3:28*3+2]
            )
            
            # Hip angles
            left_hip_angle = self._calculate_angle(
                keypoints[11*3:11*3+2], keypoints[23*3:23*3+2], keypoints[25*3:25*3+2]
            )
            right_hip_angle = self._calculate_angle(
                keypoints[12*3:12*3+2], keypoints[24*3:24*3+2], keypoints[26*3:26*3+2]
            )
            
            angles.extend([
                left_elbow_angle, right_elbow_angle,
                left_knee_angle, right_knee_angle,
                left_hip_angle, right_hip_angle
            ])
            
        except Exception as e:
            # Return default angles if calculation fails
            angles.extend([180, 180, 180, 180, 180, 180])
        
        return angles
    
    def _extract_temporal_features(self, keypoints_sequence: List[np.ndarray]) -> List[float]:
        """Extract temporal features from keypoint sequence"""
        temporal_features = []
        
        if len(keypoints_sequence) < 2:
            return [0] * 12  # Default temporal features
        
        # Calculate velocity for key joints
        prev_keypoints = keypoints_sequence[0]
        curr_keypoints = keypoints_sequence[1]
        
        key_joints = ['left_elbow', 'right_elbow', 'left_knee', 'right_knee',
                     'left_hip', 'right_hip']
        
        joint_indices = {
            'left_elbow': 13, 'right_elbow': 14,
            'left_knee': 25, 'right_knee': 26,
            'left_hip': 23, 'right_hip': 24
        }
        
        for joint in key_joints:
            if joint in joint_indices:
                idx = joint_indices[joint]
                
                # Calculate velocity (change in position)
                prev_pos = prev_keypoints[idx*3:idx*3+2]
                curr_pos = curr_keypoints[idx*3:idx*3+2]
                
                velocity = np.linalg.norm(curr_pos - prev_pos)
                temporal_features.append(velocity)
        
        return temporal_features
    
    def _calculate_angle(self, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
        """Calculate angle between three points"""
        try:
            v1 = p1 - p2
            v2 = p3 - p2
            
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
            cos_angle = np.clip(cos_angle, -1.0, 1.0)
            
            angle_rad = np.arccos(cos_angle)
            return np.degrees(angle_rad)
        except:
            return 180.0  # Default angle
    
    def predict_exercise(self, keypoints_sequence: List[np.ndarray]) -> Dict:
        """
        Predict exercise type from keypoint sequence
        
        Args:
            keypoints_sequence: List of keypoint arrays
            
        Returns:
            Dictionary with exercise prediction and confidence
        """
        if self.model_type == 'rule_based':
            return self._rule_based_classification(keypoints_sequence)
        else:
            return self._ml_classification(keypoints_sequence)
    
    def _rule_based_classification(self, keypoints_sequence: List[np.ndarray]) -> Dict:
        """Rule-based exercise classification"""
        if not keypoints_sequence:
            return {'exercise': 'unknown', 'confidence': 0.0}
        
        latest_keypoints = keypoints_sequence[-1]
        
        # Extract key features for rule-based classification
        features = self._extract_classification_features(latest_keypoints)
        
        # Apply classification rules
        exercise_scores = {}
        
        # Pushup detection
        pushup_score = self._score_pushup(features)
        exercise_scores['pushup'] = pushup_score
        
        # Squat detection
        squat_score = self._score_squat(features)
        exercise_scores['squat'] = squat_score
        
        # Lunge detection
        lunge_score = self._score_lunge(features)
        exercise_scores['lunge'] = lunge_score
        
        # Side lunge detection
        side_lunge_score = self._score_side_lunge(features)
        exercise_scores['side_lunge'] = side_lunge_score
        
        # Plank detection
        plank_score = self._score_plank(features)
        exercise_scores['plank'] = plank_score
        
        # Chair dip detection
        chair_dip_score = self._score_chair_dip(features)
        exercise_scores['chair_dip'] = chair_dip_score
        
        # Find best match
        best_exercise = max(exercise_scores, key=exercise_scores.get)
        best_score = exercise_scores[best_exercise]
        
        return {
            'exercise': best_exercise,
            'confidence': best_score,
            'all_scores': exercise_scores
        }
    
    def _extract_classification_features(self, keypoints: np.ndarray) -> Dict:
        """Extract features for rule-based classification"""
        features = {}
        
        # Key joint positions
        features['left_shoulder'] = keypoints[11*3:11*3+2]
        features['right_shoulder'] = keypoints[12*3:12*3+2]
        features['left_elbow'] = keypoints[13*3:13*3+2]
        features['right_elbow'] = keypoints[14*3:14*3+2]
        features['left_wrist'] = keypoints[15*3:15*3+2]
        features['right_wrist'] = keypoints[16*3:16*3+2]
        features['left_hip'] = keypoints[23*3:23*3+2]
        features['right_hip'] = keypoints[24*3:24*3+2]
        features['left_knee'] = keypoints[25*3:25*3+2]
        features['right_knee'] = keypoints[26*3:26*3+2]
        features['left_ankle'] = keypoints[27*3:27*3+2]
        features['right_ankle'] = keypoints[28*3:28*3+2]
        
        # Calculate key angles
        features['left_elbow_angle'] = self._calculate_angle(
            features['left_shoulder'], features['left_elbow'], features['left_wrist']
        )
        features['right_elbow_angle'] = self._calculate_angle(
            features['right_shoulder'], features['right_elbow'], features['right_wrist']
        )
        features['left_knee_angle'] = self._calculate_angle(
            features['left_hip'], features['left_knee'], features['left_ankle']
        )
        features['right_knee_angle'] = self._calculate_angle(
            features['right_hip'], features['right_knee'], features['right_ankle']
        )
        
        return features
    
    def _score_pushup(self, features: Dict) -> float:
        """Score likelihood of pushup"""
        score = 0.0
        
        # Check if person is horizontal (pushup position)
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        ankle_y = (features['left_ankle'][1] + features['right_ankle'][1]) / 2
        
        # Check horizontal alignment
        vertical_spread = max(shoulder_y, hip_y, ankle_y) - min(shoulder_y, hip_y, ankle_y)
        if vertical_spread < 0.15:  # Relatively horizontal
            score += 0.4
        
        # Check elbow angles (should be bent for pushup)
        avg_elbow_angle = (features['left_elbow_angle'] + features['right_elbow_angle']) / 2
        if 90 < avg_elbow_angle < 150:
            score += 0.3
        
        # Check if hands are below shoulders
        wrist_y = (features['left_wrist'][1] + features['right_wrist'][1]) / 2
        if wrist_y > shoulder_y:
            score += 0.3
        
        return min(score, 1.0)
    
    def _score_squat(self, features: Dict) -> float:
        """Score likelihood of squat"""
        score = 0.0
        
        # Check vertical alignment (squat is vertical)
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        ankle_y = (features['left_ankle'][1] + features['right_ankle'][1]) / 2
        
        # Check if person is mostly vertical
        vertical_spread = max(shoulder_y, hip_y, ankle_y) - min(shoulder_y, hip_y, ankle_y)
        if vertical_spread > 0.2:  # Vertical alignment
            score += 0.4
        
        # Check knee angles (should be bent for squat)
        avg_knee_angle = (features['left_knee_angle'] + features['right_knee_angle']) / 2
        if 90 < avg_knee_angle < 150:
            score += 0.3
        
        # Check if feet are on ground (ankles below knees)
        knee_y = (features['left_knee'][1] + features['right_knee'][1]) / 2
        if ankle_y > knee_y:
            score += 0.3
        
        return min(score, 1.0)
    
    def _score_lunge(self, features: Dict) -> float:
        """Score likelihood of lunge"""
        score = 0.0
        
        # Check asymmetric knee angles (one bent, one straight)
        left_knee_angle = features['left_knee_angle']
        right_knee_angle = features['right_knee_angle']
        
        knee_diff = abs(left_knee_angle - right_knee_angle)
        if knee_diff > 30:  # Asymmetric
            score += 0.5
        
        # Check if one knee is significantly bent
        if min(left_knee_angle, right_knee_angle) < 120:
            score += 0.3
        
        # Check vertical alignment
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        
        if abs(shoulder_y - hip_y) < 0.1:  # Upright torso
            score += 0.2
        
        return min(score, 1.0)
    
    def _score_side_lunge(self, features: Dict) -> float:
        """Score likelihood of side lunge"""
        score = 0.0
        
        # Check lateral movement (side lunge involves side-to-side motion)
        left_hip_x = features['left_hip'][0]
        right_hip_x = features['right_hip'][0]
        
        hip_width = abs(left_hip_x - right_hip_x)
        if hip_width > 0.15:  # Wide stance
            score += 0.4
        
        # Check asymmetric knee angles
        left_knee_angle = features['left_knee_angle']
        right_knee_angle = features['right_knee_angle']
        
        knee_diff = abs(left_knee_angle - right_knee_angle)
        if knee_diff > 20:
            score += 0.3
        
        # Check if one knee is bent
        if min(left_knee_angle, right_knee_angle) < 130:
            score += 0.3
        
        return min(score, 1.0)
    
    def _score_plank(self, features: Dict) -> float:
        """Score likelihood of plank"""
        score = 0.0
        
        # Check horizontal alignment (plank is horizontal)
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        ankle_y = (features['left_ankle'][1] + features['right_ankle'][1]) / 2
        
        vertical_spread = max(shoulder_y, hip_y, ankle_y) - min(shoulder_y, hip_y, ankle_y)
        if vertical_spread < 0.1:  # Very horizontal
            score += 0.5
        
        # Check if arms are extended (elbow angles close to 180)
        avg_elbow_angle = (features['left_elbow_angle'] + features['right_elbow_angle']) / 2
        if avg_elbow_angle > 160:  # Arms extended
            score += 0.3
        
        # Check if person is on hands/elbows (wrists below shoulders)
        wrist_y = (features['left_wrist'][1] + features['right_wrist'][1]) / 2
        if wrist_y > shoulder_y:
            score += 0.2
        
        return min(score, 1.0)
    
    def _score_chair_dip(self, features: Dict) -> float:
        """Score likelihood of chair dip"""
        score = 0.0
        
        # Check if person is seated (hips below shoulders)
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        
        if hip_y > shoulder_y:  # Hips below shoulders
            score += 0.4
        
        # Check elbow angles (should be bent for dip)
        avg_elbow_angle = (features['left_elbow_angle'] + features['right_elbow_angle']) / 2
        if 90 < avg_elbow_angle < 150:
            score += 0.3
        
        # Check vertical alignment
        shoulder_y = (features['left_shoulder'][1] + features['right_shoulder'][1]) / 2
        hip_y = (features['left_hip'][1] + features['right_hip'][1]) / 2
        
        if abs(shoulder_y - hip_y) < 0.15:  # Relatively vertical
            score += 0.3
        
        return min(score, 1.0)
    
    def _ml_classification(self, keypoints_sequence: List[np.ndarray]) -> Dict:
        """ML-based classification (when model is available)"""
        features = self.extract_features(keypoints_sequence)
        features_scaled = self.scaler.transform(features.reshape(1, -1))
        
        probabilities = self.model.predict_proba(features_scaled)[0]
        predicted_class = np.argmax(probabilities)
        
        return {
            'exercise': self.exercise_names[predicted_class],
            'confidence': probabilities[predicted_class],
            'all_probabilities': dict(zip(self.exercise_names, probabilities))
        }
    
    def load_model(self, model_path: str):
        """Load trained model"""
        try:
            model_data = joblib.load(model_path)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            self.model_type = 'ml'
            print(f"Loaded ML model from {model_path}")
        except Exception as e:
            print(f"Failed to load model: {e}")
            self._initialize_rule_based_classifier()
    
    def save_model(self, model_path: str):
        """Save trained model"""
        if self.model_type == 'ml':
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names
            }
            joblib.dump(model_data, model_path)
            print(f"Model saved to {model_path}")
