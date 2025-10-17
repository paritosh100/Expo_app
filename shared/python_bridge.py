"""
Python Bridge for React Native
Handles communication between React Native and Python ML models
This is a standalone version that doesn't require external packages
"""

import json
import numpy as np
from typing import Dict, List, Optional
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

try:
    from backend.main_processor import PoseProcessor
except ImportError:
    # Fallback for when backend modules aren't available
    PoseProcessor = None

class ReactNativePythonBridge:
    def __init__(self):
        """Initialize the Python bridge"""
        self.pose_processor = PoseProcessor() if PoseProcessor else None
        self.is_initialized = False
        
    def initialize(self) -> Dict:
        """Initialize the pose processing system"""
        try:
            if PoseProcessor:
                self.pose_processor = PoseProcessor()
                self.is_initialized = True
                return {
                    'success': True,
                    'message': 'Pose processor initialized successfully'
                }
            else:
                return {
                    'success': False,
                    'error': 'PoseProcessor not available - backend modules not installed'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_frame(self, frame_data: str) -> Dict:
        """
        Process frame data from React Native
        
        Args:
            frame_data: Base64 encoded frame data or frame array
            
        Returns:
            Processing results as JSON string
        """
        try:
            if not self.is_initialized:
                return {
                    'success': False,
                    'error': 'Pose processor not initialized'
                }
            
            # Convert frame data to numpy array
            # This would need to be implemented based on how React Native sends data
            frame = self._decode_frame_data(frame_data)
            
            # Process the frame
            result = self.pose_processor.process_frame(frame)
            
            # Convert numpy arrays to lists for JSON serialization
            if result.get('success') and 'keypoints' in result:
                result['keypoints'] = result['keypoints'].tolist() if isinstance(result['keypoints'], np.ndarray) else result['keypoints']
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def set_exercise(self, exercise: str) -> Dict:
        """Set the current exercise type"""
        try:
            success = self.pose_processor.set_exercise(exercise)
            return {
                'success': success,
                'exercise': exercise if success else None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def reset_session(self) -> Dict:
        """Reset the current session"""
        try:
            self.pose_processor.reset_session()
            return {
                'success': True,
                'message': 'Session reset successfully'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_session_stats(self) -> Dict:
        """Get current session statistics"""
        try:
            stats = self.pose_processor.get_session_stats()
            return {
                'success': True,
                'stats': stats
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_exercise_tips(self) -> Dict:
        """Get tips for current exercise"""
        try:
            tips = self.pose_processor.get_exercise_tips()
            return {
                'success': True,
                'tips': tips
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _decode_frame_data(self, frame_data: str) -> np.ndarray:
        """
        Decode frame data from React Native
        This is a placeholder - actual implementation depends on data format
        """
        # For now, return a dummy frame
        # In real implementation, this would decode base64 or handle other formats
        return np.zeros((480, 640, 3), dtype=np.uint8)
    
    def get_supported_exercises(self) -> Dict:
        """Get list of supported exercises"""
        return {
            'success': True,
            'exercises': [
                'pushup', 'squat', 'lunge', 'side_lunge', 'plank', 'chair_dip'
            ]
        }
    
    def get_exercise_info(self, exercise: str) -> Dict:
        """Get information about a specific exercise"""
        exercise_info = {
            'pushup': {
                'name': 'Push-ups',
                'description': 'Upper body strength exercise',
                'difficulty': 'Beginner',
                'duration': '30 seconds',
                'tips': [
                    'Keep your back straight',
                    'Engage your core',
                    'Control the movement'
                ],
                'common_errors': [
                    'Back sagging',
                    'Head dropping',
                    'Hands too wide/narrow'
                ]
            },
            'squat': {
                'name': 'Squats',
                'description': 'Lower body strength exercise',
                'difficulty': 'Beginner',
                'duration': '45 seconds',
                'tips': [
                    'Keep knees over toes',
                    'Engage glutes',
                    'Maintain upright posture'
                ],
                'common_errors': [
                    'Knee cave',
                    'Excessive forward lean',
                    'Shallow depth'
                ]
            },
            'lunge': {
                'name': 'Lunges',
                'description': 'Single leg strength exercise',
                'difficulty': 'Intermediate',
                'duration': '60 seconds',
                'tips': [
                    'Step back far enough',
                    'Keep front knee over ankle',
                    'Maintain upright torso'
                ],
                'common_errors': [
                    'Knee over toe',
                    'Torso tilting',
                    'Back leg position'
                ]
            },
            'side_lunge': {
                'name': 'Side Lunges',
                'description': 'Lateral strength exercise',
                'difficulty': 'Intermediate',
                'duration': '60 seconds',
                'tips': [
                    'Wide stance',
                    'Track knee over ankle',
                    'Push hips back'
                ],
                'common_errors': [
                    'Knee alignment',
                    'Narrow stance',
                    'Loss of balance'
                ]
            },
            'plank': {
                'name': 'Plank',
                'description': 'Core stability exercise',
                'difficulty': 'Beginner',
                'duration': '30 seconds',
                'tips': [
                    'Engage core continuously',
                    'Maintain straight line',
                    'Breathe normally'
                ],
                'common_errors': [
                    'Hips too high/low',
                    'Head position',
                    'Core disengagement'
                ]
            },
            'chair_dip': {
                'name': 'Chair Dips',
                'description': 'Tricep strength exercise',
                'difficulty': 'Intermediate',
                'duration': '45 seconds',
                'tips': [
                    'Keep shoulders down',
                    'Control the movement',
                    'Full range of motion'
                ],
                'common_errors': [
                    'Shoulder shrugging',
                    'Shallow depth',
                    'Excessive lean'
                ]
            }
        }
        
        if exercise in exercise_info:
            return {
                'success': True,
                'exercise_info': exercise_info[exercise]
            }
        else:
            return {
                'success': False,
                'error': 'Exercise not found'
            }

# Global instance for React Native to use
bridge_instance = ReactNativePythonBridge()

def initialize():
    """Initialize the bridge"""
    return bridge_instance.initialize()

def process_frame(frame_data):
    """Process frame data"""
    return bridge_instance.process_frame(frame_data)

def set_exercise(exercise):
    """Set exercise type"""
    return bridge_instance.set_exercise(exercise)

def reset_session():
    """Reset session"""
    return bridge_instance.reset_session()

def get_session_stats():
    """Get session stats"""
    return bridge_instance.get_session_stats()

def get_exercise_tips():
    """Get exercise tips"""
    return bridge_instance.get_exercise_tips()

def get_supported_exercises():
    """Get supported exercises"""
    return bridge_instance.get_supported_exercises()

def get_exercise_info(exercise):
    """Get exercise info"""
    return bridge_instance.get_exercise_info(exercise)
