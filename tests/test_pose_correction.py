"""
Unit Tests for Pose Correction App
Tests core functionality of pose detection and error detection
"""

import pytest
import numpy as np
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.models.pose_detector import PoseDetector
from backend.models.joint_angle_calculator import JointAngleCalculator
from backend.models.exercise_classifier import ExerciseClassifier
from backend.models.exercise_error_detector import ExerciseErrorDetector, ExercisePhase
from backend.main_processor import PoseProcessor

class TestPoseDetector:
    """Test pose detection functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.pose_detector = PoseDetector()
        self.dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    def test_pose_detector_initialization(self):
        """Test pose detector initializes correctly"""
        assert self.pose_detector is not None
        assert hasattr(self.pose_detector, 'mp_pose')
        assert hasattr(self.pose_detector, 'pose')
    
    def test_detect_pose_no_person(self):
        """Test pose detection with no person in frame"""
        result = self.pose_detector.detect_pose(self.dummy_frame)
        assert result is None
    
    def test_keypoint_names(self):
        """Test keypoint names are properly defined"""
        assert len(self.pose_detector.keypoint_names) == 33
        assert 'nose' in self.pose_detector.keypoint_names
        assert 'left_shoulder' in self.pose_detector.keypoint_names
        assert 'right_shoulder' in self.pose_detector.keypoint_names

class TestJointAngleCalculator:
    """Test joint angle calculation functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.angle_calculator = JointAngleCalculator()
        # Create dummy keypoints (33 keypoints * 3 coordinates)
        self.dummy_keypoints = np.random.rand(33 * 3)
    
    def test_angle_calculator_initialization(self):
        """Test angle calculator initializes correctly"""
        assert self.angle_calculator is not None
        assert hasattr(self.angle_calculator, 'keypoint_indices')
    
    def test_calculate_all_angles(self):
        """Test calculation of all joint angles"""
        angles = self.angle_calculator.calculate_all_angles(self.dummy_keypoints)
        
        # Check that angles are returned
        assert isinstance(angles, dict)
        assert len(angles) > 0
        
        # Check specific angles exist
        expected_angles = ['left_elbow', 'right_elbow', 'left_knee', 'right_knee']
        for angle_name in expected_angles:
            assert angle_name in angles
            assert isinstance(angles[angle_name], (int, float))
            assert 0 <= angles[angle_name] <= 180  # Reasonable angle range
    
    def test_calculate_angle(self):
        """Test angle calculation between three points"""
        p1 = np.array([0, 0])
        p2 = np.array([1, 0])
        p3 = np.array([1, 1])
        
        angle = self.angle_calculator._calculate_angle(p1, p2, p3)
        assert abs(angle - 90) < 1  # Should be approximately 90 degrees
    
    def test_calculate_velocity(self):
        """Test velocity calculation"""
        current_angles = {'left_knee': 90, 'right_knee': 95}
        previous_angles = {'left_knee': 100, 'right_knee': 105}
        
        velocities = self.angle_calculator.calculate_velocity(current_angles, previous_angles)
        
        assert 'left_knee_velocity' in velocities
        assert 'right_knee_velocity' in velocities
        assert velocities['left_knee_velocity'] == -10  # 90 - 100
        assert velocities['right_knee_velocity'] == -10  # 95 - 105
    
    def test_symmetry_score(self):
        """Test symmetry score calculation"""
        # Perfectly symmetric angles
        symmetric_angles = {
            'left_elbow': 90, 'right_elbow': 90,
            'left_knee': 120, 'right_knee': 120,
            'left_hip': 150, 'right_hip': 150
        }
        
        score = self.angle_calculator.calculate_symmetry_score(symmetric_angles)
        assert score == 1.0  # Perfect symmetry
        
        # Asymmetric angles
        asymmetric_angles = {
            'left_elbow': 90, 'right_elbow': 120,
            'left_knee': 120, 'right_knee': 150,
            'left_hip': 150, 'right_hip': 180
        }
        
        score = self.angle_calculator.calculate_symmetry_score(asymmetric_angles)
        assert score < 1.0  # Less than perfect symmetry

class TestExerciseClassifier:
    """Test exercise classification functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.classifier = ExerciseClassifier()
        # Create dummy keypoint sequence
        self.dummy_sequence = [np.random.rand(33 * 3) for _ in range(5)]
    
    def test_classifier_initialization(self):
        """Test classifier initializes correctly"""
        assert self.classifier is not None
        assert hasattr(self.classifier, 'exercise_names')
        assert len(self.classifier.exercise_names) == 6
    
    def test_extract_features(self):
        """Test feature extraction from keypoint sequence"""
        features = self.classifier.extract_features(self.dummy_sequence)
        
        assert isinstance(features, np.ndarray)
        assert len(features) > 0
    
    def test_predict_exercise(self):
        """Test exercise prediction"""
        result = self.classifier.predict_exercise(self.dummy_sequence)
        
        assert isinstance(result, dict)
        assert 'exercise' in result
        assert 'confidence' in result
        assert result['exercise'] in self.classifier.exercise_names
        assert 0 <= result['confidence'] <= 1
    
    def test_rule_based_classification(self):
        """Test rule-based classification for specific exercises"""
        # Test pushup detection
        pushup_keypoints = self._create_pushup_keypoints()
        pushup_result = self.classifier._score_pushup(pushup_keypoints)
        assert 0 <= pushup_result <= 1
        
        # Test squat detection
        squat_keypoints = self._create_squat_keypoints()
        squat_result = self.classifier._score_squat(squat_keypoints)
        assert 0 <= squat_result <= 1
    
    def _create_pushup_keypoints(self):
        """Create dummy keypoints for pushup position"""
        features = {}
        # Horizontal alignment (pushup position)
        features['left_shoulder'] = np.array([0.5, 0.3])
        features['right_shoulder'] = np.array([0.5, 0.3])
        features['left_hip'] = np.array([0.5, 0.4])
        features['right_hip'] = np.array([0.5, 0.4])
        features['left_ankle'] = np.array([0.5, 0.5])
        features['right_ankle'] = np.array([0.5, 0.5])
        
        # Bent elbows
        features['left_elbow'] = np.array([0.4, 0.35])
        features['right_elbow'] = np.array([0.6, 0.35])
        features['left_wrist'] = np.array([0.3, 0.4])
        features['right_wrist'] = np.array([0.7, 0.4])
        
        # Calculate angles
        features['left_elbow_angle'] = 120
        features['right_elbow_angle'] = 120
        features['left_knee_angle'] = 180
        features['right_knee_angle'] = 180
        
        return features
    
    def _create_squat_keypoints(self):
        """Create dummy keypoints for squat position"""
        features = {}
        # Vertical alignment (squat position)
        features['left_shoulder'] = np.array([0.5, 0.2])
        features['right_shoulder'] = np.array([0.5, 0.2])
        features['left_hip'] = np.array([0.5, 0.4])
        features['right_hip'] = np.array([0.5, 0.4])
        features['left_ankle'] = np.array([0.5, 0.8])
        features['right_ankle'] = np.array([0.5, 0.8])
        
        # Bent knees
        features['left_knee'] = np.array([0.5, 0.6])
        features['right_knee'] = np.array([0.5, 0.6])
        
        # Calculate angles
        features['left_elbow_angle'] = 180
        features['right_elbow_angle'] = 180
        features['left_knee_angle'] = 120
        features['right_knee_angle'] = 120
        
        return features

class TestExerciseErrorDetector:
    """Test exercise error detection functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.error_detector = ExerciseErrorDetector()
        self.dummy_keypoints = np.random.rand(33 * 3)
        self.dummy_angles = {
            'left_elbow': 120,
            'right_elbow': 120,
            'left_knee': 90,
            'right_knee': 90,
            'left_hip': 150,
            'right_hip': 150
        }
    
    def test_error_detector_initialization(self):
        """Test error detector initializes correctly"""
        assert self.error_detector is not None
        assert hasattr(self.error_detector, 'exercise_rules')
        assert len(self.error_detector.exercise_rules) == 6
    
    def test_detect_exercise_phase(self):
        """Test exercise phase detection"""
        phase = self.error_detector.detect_exercise_phase(
            'squat', self.dummy_keypoints, self.dummy_angles, ExercisePhase.START
        )
        
        assert isinstance(phase, ExercisePhase)
        assert phase in [ExercisePhase.START, ExercisePhase.DESCENDING, 
                        ExercisePhase.BOTTOM, ExercisePhase.ASCENDING, ExercisePhase.TOP]
    
    def test_detect_errors(self):
        """Test error detection"""
        errors = self.error_detector.detect_errors(
            'squat', self.dummy_keypoints, self.dummy_angles, ExercisePhase.DESCENDING
        )
        
        assert isinstance(errors, list)
        # Each error should have required fields
        for error in errors:
            assert 'type' in error
            assert 'severity' in error
            assert 'message' in error
            assert 'correction' in error
            assert 'injury_risk' in error
            assert 'phase' in error
    
    def test_squat_error_detection(self):
        """Test specific squat error detection"""
        # Create keypoints with knee cave (asymmetric knee angles)
        keypoints_with_knee_cave = self.dummy_keypoints.copy()
        angles_with_knee_cave = self.dummy_angles.copy()
        angles_with_knee_cave['left_knee'] = 60
        angles_with_knee_cave['right_knee'] = 120  # 60 degree difference
        
        errors = self.error_detector._check_squat_errors(
            keypoints_with_knee_cave, angles_with_knee_cave, 
            ExercisePhase.DESCENDING, None
        )
        
        # Should detect knee cave error
        knee_cave_errors = [e for e in errors if e['type'] == 'knee_cave']
        assert len(knee_cave_errors) > 0
        assert knee_cave_errors[0]['severity'] >= 3  # High or critical severity
    
    def test_pushup_error_detection(self):
        """Test specific pushup error detection"""
        # Create keypoints with back sag
        keypoints_with_back_sag = self.dummy_keypoints.copy()
        # Modify shoulder and hip positions to create back sag
        keypoints_with_back_sag[11*3+1] = 0.3  # Left shoulder Y
        keypoints_with_back_sag[12*3+1] = 0.3  # Right shoulder Y
        keypoints_with_back_sag[23*3+1] = 0.5  # Left hip Y (lower)
        keypoints_with_back_sag[24*3+1] = 0.5  # Right hip Y (lower)
        
        errors = self.error_detector._check_pushup_errors(
            keypoints_with_back_sag, self.dummy_angles, 
            ExercisePhase.DESCENDING, None
        )
        
        # Should detect back sag error
        back_sag_errors = [e for e in errors if e['type'] == 'back_sag']
        assert len(back_sag_errors) > 0
        assert back_sag_errors[0]['severity'] >= 3  # High or critical severity

class TestPoseProcessor:
    """Test main pose processor functionality"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = PoseProcessor()
        self.dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    def test_processor_initialization(self):
        """Test processor initializes correctly"""
        assert self.processor is not None
        assert hasattr(self.processor, 'pose_detector')
        assert hasattr(self.processor, 'angle_calculator')
        assert hasattr(self.processor, 'exercise_classifier')
        assert hasattr(self.processor, 'error_detector')
    
    def test_process_frame_no_pose(self):
        """Test frame processing with no pose detected"""
        result = self.processor.process_frame(self.dummy_frame)
        
        assert isinstance(result, dict)
        assert result['success'] == False
        assert 'error' in result
    
    def test_set_exercise(self):
        """Test setting exercise type"""
        success = self.processor.set_exercise('squat')
        assert success == True
        assert self.processor.current_exercise == 'squat'
        
        # Test invalid exercise
        success = self.processor.set_exercise('invalid_exercise')
        assert success == False
    
    def test_reset_session(self):
        """Test session reset"""
        self.processor.current_exercise = 'squat'
        self.processor.repetition_count = 5
        
        self.processor.reset_session()
        
        assert self.processor.current_exercise is None
        assert self.processor.repetition_count == 0
    
    def test_get_session_stats(self):
        """Test getting session statistics"""
        stats = self.processor.get_session_stats()
        
        assert isinstance(stats, dict)
        assert 'total_frames' in stats
        assert 'repetition_count' in stats
        assert 'session_duration_seconds' in stats
        assert 'current_exercise' in stats
        assert 'fps' in stats

# Integration tests
class TestIntegration:
    """Integration tests for the complete system"""
    
    def test_end_to_end_processing(self):
        """Test complete end-to-end processing pipeline"""
        processor = PoseProcessor()
        
        # Set exercise
        processor.set_exercise('squat')
        
        # Process multiple frames
        for i in range(5):
            result = processor.process_frame(np.zeros((480, 640, 3), dtype=np.uint8))
            assert isinstance(result, dict)
        
        # Check session stats
        stats = processor.get_session_stats()
        assert stats['total_frames'] == 5
        assert stats['current_exercise'] == 'squat'

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
