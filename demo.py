#!/usr/bin/env python3
"""
Pose Correction App Demo Script
Demonstrates the core functionality without camera input
"""

import sys
import os
import numpy as np
import time

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.main_processor import PoseProcessor
from backend.models.exercise_classifier import ExerciseClassifier
from backend.models.exercise_error_detector import ExerciseErrorDetector

def create_demo_frame(exercise_type='squat'):
    """Create a demo frame with synthetic pose data"""
    # Create dummy frame
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Add some noise to simulate real camera input
    frame += np.random.randint(0, 50, frame.shape, dtype=np.uint8)
    
    return frame

def run_demo():
    """Run the pose correction demo"""
    print("🎯 Pose Correction App Demo")
    print("=" * 40)
    
    # Initialize processor
    print("Initializing pose processor...")
    processor = PoseProcessor()
    
    # Test exercise classification
    print("\n📊 Testing Exercise Classification:")
    classifier = ExerciseClassifier()
    
    # Generate test sequences for different exercises
    exercises = ['pushup', 'squat', 'lunge', 'plank']
    
    for exercise in exercises:
        print(f"\nTesting {exercise} classification:")
        
        # Create synthetic keypoint sequence
        sequence = []
        for i in range(5):
            # Generate keypoints based on exercise type
            if exercise == 'pushup':
                keypoints = generate_pushup_keypoints()
            elif exercise == 'squat':
                keypoints = generate_squat_keypoints()
            elif exercise == 'lunge':
                keypoints = generate_lunge_keypoints()
            elif exercise == 'plank':
                keypoints = generate_plank_keypoints()
            else:
                keypoints = np.random.rand(33 * 3)
            
            sequence.append(keypoints)
        
        # Test classification
        result = classifier.predict_exercise(sequence)
        print(f"  Predicted: {result['exercise']} (confidence: {result['confidence']:.2f})")
    
    # Test error detection
    print("\n⚠️  Testing Error Detection:")
    error_detector = ExerciseErrorDetector()
    
    # Test squat error detection
    print("\nTesting squat error detection:")
    processor.set_exercise('squat')
    
    # Simulate frames with different errors
    test_cases = [
        ('Normal squat', generate_normal_squat_keypoints()),
        ('Knee cave', generate_knee_cave_squat_keypoints()),
        ('Shallow squat', generate_shallow_squat_keypoints()),
    ]
    
    for case_name, keypoints in test_cases:
        print(f"\n  {case_name}:")
        
        # Calculate angles
        from backend.models.joint_angle_calculator import JointAngleCalculator
        angle_calculator = JointAngleCalculator()
        angles = angle_calculator.calculate_all_angles(keypoints)
        
        # Detect errors
        errors = error_detector.detect_errors('squat', keypoints, angles, 
                                            error_detector.ExercisePhase.DESCENDING)
        
        if errors:
            for error in errors[:2]:  # Show first 2 errors
                print(f"    - {error['message']} (severity: {error['severity']})")
        else:
            print("    - No errors detected")
    
    # Test session processing
    print("\n🔄 Testing Session Processing:")
    processor.reset_session()
    processor.set_exercise('squat')
    
    print("Processing 10 demo frames...")
    for i in range(10):
        frame = create_demo_frame('squat')
        result = processor.process_frame(frame)
        
        if i % 3 == 0:  # Show every 3rd result
            print(f"  Frame {i+1}: {result.get('message', 'Processing...')}")
    
    # Show session stats
    stats = processor.get_session_stats()
    print(f"\nSession Statistics:")
    print(f"  Total frames: {stats['total_frames']}")
    print(f"  Repetitions: {stats['repetition_count']}")
    print(f"  Current exercise: {stats['current_exercise']}")
    print(f"  Average FPS: {stats['fps']:.1f}")
    
    print("\n✅ Demo completed successfully!")
    print("\nTo run the full app:")
    print("1. Run: cd frontend && npm run android (or npm run ios)")
    print("2. Grant camera permissions")
    print("3. Select an exercise and start working out!")

def generate_pushup_keypoints():
    """Generate keypoints for pushup position"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Horizontal alignment
    keypoints[11*3+1] = 0.3  # Left shoulder Y
    keypoints[12*3+1] = 0.3  # Right shoulder Y
    keypoints[23*3+1] = 0.35  # Left hip Y
    keypoints[24*3+1] = 0.35  # Right hip Y
    
    return keypoints

def generate_squat_keypoints():
    """Generate keypoints for squat position"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Vertical alignment
    keypoints[11*3+1] = 0.2  # Left shoulder Y
    keypoints[12*3+1] = 0.2  # Right shoulder Y
    keypoints[23*3+1] = 0.4  # Left hip Y
    keypoints[24*3+1] = 0.4  # Right hip Y
    keypoints[25*3+1] = 0.6  # Left knee Y
    keypoints[26*3+1] = 0.6  # Right knee Y
    
    return keypoints

def generate_lunge_keypoints():
    """Generate keypoints for lunge position"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Asymmetric knee positions
    keypoints[25*3+1] = 0.5  # Left knee Y (bent)
    keypoints[26*3+1] = 0.7  # Right knee Y (straight)
    
    return keypoints

def generate_plank_keypoints():
    """Generate keypoints for plank position"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Very horizontal alignment
    keypoints[11*3+1] = 0.3  # Left shoulder Y
    keypoints[12*3+1] = 0.3  # Right shoulder Y
    keypoints[23*3+1] = 0.3  # Left hip Y
    keypoints[24*3+1] = 0.3  # Right hip Y
    keypoints[27*3+1] = 0.3  # Left ankle Y
    keypoints[28*3+1] = 0.3  # Right ankle Y
    
    return keypoints

def generate_normal_squat_keypoints():
    """Generate keypoints for normal squat"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Symmetric knee angles
    keypoints[25*3+1] = 0.6  # Left knee Y
    keypoints[26*3+1] = 0.6  # Right knee Y
    
    return keypoints

def generate_knee_cave_squat_keypoints():
    """Generate keypoints for squat with knee cave"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Asymmetric knee positions (knee cave)
    keypoints[25*3] = 0.3    # Left knee X (caved in)
    keypoints[26*3] = 0.7    # Right knee X (caved in)
    keypoints[25*3+1] = 0.6  # Left knee Y
    keypoints[26*3+1] = 0.6  # Right knee Y
    
    return keypoints

def generate_shallow_squat_keypoints():
    """Generate keypoints for shallow squat"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4
    
    # Shallow squat (hips not low enough)
    keypoints[23*3+1] = 0.3  # Left hip Y (too high)
    keypoints[24*3+1] = 0.3  # Right hip Y (too high)
    keypoints[25*3+1] = 0.5  # Left knee Y
    keypoints[26*3+1] = 0.5  # Right knee Y
    
    return keypoints

if __name__ == '__main__':
    try:
        run_demo()
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
