"""
Joint Angle Calculation Utilities
Critical for injury prevention and form analysis
"""

import numpy as np
from typing import Dict, List, Tuple
import math

class JointAngleCalculator:
    def __init__(self):
        """Initialize joint angle calculator"""
        # MediaPipe keypoint indices
        self.keypoint_indices = {
            'nose': 0, 'left_eye': 2, 'right_eye': 5,
            'left_ear': 7, 'right_ear': 8,
            'left_shoulder': 11, 'right_shoulder': 12,
            'left_elbow': 13, 'right_elbow': 14,
            'left_wrist': 15, 'right_wrist': 16,
            'left_hip': 23, 'right_hip': 24,
            'left_knee': 25, 'right_knee': 26,
            'left_ankle': 27, 'right_ankle': 28,
            'left_heel': 29, 'right_heel': 30,
            'left_foot_index': 31, 'right_foot_index': 32
        }
    
    def calculate_all_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """
        Calculate all relevant joint angles for exercise analysis
        
        Args:
            keypoints: Array of 33 keypoints (x, y, z for each)
            
        Returns:
            Dictionary of joint angles in degrees
        """
        angles = {}
        
        # Upper body angles
        angles.update(self._calculate_elbow_angles(keypoints))
        angles.update(self._calculate_shoulder_angles(keypoints))
        
        # Lower body angles
        angles.update(self._calculate_hip_angles(keypoints))
        angles.update(self._calculate_knee_angles(keypoints))
        angles.update(self._calculate_ankle_angles(keypoints))
        
        # Spinal alignment
        angles.update(self._calculate_spinal_angles(keypoints))
        
        return angles
    
    def _calculate_elbow_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate elbow flexion angles"""
        angles = {}
        
        # Left elbow
        shoulder = self._get_keypoint(keypoints, 'left_shoulder')
        elbow = self._get_keypoint(keypoints, 'left_elbow')
        wrist = self._get_keypoint(keypoints, 'left_wrist')
        
        if all(p is not None for p in [shoulder, elbow, wrist]):
            angles['left_elbow'] = self._calculate_angle(shoulder, elbow, wrist)
        
        # Right elbow
        shoulder = self._get_keypoint(keypoints, 'right_shoulder')
        elbow = self._get_keypoint(keypoints, 'right_elbow')
        wrist = self._get_keypoint(keypoints, 'right_wrist')
        
        if all(p is not None for p in [shoulder, elbow, wrist]):
            angles['right_elbow'] = self._calculate_angle(shoulder, elbow, wrist)
        
        return angles
    
    def _calculate_knee_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate knee flexion angles"""
        angles = {}
        
        # Left knee
        hip = self._get_keypoint(keypoints, 'left_hip')
        knee = self._get_keypoint(keypoints, 'left_knee')
        ankle = self._get_keypoint(keypoints, 'left_ankle')
        
        if all(p is not None for p in [hip, knee, ankle]):
            angles['left_knee'] = self._calculate_angle(hip, knee, ankle)
        
        # Right knee
        hip = self._get_keypoint(keypoints, 'right_hip')
        knee = self._get_keypoint(keypoints, 'right_knee')
        ankle = self._get_keypoint(keypoints, 'right_ankle')
        
        if all(p is not None for p in [hip, knee, ankle]):
            angles['right_knee'] = self._calculate_angle(hip, knee, ankle)
        
        return angles
    
    def _calculate_hip_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate hip flexion angles"""
        angles = {}
        
        # Left hip
        shoulder = self._get_keypoint(keypoints, 'left_shoulder')
        hip = self._get_keypoint(keypoints, 'left_hip')
        knee = self._get_keypoint(keypoints, 'left_knee')
        
        if all(p is not None for p in [shoulder, hip, knee]):
            angles['left_hip'] = self._calculate_angle(shoulder, hip, knee)
        
        # Right hip
        shoulder = self._get_keypoint(keypoints, 'right_shoulder')
        hip = self._get_keypoint(keypoints, 'right_hip')
        knee = self._get_keypoint(keypoints, 'right_knee')
        
        if all(p is not None for p in [shoulder, hip, knee]):
            angles['right_hip'] = self._calculate_angle(shoulder, hip, knee)
        
        return angles
    
    def _calculate_shoulder_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate shoulder angles"""
        angles = {}
        
        # Left shoulder
        hip = self._get_keypoint(keypoints, 'left_hip')
        shoulder = self._get_keypoint(keypoints, 'left_shoulder')
        elbow = self._get_keypoint(keypoints, 'left_elbow')
        
        if all(p is not None for p in [hip, shoulder, elbow]):
            angles['left_shoulder'] = self._calculate_angle(hip, shoulder, elbow)
        
        # Right shoulder
        hip = self._get_keypoint(keypoints, 'right_hip')
        shoulder = self._get_keypoint(keypoints, 'right_shoulder')
        elbow = self._get_keypoint(keypoints, 'right_elbow')
        
        if all(p is not None for p in [hip, shoulder, elbow]):
            angles['right_shoulder'] = self._calculate_angle(hip, shoulder, elbow)
        
        return angles
    
    def _calculate_ankle_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate ankle angles"""
        angles = {}
        
        # Left ankle
        knee = self._get_keypoint(keypoints, 'left_knee')
        ankle = self._get_keypoint(keypoints, 'left_ankle')
        foot = self._get_keypoint(keypoints, 'left_foot_index')
        
        if all(p is not None for p in [knee, ankle, foot]):
            angles['left_ankle'] = self._calculate_angle(knee, ankle, foot)
        
        # Right ankle
        knee = self._get_keypoint(keypoints, 'right_knee')
        ankle = self._get_keypoint(keypoints, 'right_ankle')
        foot = self._get_keypoint(keypoints, 'right_foot_index')
        
        if all(p is not None for p in [knee, ankle, foot]):
            angles['right_ankle'] = self._calculate_angle(knee, ankle, foot)
        
        return angles
    
    def _calculate_spinal_angles(self, keypoints: np.ndarray) -> Dict[str, float]:
        """Calculate spinal alignment angles"""
        angles = {}
        
        # Overall spine alignment
        nose = self._get_keypoint(keypoints, 'nose')
        left_shoulder = self._get_keypoint(keypoints, 'left_shoulder')
        right_shoulder = self._get_keypoint(keypoints, 'right_shoulder')
        left_hip = self._get_keypoint(keypoints, 'left_hip')
        right_hip = self._get_keypoint(keypoints, 'right_hip')
        
        if all(p is not None for p in [nose, left_shoulder, right_shoulder, left_hip, right_hip]):
            # Calculate shoulder center
            shoulder_center = (left_shoulder + right_shoulder) / 2
            hip_center = (left_hip + right_hip) / 2
            
            # Calculate spine angle from vertical
            spine_vector = shoulder_center - hip_center
            vertical_vector = np.array([0, -1, 0])
            
            angles['spine_alignment'] = self._calculate_vector_angle(spine_vector, vertical_vector)
        
        return angles
    
    def _get_keypoint(self, keypoints: np.ndarray, name: str) -> Optional[np.ndarray]:
        """Get keypoint coordinates by name"""
        if name in self.keypoint_indices:
            idx = self.keypoint_indices[name]
            return keypoints[idx*3:(idx+1)*3]
        return None
    
    def _calculate_angle(self, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
        """
        Calculate angle between three points (p2 is the vertex)
        
        Args:
            p1, p2, p3: Points forming the angle
            
        Returns:
            Angle in degrees
        """
        # Create vectors
        v1 = p1 - p2
        v2 = p3 - p2
        
        # Calculate angle using dot product
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        cos_angle = np.clip(cos_angle, -1.0, 1.0)  # Prevent numerical errors
        
        angle_rad = np.arccos(cos_angle)
        return np.degrees(angle_rad)
    
    def _calculate_vector_angle(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """Calculate angle between two vectors"""
        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        cos_angle = np.clip(cos_angle, -1.0, 1.0)
        angle_rad = np.arccos(cos_angle)
        return np.degrees(angle_rad)
    
    def calculate_velocity(self, current_angles: Dict, previous_angles: Dict) -> Dict[str, float]:
        """Calculate angular velocities"""
        velocities = {}
        
        for angle_name in current_angles:
            if angle_name in previous_angles:
                velocities[f"{angle_name}_velocity"] = (
                    current_angles[angle_name] - previous_angles[angle_name]
                )
        
        return velocities
    
    def calculate_symmetry_score(self, angles: Dict[str, float]) -> float:
        """Calculate left-right symmetry score"""
        symmetry_pairs = [
            ('left_elbow', 'right_elbow'),
            ('left_knee', 'right_knee'),
            ('left_hip', 'right_hip'),
            ('left_shoulder', 'right_shoulder'),
            ('left_ankle', 'right_ankle')
        ]
        
        total_diff = 0
        valid_pairs = 0
        
        for left_key, right_key in symmetry_pairs:
            if left_key in angles and right_key in angles:
                diff = abs(angles[left_key] - angles[right_key])
                total_diff += diff
                valid_pairs += 1
        
        if valid_pairs == 0:
            return 1.0  # Perfect symmetry if no valid pairs
        
        avg_diff = total_diff / valid_pairs
        # Convert to 0-1 score (lower difference = higher score)
        symmetry_score = max(0, 1 - (avg_diff / 30))  # 30 degrees max difference
        return symmetry_score
