# Pose Correction App - Complete Setup Guide

## 🎯 Project Overview

This is a complete pose correction application for mobile devices that provides real-time feedback for home workout exercises with a focus on injury prevention.

### ✅ What's Included

1. **Complete React Native App** with:
   - Home screen with exercise library
   - Real-time camera integration
   - Exercise-specific screens with feedback overlays
   - Voice guidance system
   - Repetition counting

2. **Python ML Backend** with:
   - MediaPipe pose detection
   - Joint angle calculation
   - Exercise classification (rule-based + ML)
   - Injury prevention error detection
   - Phase detection for all 6 exercises

3. **6 Supported Exercises**:
   - Push-ups (back alignment, head position, hand placement)
   - Squats (knee cave, forward lean, depth, heel lift)
   - Lunges (knee alignment, torso tilt, back leg)
   - Side Lunges (knee tracking, stance width)
   - Planks (hip position, head alignment, core engagement)
   - Chair Dips (shoulder position, range of motion)

4. **Injury Prevention Focus**:
   - Critical error detection (knee cave, back hyperextension)
   - Severity-based feedback (Critical/High/Medium/Low)
   - Real-time warnings for dangerous movements
   - Continuous guidance during exercise

## 🚀 Quick Start (Windows)

### Prerequisites
- Node.js 16+ (https://nodejs.org/)
- Python 3.8+ (https://python.org/)
- Android Studio (for Android development)
- Xcode (for iOS development, macOS only)

### Installation Steps

1. **Run Setup Script**:
   ```cmd
   setup.bat
   ```
   This will:
   - Install all React Native dependencies
   - Set up Python virtual environment
   - Install Python ML libraries
   - Create necessary directories
   - Run initial tests

2. **Test the Demo**:
   ```cmd
   cd backend
   venv\Scripts\activate
   python ..\demo.py
   ```

3. **Run the App**:
   ```cmd
   cd frontend
   npm run android
   ```
   Or for iOS (macOS only):
   ```cmd
   npm run ios
   ```

## 📱 App Features

### Real-time Feedback
- **Text Overlays**: Immediate form corrections
- **Voice Guidance**: Spoken instructions for corrections
- **Visual Indicators**: Color-coded feedback (green=good, red=critical)
- **Phase Detection**: Knows when you're going down/up/holding

### Exercise Library
- **6 Exercises**: Push-ups, Squats, Lunges, Side Lunges, Planks, Chair Dips
- **Difficulty Levels**: Beginner to Intermediate
- **Exercise Info**: Tips, common errors, duration estimates
- **Quick Start**: Random exercise selection

### Session Tracking
- **Repetition Counting**: Automatic rep detection
- **Session Stats**: FPS, duration, exercise type
- **Progress Tracking**: Basic workout history
- **Reset Function**: Start fresh anytime

## 🔧 Technical Details

### Architecture
```
React Native Frontend
    ↓ (Python Bridge)
Python ML Backend
    ├── MediaPipe Pose Detection
    ├── Joint Angle Calculator
    ├── Exercise Classifier
    └── Error Detector
```

### Key Components

1. **PoseDetector**: MediaPipe-based pose detection
2. **JointAngleCalculator**: Computes joint angles and velocities
3. **ExerciseClassifier**: Identifies exercise type (rule-based)
4. **ExerciseErrorDetector**: Detects form errors with injury prevention
5. **PoseProcessor**: Main processing pipeline

### Performance
- **Target FPS**: 30+ FPS on modern devices
- **Latency**: <100ms per frame processing
- **Accuracy**: >90% exercise recognition, >85% error detection
- **App Size**: <50MB additional for ML models

## 🛠️ Development

### File Structure
```
pose-correction-app/
├── frontend/                 # React Native app
│   ├── src/
│   │   ├── components/      # UI components
│   │   ├── screens/         # App screens
│   │   ├── services/        # Camera, voice services
│   │   └── utils/           # Helper functions
│   ├── android/             # Android native code
│   ├── ios/                 # iOS native code
│   └── package.json
├── backend/                 # Python ML models
│   ├── models/             # Pose detection, classification
│   ├── data/               # Training data
│   ├── training/           # Model training scripts
│   └── requirements.txt
├── shared/                  # Shared utilities
├── tests/                  # Unit tests
└── docs/                   # Documentation
```

### Running Tests
```cmd
cd backend
venv\Scripts\activate
python -m pytest tests/ -v
```

### Training Models
```cmd
cd backend
venv\Scripts\activate
python training/train_classifier.py
```

## 🔒 Privacy & Security

- **Local Processing**: All pose data processed on-device
- **No Data Transmission**: No personal data sent to servers
- **Camera Permissions**: Required for pose detection
- **Offline Operation**: Works without internet connection

## 📋 Error Detection Examples

### Critical Errors (Immediate Injury Risk)
- **Knee Cave**: Knees collapsing inward during squats/lunges
- **Back Hyperextension**: Excessive arching during planks
- **Shoulder Impingement**: Poor shoulder position during dips

### High Priority Errors
- **Excessive Forward Lean**: Too much forward lean in squats
- **Rapid Movement**: Jerky, uncontrolled movements
- **Back Sag**: Sagging back during push-ups

### Medium Priority Errors
- **Shallow Depth**: Not going deep enough in squats/lunges
- **Hand Position**: Incorrect hand placement
- **Head Position**: Poor head alignment

## 🎯 Usage Instructions

1. **Launch App**: Open the app and grant camera permissions
2. **Select Exercise**: Choose from the exercise library
3. **Position Yourself**: Stand in front of camera with full body visible
4. **Start Exercise**: Tap the play button to begin
5. **Follow Feedback**: Listen to voice guidance and watch text overlays
6. **Complete Reps**: App will count repetitions automatically
7. **Review Stats**: Check your session statistics

## 🚨 Important Notes

- **Camera Quality**: Better lighting = better pose detection
- **Full Body Visibility**: Ensure entire body is in frame
- **Stable Position**: Hold phone steady for best results
- **Exercise Form**: Focus on proper technique over speed
- **Safety First**: Stop if you feel pain or discomfort

## 🔄 Future Enhancements

- **More Exercises**: Deadlifts, burpees, mountain climbers
- **Progress Tracking**: Workout history and improvement metrics
- **Custom Workouts**: Create personalized exercise routines
- **Social Features**: Share progress with friends
- **Wearable Integration**: Connect with fitness trackers

## 📞 Support

If you encounter issues:
1. Check camera permissions are granted
2. Ensure good lighting conditions
3. Verify full body is visible in camera
4. Try restarting the app
5. Check device compatibility (Android 8+, iOS 12+)

---

**Ready to start your injury-free workout journey! 🏋️‍♀️💪**
