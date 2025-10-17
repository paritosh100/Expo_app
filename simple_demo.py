#!/usr/bin/env python3
"""
Pose Correction App - Simple Demo
Works without complex ML dependencies
"""

import sys
import os
import time
import random

def create_mock_pose_processor():
    """Create a mock pose processor for demo purposes"""
    class MockPoseProcessor:
        def __init__(self):
            self.current_exercise = None
            self.repetition_count = 0
            self.session_start_time = time.time()
            self.frame_count = 0
        
        def set_exercise(self, exercise):
            self.current_exercise = exercise
            return True
        
        def process_frame(self, frame):
            """Mock frame processing"""
            self.frame_count += 1
            
            # Simulate processing delay
            time.sleep(0.01)
            
            # Generate mock results based on exercise
            if self.current_exercise == 'squat':
                return self._mock_squat_processing()
            elif self.current_exercise == 'pushup':
                return self._mock_pushup_processing()
            else:
                return self._mock_generic_processing()
        
        def _mock_squat_processing(self):
            """Mock squat processing"""
            # Simulate different phases
            phases = ['descending', 'bottom', 'ascending', 'top']
            phase = phases[self.frame_count % 4]
            
            # Simulate errors occasionally
            errors = []
            if random.random() < 0.3:  # 30% chance of error
                error_types = [
                    {
                        'type': 'knee_cave',
                        'severity': 3,
                        'message': 'Keep knees aligned over toes',
                        'correction': 'Push knees outward, engage glutes',
                        'injury_risk': 'Knee ligament injury',
                        'phase': phase
                    },
                    {
                        'type': 'shallow_squat',
                        'severity': 2,
                        'message': 'Go deeper - thighs parallel to ground',
                        'correction': 'Lower until thighs are parallel to floor',
                        'injury_risk': 'Reduced effectiveness',
                        'phase': phase
                    }
                ]
                errors = [random.choice(error_types)]
            
            # Simulate repetition detection
            repetition_detected = False
            if phase == 'top' and self.frame_count % 20 == 0:
                self.repetition_count += 1
                repetition_detected = True
            
            return {
                'success': True,
                'exercise': 'squat',
                'phase': phase,
                'errors': errors,
                'feedback': self._generate_feedback(errors),
                'repetition_count': self.repetition_count,
                'repetition_detected': repetition_detected,
                'confidence': 0.9,
                'processing_time_ms': 50,
                'timestamp': time.time(),
                'session_duration': time.time() - self.session_start_time
            }
        
        def _mock_pushup_processing(self):
            """Mock pushup processing"""
            phases = ['descending', 'bottom', 'ascending', 'top']
            phase = phases[self.frame_count % 4]
            
            errors = []
            if random.random() < 0.25:  # 25% chance of error
                error_types = [
                    {
                        'type': 'back_sag',
                        'severity': 4,
                        'message': 'Keep your back straight - engage your core',
                        'correction': 'Tighten your abs and glutes to maintain straight line',
                        'injury_risk': 'Spinal strain, lower back injury',
                        'phase': phase
                    },
                    {
                        'type': 'head_position',
                        'severity': 2,
                        'message': 'Keep your head in neutral position',
                        'correction': 'Look slightly forward, not down',
                        'injury_risk': 'Neck strain',
                        'phase': phase
                    }
                ]
                errors = [random.choice(error_types)]
            
            repetition_detected = False
            if phase == 'top' and self.frame_count % 15 == 0:
                self.repetition_count += 1
                repetition_detected = True
            
            return {
                'success': True,
                'exercise': 'pushup',
                'phase': phase,
                'errors': errors,
                'feedback': self._generate_feedback(errors),
                'repetition_count': self.repetition_count,
                'repetition_detected': repetition_detected,
                'confidence': 0.85,
                'processing_time_ms': 45,
                'timestamp': time.time(),
                'session_duration': time.time() - self.session_start_time
            }
        
        def _mock_generic_processing(self):
            """Mock generic processing"""
            return {
                'success': True,
                'exercise': self.current_exercise or 'unknown',
                'phase': 'start',
                'errors': [],
                'feedback': {
                    'primary_message': 'Great form! Keep it up!',
                    'voice_instruction': 'Perfect technique!',
                    'visual_indicators': ['good']
                },
                'repetition_count': self.repetition_count,
                'repetition_detected': False,
                'confidence': 0.8,
                'processing_time_ms': 40,
                'timestamp': time.time(),
                'session_duration': time.time() - self.session_start_time
            }
        
        def _generate_feedback(self, errors):
            """Generate feedback based on errors"""
            if not errors:
                return {
                    'primary_message': 'Great form! Keep it up!',
                    'voice_instruction': 'Perfect technique!',
                    'visual_indicators': ['good']
                }
            
            error = errors[0]
            severity_colors = {
                1: 'low',
                2: 'medium', 
                3: 'high',
                4: 'critical'
            }
            
            return {
                'primary_message': f"⚠️ {error['message']}",
                'voice_instruction': error['correction'],
                'visual_indicators': [severity_colors.get(error['severity'], 'medium')],
                'injury_warnings': [error['injury_risk']]
            }
        
        def reset_session(self):
            self.repetition_count = 0
            self.session_start_time = time.time()
            self.frame_count = 0
        
        def get_session_stats(self):
            duration = time.time() - self.session_start_time
            fps = self.frame_count / duration if duration > 0 else 0
            
            return {
                'total_frames': self.frame_count,
                'repetition_count': self.repetition_count,
                'session_duration_seconds': duration,
                'current_exercise': self.current_exercise,
                'fps': fps
            }
    
    return MockPoseProcessor()

def run_demo():
    """Run the pose correction demo"""
    print("🎯 Pose Correction App Demo")
    print("=" * 40)
    
    # Initialize processor
    print("Initializing pose processor...")
    processor = create_mock_pose_processor()
    
    # Test different exercises
    exercises = ['squat', 'pushup', 'lunge', 'plank']
    
    for exercise in exercises:
        print(f"\n📊 Testing {exercise} exercise:")
        processor.reset_session()
        processor.set_exercise(exercise)
        
        print(f"Processing 20 frames for {exercise}...")
        
        for i in range(20):
            # Create dummy frame
            frame = f"frame_{i:03d}.jpg"
            
            # Process frame
            result = processor.process_frame(frame)
            
            # Show results every 5 frames
            if i % 5 == 0:
                print(f"  Frame {i+1}: {result['phase']} phase")
                if result['errors']:
                    error = result['errors'][0]
                    print(f"    Error: {error['message']} (severity: {error['severity']})")
                else:
                    print(f"    Status: Good form")
                
                if result['repetition_detected']:
                    print(f"    🎉 Repetition completed! Total: {result['repetition_count']}")
        
        # Show session stats
        stats = processor.get_session_stats()
        print(f"\n  Session Statistics:")
        print(f"    Total frames: {stats['total_frames']}")
        print(f"    Repetitions: {stats['repetition_count']}")
        print(f"    Average FPS: {stats['fps']:.1f}")
        print(f"    Duration: {stats['session_duration_seconds']:.1f}s")
    
    print("\n✅ Demo completed successfully!")
    print("\nKey Features Demonstrated:")
    print("• Real-time pose processing simulation")
    print("• Exercise-specific error detection")
    print("• Phase detection (descending, bottom, ascending, top)")
    print("• Repetition counting")
    print("• Injury prevention feedback")
    print("• Session statistics tracking")
    
    print("\nTo run the full app:")
    print("1. Run: cd frontend && npm run android (or npm run ios)")
    print("2. Grant camera permissions")
    print("3. Select an exercise and start working out!")
    
    print("\nNote: This demo uses mock data. The real app will:")
    print("• Use MediaPipe for actual pose detection")
    print("• Process real camera frames")
    print("• Provide live feedback based on your actual form")

if __name__ == '__main__':
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
