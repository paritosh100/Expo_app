"""
Exercise Phase Detection and Error Detection System
Focus on injury prevention with continuous feedback
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from enum import Enum
import json

class ExercisePhase(Enum):
    """Exercise phases for better form analysis"""
    START = "start"
    DESCENDING = "descending"
    BOTTOM = "bottom"
    ASCENDING = "ascending"
    TOP = "top"
    HOLD = "hold"

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class ExerciseErrorDetector:
    def __init__(self):
        """Initialize exercise error detector with injury prevention focus"""
        self.exercise_rules = {
            'pushup': self._check_pushup_errors,
            'squat': self._check_squat_errors,
            'lunge': self._check_lunge_errors,
            'side_lunge': self._check_side_lunge_errors,
            'plank': self._check_plank_errors,
            'chair_dip': self._check_chair_dip_errors
        }
        
        # Phase detection thresholds
        self.phase_thresholds = {
            'pushup': {'depth_threshold': 0.15, 'hold_time': 1.0},
            'squat': {'depth_threshold': 0.2, 'hold_time': 0.5},
            'lunge': {'depth_threshold': 0.18, 'hold_time': 0.3},
            'side_lunge': {'depth_threshold': 0.16, 'hold_time': 0.3},
            'plank': {'stability_threshold': 0.05, 'hold_time': 2.0},
            'chair_dip': {'depth_threshold': 0.12, 'hold_time': 0.5}
        }
        
        # Injury prevention thresholds
        self.injury_thresholds = {
            'knee_cave_angle': 15,  # degrees
            'back_hyperextension': 20,  # degrees
            'shoulder_impingement': 90,  # degrees
            'excessive_forward_lean': 30,  # degrees
            'asymmetry_threshold': 20,  # degrees
            'rapid_movement_threshold': 50  # degrees/second
        }
    
    def detect_exercise_phase(self, exercise: str, keypoints: np.ndarray, 
                            angles: Dict[str, float], previous_phase: ExercisePhase) -> ExercisePhase:
        """
        Detect current exercise phase for better form analysis
        
        Args:
            exercise: Type of exercise
            keypoints: Current pose keypoints
            angles: Current joint angles
            previous_phase: Previous detected phase
            
        Returns:
            Current exercise phase
        """
        if exercise == 'pushup':
            return self._detect_pushup_phase(keypoints, angles, previous_phase)
        elif exercise == 'squat':
            return self._detect_squat_phase(keypoints, angles, previous_phase)
        elif exercise == 'lunge':
            return self._detect_lunge_phase(keypoints, angles, previous_phase)
        elif exercise == 'side_lunge':
            return self._detect_side_lunge_phase(keypoints, angles, previous_phase)
        elif exercise == 'plank':
            return self._detect_plank_phase(keypoints, angles, previous_phase)
        elif exercise == 'chair_dip':
            return self._detect_chair_dip_phase(keypoints, angles, previous_phase)
        
        return ExercisePhase.START
    
    def detect_errors(self, exercise: str, keypoints: np.ndarray, 
                     angles: Dict[str, float], phase: ExercisePhase,
                     velocities: Dict[str, float] = None) -> List[Dict]:
        """
        Detect form errors with injury prevention focus
        
        Args:
            exercise: Type of exercise
            keypoints: Current pose keypoints
            angles: Current joint angles
            phase: Current exercise phase
            velocities: Angular velocities
            
        Returns:
            List of detected errors with severity and corrections
        """
        if exercise in self.exercise_rules:
            errors = self.exercise_rules[exercise](keypoints, angles, phase, velocities)
            # Sort by severity (critical first)
            return sorted(errors, key=lambda x: x['severity'], reverse=True)
        return []
    
    def _detect_pushup_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                           previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect pushup phase"""
        # Get key body points
        nose_y = keypoints[0*3+1]  # Nose Y coordinate
        left_shoulder_y = keypoints[11*3+1]
        right_shoulder_y = keypoints[12*3+1]
        shoulder_y = (left_shoulder_y + right_shoulder_y) / 2
        
        # Calculate depth (how low the body is)
        depth = abs(nose_y - shoulder_y)
        threshold = self.phase_thresholds['pushup']['depth_threshold']
        
        if depth < threshold * 0.3:
            return ExercisePhase.TOP
        elif depth > threshold:
            return ExercisePhase.BOTTOM
        elif previous_phase == ExercisePhase.TOP and depth > threshold * 0.5:
            return ExercisePhase.DESCENDING
        elif previous_phase == ExercisePhase.BOTTOM and depth < threshold * 0.7:
            return ExercisePhase.ASCENDING
        else:
            return previous_phase
    
    def _detect_squat_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                          previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect squat phase"""
        # Use hip height relative to knee height
        left_hip_y = keypoints[23*3+1]
        left_knee_y = keypoints[25*3+1]
        hip_knee_diff = left_hip_y - left_knee_y
        
        threshold = self.phase_thresholds['squat']['depth_threshold']
        
        if hip_knee_diff > threshold * 0.2:
            return ExercisePhase.TOP
        elif hip_knee_diff < -threshold:
            return ExercisePhase.BOTTOM
        elif previous_phase == ExercisePhase.TOP and hip_knee_diff < threshold * 0.5:
            return ExercisePhase.DESCENDING
        elif previous_phase == ExercisePhase.BOTTOM and hip_knee_diff > -threshold * 0.5:
            return ExercisePhase.ASCENDING
        else:
            return previous_phase
    
    def _detect_lunge_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                          previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect lunge phase"""
        # Use front knee angle
        front_knee_angle = angles.get('left_knee', 180)  # Default to standing
        
        if front_knee_angle > 150:
            return ExercisePhase.TOP
        elif front_knee_angle < 90:
            return ExercisePhase.BOTTOM
        elif previous_phase == ExercisePhase.TOP and front_knee_angle < 120:
            return ExercisePhase.DESCENDING
        elif previous_phase == ExercisePhase.BOTTOM and front_knee_angle > 120:
            return ExercisePhase.ASCENDING
        else:
            return previous_phase
    
    def _detect_side_lunge_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                               previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect side lunge phase"""
        # Similar to regular lunge but check lateral movement
        hip_y = (keypoints[23*3+1] + keypoints[24*3+1]) / 2
        knee_y = (keypoints[25*3+1] + keypoints[26*3+1]) / 2
        
        depth = abs(hip_y - knee_y)
        threshold = self.phase_thresholds['side_lunge']['depth_threshold']
        
        if depth < threshold * 0.3:
            return ExercisePhase.TOP
        elif depth > threshold:
            return ExercisePhase.BOTTOM
        elif previous_phase == ExercisePhase.TOP and depth > threshold * 0.5:
            return ExercisePhase.DESCENDING
        elif previous_phase == ExercisePhase.BOTTOM and depth < threshold * 0.7:
            return ExercisePhase.ASCENDING
        else:
            return previous_phase
    
    def _detect_plank_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                          previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect plank phase"""
        # Plank is mostly a hold position
        return ExercisePhase.HOLD
    
    def _detect_chair_dip_phase(self, keypoints: np.ndarray, angles: Dict[str, float], 
                              previous_phase: ExercisePhase) -> ExercisePhase:
        """Detect chair dip phase"""
        # Use elbow angle
        elbow_angle = angles.get('left_elbow', 180)
        
        if elbow_angle > 150:
            return ExercisePhase.TOP
        elif elbow_angle < 90:
            return ExercisePhase.BOTTOM
        elif previous_phase == ExercisePhase.TOP and elbow_angle < 120:
            return ExercisePhase.DESCENDING
        elif previous_phase == ExercisePhase.BOTTOM and elbow_angle > 120:
            return ExercisePhase.ASCENDING
        else:
            return previous_phase
    
    def _check_pushup_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                           phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check pushup form errors with injury prevention focus"""
        errors = []
        
        # 1. Back alignment (CRITICAL - prevents spinal injury)
        left_shoulder_y = keypoints[11*3+1]
        right_shoulder_y = keypoints[12*3+1]
        left_hip_y = keypoints[23*3+1]
        right_hip_y = keypoints[24*3+1]
        
        shoulder_y = (left_shoulder_y + right_shoulder_y) / 2
        hip_y = (left_hip_y + right_hip_y) / 2
        
        back_alignment_diff = abs(shoulder_y - hip_y)
        if back_alignment_diff > 0.05:  # Significant misalignment
            severity = ErrorSeverity.CRITICAL if back_alignment_diff > 0.1 else ErrorSeverity.HIGH
            errors.append({
                'type': 'back_sag',
                'severity': severity.value,
                'message': 'Keep your back straight - engage your core',
                'correction': 'Tighten your abs and glutes to maintain straight line',
                'injury_risk': 'Spinal strain, lower back injury',
                'phase': phase.value
            })
        
        # 2. Head position (prevents neck strain)
        nose_y = keypoints[0*3+1]
        if nose_y < shoulder_y - 0.1:  # Head too low
            errors.append({
                'type': 'head_position',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep your head in neutral position',
                'correction': 'Look slightly forward, not down',
                'injury_risk': 'Neck strain',
                'phase': phase.value
            })
        
        # 3. Hand position (prevents wrist/shoulder injury)
        left_wrist_x = keypoints[15*3]
        right_wrist_x = keypoints[16*3]
        left_shoulder_x = keypoints[11*3]
        right_shoulder_x = keypoints[12*3]
        
        hand_shoulder_alignment = abs((left_wrist_x - left_shoulder_x) - (right_wrist_x - right_shoulder_x))
        if hand_shoulder_alignment > 0.1:
            errors.append({
                'type': 'hand_position',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep hands aligned under shoulders',
                'correction': 'Adjust hand position to be directly under shoulders',
                'injury_risk': 'Wrist strain, shoulder impingement',
                'phase': phase.value
            })
        
        # 4. Range of motion (prevents incomplete movement)
        if phase == ExercisePhase.BOTTOM:
            depth = abs(nose_y - shoulder_y)
            if depth < 0.1:  # Too shallow
                errors.append({
                    'type': 'shallow_pushup',
                    'severity': ErrorSeverity.LOW.value,
                    'message': 'Go deeper for full range of motion',
                    'correction': 'Lower chest closer to ground',
                    'injury_risk': 'Reduced effectiveness',
                    'phase': phase.value
                })
        
        # 5. Rapid movement detection (prevents injury from jerky motion)
        if velocities and 'left_elbow_velocity' in velocities:
            elbow_velocity = abs(velocities['left_elbow_velocity'])
            if elbow_velocity > self.injury_thresholds['rapid_movement_threshold']:
                errors.append({
                    'type': 'rapid_movement',
                    'severity': ErrorSeverity.HIGH.value,
                    'message': 'Slow down your movement',
                    'correction': 'Control the descent and ascent',
                    'injury_risk': 'Muscle strain, joint injury',
                    'phase': phase.value
                })
        
        return errors
    
    def _check_squat_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                          phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check squat form errors with injury prevention focus"""
        errors = []
        
        # 1. Knee cave (CRITICAL - prevents knee injury)
        left_knee_angle = angles.get('left_knee', 180)
        right_knee_angle = angles.get('right_knee', 180)
        
        knee_angle_diff = abs(left_knee_angle - right_knee_angle)
        if knee_angle_diff > self.injury_thresholds['knee_cave_angle']:
            severity = ErrorSeverity.CRITICAL if knee_angle_diff > 30 else ErrorSeverity.HIGH
            errors.append({
                'type': 'knee_cave',
                'severity': severity.value,
                'message': 'Keep knees aligned over toes',
                'correction': 'Push knees outward, engage glutes',
                'injury_risk': 'Knee ligament injury, patellar tracking issues',
                'phase': phase.value
            })
        
        # 2. Forward lean (prevents back injury)
        left_hip_x = keypoints[23*3]
        left_ankle_x = keypoints[27*3]
        left_shoulder_x = keypoints[11*3]
        
        forward_lean = abs(left_shoulder_x - left_ankle_x)
        if forward_lean > self.injury_thresholds['excessive_forward_lean'] / 100:  # Normalized
            errors.append({
                'type': 'excessive_forward_lean',
                'severity': ErrorSeverity.HIGH.value,
                'message': 'Keep chest up, reduce forward lean',
                'correction': 'Engage core, keep weight on heels',
                'injury_risk': 'Lower back strain',
                'phase': phase.value
            })
        
        # 3. Depth check (prevents incomplete movement)
        left_hip_y = keypoints[23*3+1]
        left_knee_y = keypoints[25*3+1]
        
        if phase == ExercisePhase.BOTTOM:
            hip_knee_diff = left_hip_y - left_knee_y
            if hip_knee_diff > -0.05:  # Not deep enough
                errors.append({
                    'type': 'shallow_squat',
                    'severity': ErrorSeverity.MEDIUM.value,
                    'message': 'Go deeper - thighs parallel to ground',
                    'correction': 'Lower until thighs are parallel to floor',
                    'injury_risk': 'Reduced effectiveness',
                    'phase': phase.value
                })
        
        # 4. Heel lift (prevents ankle/knee injury)
        left_heel_y = keypoints[29*3+1]
        left_foot_index_y = keypoints[31*3+1]
        
        if left_heel_y > left_foot_index_y + 0.02:  # Heels lifting
            errors.append({
                'type': 'heel_lift',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep heels on the ground',
                'correction': 'Shift weight back, engage glutes',
                'injury_risk': 'Ankle instability, knee strain',
                'phase': phase.value
            })
        
        # 5. Rapid descent (prevents injury)
        if velocities and 'left_knee_velocity' in velocities:
            knee_velocity = abs(velocities['left_knee_velocity'])
            if knee_velocity > self.injury_thresholds['rapid_movement_threshold']:
                errors.append({
                    'type': 'rapid_descent',
                    'severity': ErrorSeverity.HIGH.value,
                    'message': 'Control your descent',
                    'correction': 'Slow down, control the movement',
                    'injury_risk': 'Knee ligament injury',
                    'phase': phase.value
                })
        
        return errors
    
    def _check_lunge_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                         phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check lunge form errors with injury prevention focus"""
        errors = []
        
        # 1. Front knee alignment (CRITICAL)
        left_knee_x = keypoints[25*3]
        left_ankle_x = keypoints[27*3]
        knee_ankle_alignment = abs(left_knee_x - left_ankle_x)
        
        if knee_ankle_alignment > 0.05:
            errors.append({
                'type': 'knee_over_toe',
                'severity': ErrorSeverity.CRITICAL.value,
                'message': 'Keep front knee over ankle',
                'correction': 'Step back further, maintain vertical shin',
                'injury_risk': 'Knee ligament injury',
                'phase': phase.value
            })
        
        # 2. Back leg position
        right_knee_y = keypoints[26*3+1]
        right_ankle_y = keypoints[28*3+1]
        
        if phase == ExercisePhase.BOTTOM and right_knee_y > right_ankle_y + 0.1:
            errors.append({
                'type': 'back_leg_position',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep back leg straight',
                'correction': 'Straighten back leg, engage glutes',
                'injury_risk': 'Hip flexor strain',
                'phase': phase.value
            })
        
        # 3. Torso alignment
        left_shoulder_y = keypoints[11*3+1]
        right_shoulder_y = keypoints[12*3+1]
        left_hip_y = keypoints[23*3+1]
        right_hip_y = keypoints[24*3+1]
        
        shoulder_alignment = abs(left_shoulder_y - right_shoulder_y)
        hip_alignment = abs(left_hip_y - right_hip_y)
        
        if shoulder_alignment > 0.05 or hip_alignment > 0.05:
            errors.append({
                'type': 'torso_tilt',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep torso upright',
                'correction': 'Engage core, maintain straight posture',
                'injury_risk': 'Lower back strain',
                'phase': phase.value
            })
        
        return errors
    
    def _check_side_lunge_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                               phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check side lunge form errors with injury prevention focus"""
        errors = []
        
        # 1. Knee alignment in side lunge
        left_knee_x = keypoints[25*3]
        left_ankle_x = keypoints[27*3]
        knee_ankle_alignment = abs(left_knee_x - left_ankle_x)
        
        if knee_ankle_alignment > 0.05:
            errors.append({
                'type': 'knee_alignment',
                'severity': ErrorSeverity.HIGH.value,
                'message': 'Keep knee over ankle',
                'correction': 'Track knee over toes, push hips back',
                'injury_risk': 'Knee ligament injury',
                'phase': phase.value
            })
        
        # 2. Foot position
        left_foot_x = keypoints[31*3]
        right_foot_x = keypoints[32*3]
        foot_width = abs(left_foot_x - right_foot_x)
        
        if foot_width < 0.3:  # Feet too close
            errors.append({
                'type': 'narrow_stance',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Widen your stance',
                'correction': 'Step wider for better stability',
                'injury_risk': 'Loss of balance, ankle injury',
                'phase': phase.value
            })
        
        return errors
    
    def _check_plank_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                          phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check plank form errors with injury prevention focus"""
        errors = []
        
        # 1. Hip position (CRITICAL for plank)
        left_shoulder_y = keypoints[11*3+1]
        right_shoulder_y = keypoints[12*3+1]
        left_hip_y = keypoints[23*3+1]
        right_hip_y = keypoints[24*3+1]
        
        shoulder_y = (left_shoulder_y + right_shoulder_y) / 2
        hip_y = (left_hip_y + right_hip_y) / 2
        
        hip_shoulder_diff = hip_y - shoulder_y
        
        if hip_shoulder_diff > 0.05:  # Hips too high
            errors.append({
                'type': 'hips_too_high',
                'severity': ErrorSeverity.HIGH.value,
                'message': 'Lower your hips',
                'correction': 'Engage core, create straight line',
                'injury_risk': 'Reduced effectiveness',
                'phase': phase.value
            })
        elif hip_shoulder_diff < -0.05:  # Hips too low
            errors.append({
                'type': 'hips_too_low',
                'severity': ErrorSeverity.HIGH.value,
                'message': 'Raise your hips slightly',
                'correction': 'Engage core, avoid arching back',
                'injury_risk': 'Lower back strain',
                'phase': phase.value
            })
        
        # 2. Head position
        nose_y = keypoints[0*3+1]
        if nose_y < shoulder_y - 0.1:
            errors.append({
                'type': 'head_position',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep head in neutral position',
                'correction': 'Look at ground, maintain neck alignment',
                'injury_risk': 'Neck strain',
                'phase': phase.value
            })
        
        return errors
    
    def _check_chair_dip_errors(self, keypoints: np.ndarray, angles: Dict[str, float], 
                              phase: ExercisePhase, velocities: Dict[str, float] = None) -> List[Dict]:
        """Check chair dip form errors with injury prevention focus"""
        errors = []
        
        # 1. Shoulder position (CRITICAL - prevents shoulder injury)
        left_shoulder_y = keypoints[11*3+1]
        left_elbow_y = keypoints[13*3+1]
        
        if left_elbow_y > left_shoulder_y + 0.05:  # Elbows too high
            errors.append({
                'type': 'shoulder_position',
                'severity': ErrorSeverity.CRITICAL.value,
                'message': 'Keep shoulders down',
                'correction': 'Depress shoulders, avoid shrugging',
                'injury_risk': 'Shoulder impingement',
                'phase': phase.value
            })
        
        # 2. Range of motion
        elbow_angle = angles.get('left_elbow', 180)
        if phase == ExercisePhase.BOTTOM and elbow_angle > 100:
            errors.append({
                'type': 'shallow_dip',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Go deeper for full range',
                'correction': 'Lower until shoulders are level with elbows',
                'injury_risk': 'Reduced effectiveness',
                'phase': phase.value
            })
        
        # 3. Forward lean
        left_shoulder_x = keypoints[11*3]
        left_hip_x = keypoints[23*3]
        
        forward_lean = abs(left_shoulder_x - left_hip_x)
        if forward_lean > 0.1:
            errors.append({
                'type': 'excessive_lean',
                'severity': ErrorSeverity.MEDIUM.value,
                'message': 'Keep torso upright',
                'correction': 'Engage core, maintain vertical position',
                'injury_risk': 'Shoulder strain',
                'phase': phase.value
            })
        
        return errors
    
    def get_injury_prevention_tips(self, exercise: str, phase: ExercisePhase) -> List[str]:
        """Get general injury prevention tips for exercise phase"""
        tips = {
            'pushup': {
                'descending': ['Engage core before lowering', 'Control the descent'],
                'bottom': ['Maintain straight line', 'Don\'t let hips sag'],
                'ascending': ['Push through chest', 'Keep body rigid']
            },
            'squat': {
                'descending': ['Keep knees over toes', 'Control the descent'],
                'bottom': ['Maintain knee alignment', 'Keep chest up'],
                'ascending': ['Drive through heels', 'Engage glutes']
            },
            'lunge': {
                'descending': ['Step back far enough', 'Keep front knee over ankle'],
                'bottom': ['Maintain upright torso', 'Keep back leg straight'],
                'ascending': ['Drive through front heel', 'Return to starting position']
            },
            'plank': {
                'hold': ['Engage core continuously', 'Maintain straight line', 'Breathe normally']
            }
        }
        
        return tips.get(exercise, {}).get(phase.value, [])
