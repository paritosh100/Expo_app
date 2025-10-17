import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Dimensions,
  StatusBar,
  NativeModules,
  Platform,
} from 'react-native';
import { Camera } from 'react-native-camera';
import Tts from 'react-native-tts';
import Icon from 'react-native-vector-icons/MaterialIcons';

const { width, height } = Dimensions.get('window');

// Mock Python bridge for development
const PythonBridge = {
  initialize: () => Promise.resolve({ success: true }),
  processFrame: (frameData) => Promise.resolve({
    success: true,
    exercise: 'squat',
    phase: 'descending',
    errors: [],
    feedback: {
      primary_message: 'Great form!',
      voice_instruction: 'Keep it up!',
      visual_indicators: ['good']
    },
    repetition_count: 0,
    repetition_detected: false,
    confidence: 0.9
  }),
  setExercise: (exercise) => Promise.resolve({ success: true }),
  resetSession: () => Promise.resolve({ success: true })
};

const ExerciseScreen = ({ route, navigation }) => {
  const { exerciseType } = route.params;
  const [isProcessing, setIsProcessing] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [repetitionCount, setRepetitionCount] = useState(0);
  const [sessionStats, setSessionStats] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [currentPhase, setCurrentPhase] = useState('start');
  const [poseProcessor, setPoseProcessor] = useState(null);
  
  const cameraRef = useRef(null);
  const lastFeedbackTime = useRef(0);
  const feedbackCooldown = 2000; // 2 seconds between voice feedback

  useEffect(() => {
    initializePoseProcessor();
    initializeTts();
    
    return () => {
      if (poseProcessor) {
        poseProcessor.reset_session();
      }
    };
  }, []);

  const initializePoseProcessor = async () => {
    try {
      // Initialize Python processor
      const result = await PythonBridge.initialize();
      if (result.success) {
        setPoseProcessor(PythonBridge);
        await PythonBridge.setExercise(exerciseType);
      }
    } catch (error) {
      console.error('Failed to initialize pose processor:', error);
      Alert.alert('Error', 'Failed to initialize pose detection');
    }
  };

  const initializeTts = () => {
    Tts.setDefaultLanguage('en-US');
    Tts.setDefaultRate(0.5);
    Tts.setDefaultPitch(1.0);
  };

  const speakFeedback = (message) => {
    const now = Date.now();
    if (now - lastFeedbackTime.current > feedbackCooldown && message) {
      Tts.speak(message);
      lastFeedbackTime.current = now;
    }
  };

  const handleFrame = async (frameData) => {
    if (!poseProcessor || isProcessing) return;

    setIsProcessing(true);
    try {
      const result = await poseProcessor.processFrame(frameData);
      
      if (result.success) {
        setFeedback(result.feedback);
        setCurrentPhase(result.phase);
        
        if (result.repetition_detected) {
          setRepetitionCount(result.repetition_count);
        }
        
        setSessionStats(result);
        
        // Provide voice feedback
        if (result.feedback.voice_instruction) {
          speakFeedback(result.feedback.voice_instruction);
        }
      } else {
        // Handle no pose detected
        if (result.error === 'No pose detected') {
          setFeedback({
            primary_message: 'Position yourself in front of the camera',
            secondary_messages: ['Make sure your full body is visible'],
            visual_indicators: ['no_pose']
          });
        }
      }
    } catch (error) {
      console.error('Frame processing error:', error);
    } finally {
      setIsProcessing(false);
    }
  };

  const startSession = () => {
    setIsRecording(true);
    if (poseProcessor) {
      poseProcessor.resetSession();
    }
    setRepetitionCount(0);
    setFeedback(null);
  };

  const stopSession = () => {
    setIsRecording(false);
    Tts.stop();
  };

  const getFeedbackStyle = (indicators) => {
    if (!indicators || indicators.length === 0) return styles.feedbackGood;
    
    if (indicators.includes('critical')) return styles.feedbackCritical;
    if (indicators.includes('high')) return styles.feedbackHigh;
    if (indicators.includes('medium')) return styles.feedbackMedium;
    if (indicators.includes('no_pose')) return styles.feedbackNoPose;
    
    return styles.feedbackGood;
  };

  const getPhaseColor = (phase) => {
    const phaseColors = {
      'start': '#4CAF50',
      'descending': '#FF9800',
      'bottom': '#F44336',
      'ascending': '#2196F3',
      'top': '#4CAF50',
      'hold': '#9C27B0'
    };
    return phaseColors[phase] || '#4CAF50';
  };

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#000" />
      
      {/* Camera View */}
      <Camera
        ref={cameraRef}
        style={styles.camera}
        onFrame={isRecording ? handleFrame : null}
        captureAudio={false}
        type="back"
        flashMode="off"
        focusMode="continuous"
        zoom={0}
        aspect="fill"
      />
      
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity
          style={styles.backButton}
          onPress={() => navigation.goBack()}
        >
          <Icon name="arrow-back" size={24} color="white" />
        </TouchableOpacity>
        
        <Text style={styles.headerTitle}>
          {exerciseType.charAt(0).toUpperCase() + exerciseType.slice(1).replace('_', ' ')}
        </Text>
        
        <TouchableOpacity
          style={styles.infoButton}
          onPress={() => Alert.alert('Exercise Info', 'Get exercise instructions here')}
        >
          <Icon name="info" size={24} color="white" />
        </TouchableOpacity>
      </View>
      
      {/* Phase Indicator */}
      <View style={styles.phaseContainer}>
        <View style={[styles.phaseIndicator, { backgroundColor: getPhaseColor(currentPhase) }]}>
          <Text style={styles.phaseText}>{currentPhase.toUpperCase()}</Text>
        </View>
      </View>
      
      {/* Feedback Overlay */}
      {feedback && (
        <View style={[styles.feedbackOverlay, getFeedbackStyle(feedback.visual_indicators)]}>
          <Text style={styles.primaryMessage}>{feedback.primary_message}</Text>
          
          {feedback.secondary_messages && feedback.secondary_messages.length > 0 && (
            <View style={styles.secondaryMessages}>
              {feedback.secondary_messages.map((message, index) => (
                <Text key={index} style={styles.secondaryMessage}>• {message}</Text>
              ))}
            </View>
          )}
          
          {feedback.injury_warnings && feedback.injury_warnings.length > 0 && (
            <View style={styles.injuryWarning}>
              <Icon name="warning" size={16} color="#FF5722" />
              <Text style={styles.injuryText}>{feedback.injury_warnings[0]}</Text>
            </View>
          )}
        </View>
      )}
      
      {/* Repetition Counter */}
      <View style={styles.repCounter}>
        <Text style={styles.repLabel}>REPS</Text>
        <Text style={styles.repNumber}>{repetitionCount}</Text>
      </View>
      
      {/* Session Stats */}
      {sessionStats && (
        <View style={styles.statsContainer}>
          <Text style={styles.statsText}>
            FPS: {Math.round(sessionStats.fps || 0)}
          </Text>
          <Text style={styles.statsText}>
            Time: {Math.round(sessionStats.session_duration_seconds || 0)}s
          </Text>
        </View>
      )}
      
      {/* Control Buttons */}
      <View style={styles.controlsContainer}>
        <TouchableOpacity
          style={[styles.controlButton, isRecording ? styles.stopButton : styles.startButton]}
          onPress={isRecording ? stopSession : startSession}
        >
          <Icon 
            name={isRecording ? "stop" : "play-arrow"} 
            size={32} 
            color="white" 
          />
        </TouchableOpacity>
        
        <TouchableOpacity
          style={styles.controlButton}
          onPress={() => {
            if (poseProcessor) {
              poseProcessor.resetSession();
              setRepetitionCount(0);
              setFeedback(null);
            }
          }}
        >
          <Icon name="refresh" size={24} color="white" />
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  camera: {
    flex: 1,
  },
  header: {
    position: 'absolute',
    top: 50,
    left: 0,
    right: 0,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    zIndex: 10,
  },
  backButton: {
    padding: 10,
    backgroundColor: 'rgba(0,0,0,0.5)',
    borderRadius: 25,
  },
  headerTitle: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    backgroundColor: 'rgba(0,0,0,0.5)',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 15,
  },
  infoButton: {
    padding: 10,
    backgroundColor: 'rgba(0,0,0,0.5)',
    borderRadius: 25,
  },
  phaseContainer: {
    position: 'absolute',
    top: 120,
    left: 20,
    zIndex: 10,
  },
  phaseIndicator: {
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#4CAF50',
  },
  phaseText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  feedbackOverlay: {
    position: 'absolute',
    top: height * 0.3,
    left: 20,
    right: 20,
    padding: 15,
    borderRadius: 10,
    zIndex: 10,
  },
  feedbackGood: {
    backgroundColor: 'rgba(76, 175, 80, 0.9)',
  },
  feedbackMedium: {
    backgroundColor: 'rgba(255, 152, 0, 0.9)',
  },
  feedbackHigh: {
    backgroundColor: 'rgba(255, 87, 34, 0.9)',
  },
  feedbackCritical: {
    backgroundColor: 'rgba(244, 67, 54, 0.9)',
  },
  feedbackNoPose: {
    backgroundColor: 'rgba(96, 125, 139, 0.9)',
  },
  primaryMessage: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 5,
  },
  secondaryMessages: {
    marginTop: 5,
  },
  secondaryMessage: {
    color: 'white',
    fontSize: 14,
    marginBottom: 2,
  },
  injuryWarning: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 8,
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    padding: 8,
    borderRadius: 5,
  },
  injuryText: {
    color: 'white',
    fontSize: 12,
    marginLeft: 5,
    fontWeight: 'bold',
  },
  repCounter: {
    position: 'absolute',
    bottom: 150,
    right: 20,
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 20,
    borderRadius: 50,
    alignItems: 'center',
    zIndex: 10,
  },
  repLabel: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  repNumber: {
    color: 'white',
    fontSize: 32,
    fontWeight: 'bold',
    marginTop: 5,
  },
  statsContainer: {
    position: 'absolute',
    bottom: 150,
    left: 20,
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 10,
    borderRadius: 10,
    zIndex: 10,
  },
  statsText: {
    color: 'white',
    fontSize: 12,
    marginBottom: 2,
  },
  controlsContainer: {
    position: 'absolute',
    bottom: 50,
    left: 0,
    right: 0,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 10,
  },
  controlButton: {
    marginHorizontal: 20,
    padding: 15,
    borderRadius: 35,
    backgroundColor: 'rgba(0,0,0,0.7)',
  },
  startButton: {
    backgroundColor: 'rgba(76, 175, 80, 0.8)',
  },
  stopButton: {
    backgroundColor: 'rgba(244, 67, 54, 0.8)',
  },
});

export default ExerciseScreen;