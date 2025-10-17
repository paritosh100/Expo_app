"""
Simple Model Training Script
Creates a basic exercise classifier using synthetic data
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.models.exercise_classifier import ExerciseClassifier
from backend.models.joint_angle_calculator import JointAngleCalculator

def generate_synthetic_data(n_samples=1000):
    """
    Generate synthetic training data for exercise classification
    
    Args:
        n_samples: Number of samples to generate
        
    Returns:
        Tuple of (features, labels)
    """
    features = []
    labels = []
    
    exercises = ['pushup', 'squat', 'lunge', 'side_lunge', 'plank', 'chair_dip']
    angle_calculator = JointAngleCalculator()
    
    for exercise in exercises:
        for i in range(n_samples // len(exercises)):
            # Generate synthetic keypoints based on exercise type
            keypoints = generate_exercise_keypoints(exercise)
            
            # Calculate angles
            angles = angle_calculator.calculate_all_angles(keypoints)
            
            # Extract features
            feature_vector = extract_features_from_angles(angles)
            features.append(feature_vector)
            labels.append(exercise)
    
    return np.array(features), np.array(labels)

def generate_exercise_keypoints(exercise):
    """Generate synthetic keypoints for a specific exercise"""
    keypoints = np.random.rand(33 * 3) * 0.1 + 0.4  # Base positions
    
    if exercise == 'pushup':
        # Horizontal alignment
        keypoints[11*3+1] = 0.3  # Left shoulder Y
        keypoints[12*3+1] = 0.3  # Right shoulder Y
        keypoints[23*3+1] = 0.35  # Left hip Y
        keypoints[24*3+1] = 0.35  # Right hip Y
        keypoints[27*3+1] = 0.4   # Left ankle Y
        keypoints[28*3+1] = 0.4   # Right ankle Y
        
        # Bent elbows
        keypoints[13*3+1] = 0.35  # Left elbow Y
        keypoints[14*3+1] = 0.35  # Right elbow Y
        
    elif exercise == 'squat':
        # Vertical alignment
        keypoints[11*3+1] = 0.2  # Left shoulder Y
        keypoints[12*3+1] = 0.2  # Right shoulder Y
        keypoints[23*3+1] = 0.4  # Left hip Y
        keypoints[24*3+1] = 0.4  # Right hip Y
        keypoints[25*3+1] = 0.6  # Left knee Y
        keypoints[26*3+1] = 0.6  # Right knee Y
        keypoints[27*3+1] = 0.8  # Left ankle Y
        keypoints[28*3+1] = 0.8  # Right ankle Y
        
    elif exercise == 'lunge':
        # Asymmetric knee positions
        keypoints[25*3+1] = 0.5  # Left knee Y (bent)
        keypoints[26*3+1] = 0.7  # Right knee Y (straight)
        
    elif exercise == 'side_lunge':
        # Wide stance
        keypoints[25*3] = 0.3    # Left knee X
        keypoints[26*3] = 0.7    # Right knee X
        keypoints[25*3+1] = 0.6  # Left knee Y (bent)
        keypoints[26*3+1] = 0.7  # Right knee Y (straight)
        
    elif exercise == 'plank':
        # Very horizontal alignment
        keypoints[11*3+1] = 0.3  # Left shoulder Y
        keypoints[12*3+1] = 0.3  # Right shoulder Y
        keypoints[23*3+1] = 0.3  # Left hip Y
        keypoints[24*3+1] = 0.3  # Right hip Y
        keypoints[27*3+1] = 0.3  # Left ankle Y
        keypoints[28*3+1] = 0.3  # Right ankle Y
        
        # Extended arms
        keypoints[13*3+1] = 0.3  # Left elbow Y
        keypoints[14*3+1] = 0.3  # Right elbow Y
        
    elif exercise == 'chair_dip':
        # Seated position
        keypoints[11*3+1] = 0.2  # Left shoulder Y
        keypoints[12*3+1] = 0.2  # Right shoulder Y
        keypoints[23*3+1] = 0.4  # Left hip Y (below shoulders)
        keypoints[24*3+1] = 0.4  # Right hip Y (below shoulders)
        
        # Bent elbows
        keypoints[13*3+1] = 0.3  # Left elbow Y
        keypoints[14*3+1] = 0.3  # Right elbow Y
    
    return keypoints

def extract_features_from_angles(angles):
    """Extract features from joint angles"""
    feature_vector = []
    
    # Key angles for classification
    key_angles = ['left_elbow', 'right_elbow', 'left_knee', 'right_knee', 
                  'left_hip', 'right_hip', 'left_shoulder', 'right_shoulder']
    
    for angle_name in key_angles:
        if angle_name in angles:
            feature_vector.append(angles[angle_name])
        else:
            feature_vector.append(180)  # Default angle
    
    # Add symmetry features
    if 'left_elbow' in angles and 'right_elbow' in angles:
        feature_vector.append(abs(angles['left_elbow'] - angles['right_elbow']))
    else:
        feature_vector.append(0)
    
    if 'left_knee' in angles and 'right_knee' in angles:
        feature_vector.append(abs(angles['left_knee'] - angles['right_knee']))
    else:
        feature_vector.append(0)
    
    return feature_vector

def train_model():
    """Train the exercise classification model"""
    print("Generating synthetic training data...")
    X, y = generate_synthetic_data(n_samples=1200)
    
    print(f"Generated {len(X)} samples with {X.shape[1]} features")
    print(f"Classes: {np.unique(y)}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    # Train model
    print("Training Random Forest classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight='balanced'
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate model
    print("Evaluating model...")
    y_pred = model.predict(X_test)
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Save model
    model_path = os.path.join('backend', 'models', 'exercise_classifier.pkl')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    model_data = {
        'model': model,
        'scaler': None,  # No scaling needed for this simple model
        'feature_names': ['left_elbow', 'right_elbow', 'left_knee', 'right_knee',
                         'left_hip', 'right_hip', 'left_shoulder', 'right_shoulder',
                         'elbow_symmetry', 'knee_symmetry']
    }
    
    joblib.dump(model_data, model_path)
    print(f"\nModel saved to: {model_path}")
    
    # Test the saved model
    print("\nTesting saved model...")
    classifier = ExerciseClassifier(model_path)
    
    # Generate test sequence
    test_sequence = [generate_exercise_keypoints('squat') for _ in range(3)]
    result = classifier.predict_exercise(test_sequence)
    
    print(f"Test prediction: {result}")
    
    return model

def create_dummy_model():
    """Create a dummy model for testing"""
    print("Creating dummy model for testing...")
    
    # Create a simple rule-based model file
    model_path = os.path.join('backend', 'models', 'exercise_classifier.pkl')
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    
    # Create dummy model data
    model_data = {
        'model': None,  # Will use rule-based classification
        'scaler': None,
        'feature_names': []
    }
    
    joblib.dump(model_data, model_path)
    print(f"Dummy model saved to: {model_path}")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Train exercise classification model')
    parser.add_argument('--dummy', action='store_true', 
                       help='Create dummy model instead of training')
    
    args = parser.parse_args()
    
    if args.dummy:
        create_dummy_model()
    else:
        train_model()
