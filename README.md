# Pose Correction App

A real-time pose correction application for mobile devices that provides injury prevention feedback for home workout exercises.

## Features

- **Real-time pose detection** using MediaPipe
- **6 supported exercises**: Push-ups, Squats, Lunges, Side Lunges, Planks, Chair Dips
- **Injury prevention focus** with critical error detection
- **Phase detection** for better form analysis
- **Continuous feedback** with text overlays and voice guidance
- **Offline operation** - all processing on-device
- **Cross-platform** - iOS and Android support

## Quick Start

### Prerequisites

- Node.js 16+ 
- Python 3.8+
- React Native CLI
- Android Studio (for Android)
- Xcode (for iOS)

### Installation

1. **Clone and setup**:
```bash
git clone <repository>
cd pose-correction-app
```

2. **Install React Native dependencies**:
```bash
npm install
cd ios && pod install && cd ..  # For iOS
```

3. **Setup Python environment**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **Run the app**:
```bash
# Android
npm run android

# iOS
npm run ios
```

## Project Structure

```
pose-correction-app/
├── frontend/                 # React Native app
│   ├── src/
│   │   ├── components/       # UI components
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

## Supported Exercises

1. **Push-ups**: Detects back sag, head position, hand alignment
2. **Squats**: Detects knee cave, forward lean, depth, heel lift
3. **Lunges**: Detects knee alignment, torso tilt, back leg position
4. **Side Lunges**: Detects knee tracking, stance width
5. **Planks**: Detects hip position, head alignment, core engagement
6. **Chair Dips**: Detects shoulder position, range of motion

## Error Detection

The app focuses on **injury prevention** with severity levels:
- **Critical**: Immediate injury risk (knee cave, back hyperextension)
- **High**: High injury risk (excessive forward lean, rapid movement)
- **Medium**: Form issues that reduce effectiveness
- **Low**: Minor adjustments for better performance

## Development

### Running Tests
```bash
cd backend
python -m pytest tests/
```

### Building for Production
```bash
# Android
npm run build-android

# iOS
npm run build-ios
```

## Privacy

- All pose data processed locally on device
- No personal data transmitted to servers
- Optional anonymized analytics (future feature)

## License

MIT License - see LICENSE file for details
