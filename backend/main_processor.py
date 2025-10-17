"""
Main Pose Processing Module
Integrates all components for real-time pose correction
"""

import numpy as np
import json
import time
from typing import Dict, List, Optional, Tuple
from backend.models.pose_detector import PoseDetector
from backend.models.joint_angle_calculator import JointAngleCalculator
from backend.models.exercise_classifier import ExerciseClassifier
from backend.models.exercise_error_detector import ExerciseErrorDetector, ExercisePhase

class PoseProcessor:
    def __init__(self):
        """Initialize the main pose processing system"""
        self.pose_detector = PoseDetector()
        self.angle_calculator = JointAngleCalculator()
        self.exercise_classifier = ExerciseClassifier()
        self.error_detector = ExerciseErrorDetector()
        
        # State tracking
        self.current_exercise = None
        self.current_phase = ExercisePhase.START
        self.keypoint_history = []
        self.angle_history = []
        self.repetition_count = 0
        self.session_start_time = time.time()
        
        # Configuration
        self.max_history_length = 10  # Keep last 10 frames
        self.min_confidence_threshold = 0.5
        self.exercise_confidence_threshold = 0.7
        
        # Performance tracking
        self.processing_times = []
        self.frame_count = 0
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Process a single frame and return analysis results
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Dictionary with pose analysis results
        """
        start_time = time.time()
        self.frame_count += 1
        
        try:
            # 1. Detect pose
            pose_result = self.pose_detector.detect_pose(frame)
            
            if pose_result is None or pose_result['confidence'] < self.min_confidence_threshold:
                return self._create_no_pose_result()
            
            keypoints = pose_result['keypoints']
            
            # 2. Calculate joint angles
            angles = self.angle_calculator.calculate_all_angles(keypoints)
            
            # 3. Update history
            self._update_history(keypoints, angles)
            
            # 4. Classify exercise (if not already determined)
            if self.current_exercise is None or len(self.keypoint_history) >= 5:
                exercise_result = self.exercise_classifier.predict_exercise(self.keypoint_history)
                if exercise_result['confidence'] > self.exercise_confidence_threshold:
                    self.current_exercise = exercise_result['exercise']
            
            # 5. Detect exercise phase
            if self.current_exercise:
                self.current_phase = self.error_detector.detect_exercise_phase(
                    self.current_exercise, keypoints, angles, self.current_phase
                )
            
            # 6. Detect errors
            errors = []
            if self.current_exercise:
                velocities = self._calculate_velocities()
                errors = self.error_detector.detect_errors(
                    self.current_exercise, keypoints, angles, self.current_phase, velocities
                )
            
            # 7. Count repetitions
            repetition_detected = self._detect_repetition()
            if repetition_detected:
                self.repetition_count += 1
            
            # 8. Generate feedback
            feedback = self._generate_feedback(errors)
            
            # 9. Calculate processing time
            processing_time = time.time() - start_time
            self.processing_times.append(processing_time)
            if len(self.processing_times) > 100:
                self.processing_times.pop(0)
            
            return {
                'success': True,
                'keypoints': keypoints.tolist(),
                'angles': angles,
                'exercise': self.current_exercise,
                'phase': self.current_phase.value,
                'errors': errors,
                'feedback': feedback,
                'repetition_count': self.repetition_count,
                'repetition_detected': repetition_detected,
                'confidence': pose_result['confidence'],
                'processing_time_ms': processing_time * 1000,
                'timestamp': time.time(),
                'session_duration': time.time() - self.session_start_time
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _update_history(self, keypoints: np.ndarray, angles: Dict[str, float]):
        """Update keypoint and angle history"""
        self.keypoint_history.append(keypoints.copy())
        self.angle_history.append(angles.copy())
        
        # Keep only recent history
        if len(self.keypoint_history) > self.max_history_length:
            self.keypoint_history.pop(0)
        if len(self.angle_history) > self.max_history_length:
            self.angle_history.pop(0)
    
    def _calculate_velocities(self) -> Dict[str, float]:
        """Calculate angular velocities from history"""
        if len(self.angle_history) < 2:
            return {}
        
        current_angles = self.angle_history[-1]
        previous_angles = self.angle_history[-2]
        
        return self.angle_calculator.calculate_velocity(current_angles, previous_angles)
    
    def _detect_repetition(self) -> bool:
        """Detect if a repetition was completed"""
        if not self.current_exercise or len(self.angle_history) < 5:
            return False
        
        # Simple repetition detection based on phase changes
        if (self.current_phase == ExercisePhase.TOP and 
            len(self.keypoint_history) >= 3):
            
            # Check if we went through a full cycle
            recent_phases = []
            for i in range(min(5, len(self.keypoint_history))):
                phase = self.error_detector.detect_exercise_phase(
                    self.current_exercise, 
                    self.keypoint_history[-(i+1)], 
                    self.angle_history[-(i+1)], 
                    ExercisePhase.START
                )
                recent_phases.append(phase)
            
            # Check for TOP -> DESCENDING -> BOTTOM -> ASCENDING -> TOP pattern
            if (ExercisePhase.DESCENDING in recent_phases and 
                ExercisePhase.BOTTOM in recent_phases and 
                ExercisePhase.ASCENDING in recent_phases):
                return True
        
        return False
    
    def _generate_feedback(self, errors: List[Dict]) -> Dict:
        """Generate user feedback based on detected errors"""
        feedback = {
            'primary_message': '',
            'secondary_messages': [],
            'voice_instruction': '',
            'visual_indicators': [],
            'injury_warnings': [],
            'encouragement': []
        }
        
        if not errors:
            # No errors - provide encouragement
            feedback['primary_message'] = 'Great form! Keep it up!'
            feedback['encouragement'] = ['Perfect!', 'Excellent technique!', 'You\'re doing great!']
            return feedback
        
        # Sort errors by severity
        critical_errors = [e for e in errors if e['severity'] >= 4]
        high_errors = [e for e in errors if e['severity'] == 3]
        medium_errors = [e for e in errors if e['severity'] == 2]
        
        # Prioritize critical errors
        if critical_errors:
            error = critical_errors[0]
            feedback['primary_message'] = f"⚠️ {error['message']}"
            feedback['voice_instruction'] = error['correction']
            feedback['injury_warnings'] = [error['injury_risk']]
            feedback['visual_indicators'] = ['critical']
        
        elif high_errors:
            error = high_errors[0]
            feedback['primary_message'] = f"⚠️ {error['message']}"
            feedback['voice_instruction'] = error['correction']
            feedback['visual_indicators'] = ['high']
        
        elif medium_errors:
            error = medium_errors[0]
            feedback['primary_message'] = error['message']
            feedback['voice_instruction'] = error['correction']
            feedback['visual_indicators'] = ['medium']
        
        # Add secondary messages for additional errors
        remaining_errors = errors[1:3]  # Show max 2 additional errors
        feedback['secondary_messages'] = [e['message'] for e in remaining_errors]
        
        return feedback
    
    def _create_no_pose_result(self) -> Dict:
        """Create result when no pose is detected"""
        return {
            'success': False,
            'error': 'No pose detected',
            'message': 'Make sure your full body is visible in the camera',
            'timestamp': time.time()
        }
    
    def reset_session(self):
        """Reset session data"""
        self.current_exercise = None
        self.current_phase = ExercisePhase.START
        self.keypoint_history = []
        self.angle_history = []
        self.repetition_count = 0
        self.session_start_time = time.time()
        self.processing_times = []
        self.frame_count = 0
    
    def get_session_stats(self) -> Dict:
        """Get session statistics"""
        avg_processing_time = np.mean(self.processing_times) if self.processing_times else 0
        
        return {
            'total_frames': self.frame_count,
            'average_processing_time_ms': avg_processing_time * 1000,
            'repetition_count': self.repetition_count,
            'session_duration_seconds': time.time() - self.session_start_time,
            'current_exercise': self.current_exercise,
            'fps': self.frame_count / (time.time() - self.session_start_time) if self.session_start_time else 0
        }
    
    def set_exercise(self, exercise: str):
        """Manually set the exercise type"""
        if exercise in ['pushup', 'squat', 'lunge', 'side_lunge', 'plank', 'chair_dip']:
            self.current_exercise = exercise
            self.current_phase = ExercisePhase.START
            return True
        return False
    
    def get_exercise_tips(self) -> List[str]:
        """Get general tips for current exercise"""
        if not self.current_exercise:
            return []
        
        return self.error_detector.get_injury_prevention_tips(
            self.current_exercise, self.current_phase
        )
