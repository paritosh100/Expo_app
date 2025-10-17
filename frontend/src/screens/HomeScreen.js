import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Image,
  Alert,
  StatusBar,
  Dimensions,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { request, PERMISSIONS, RESULTS } from 'react-native-permissions';

const { width, height } = Dimensions.get('window');

const HomeScreen = ({ navigation }) => {
  const [permissionsGranted, setPermissionsGranted] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    requestPermissions();
  }, []);

  const requestPermissions = async () => {
    try {
      // Request camera permission
      const cameraResult = await request(PERMISSIONS.ANDROID.CAMERA);
      
      if (cameraResult === RESULTS.GRANTED) {
        setPermissionsGranted(true);
      } else {
        Alert.alert(
          'Camera Permission Required',
          'This app needs camera access to analyze your exercise form. Please grant permission in settings.',
          [
            { text: 'Cancel', style: 'cancel' },
            { text: 'Open Settings', onPress: () => {} }
          ]
        );
      }
    } catch (error) {
      console.error('Permission request error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const navigateToLibrary = () => {
    if (permissionsGranted) {
      navigation.navigate('ExerciseLibrary');
    } else {
      Alert.alert(
        'Permission Required',
        'Please grant camera permission to use the app.'
      );
    }
  };

  const showAppInfo = () => {
    Alert.alert(
      'Pose Correction App',
      'This app uses AI to analyze your exercise form and provide real-time feedback to prevent injuries and improve your technique.\n\nFeatures:\n• Real-time pose detection\n• Injury prevention focus\n• 6 supported exercises\n• Offline operation\n• Voice guidance',
      [{ text: 'OK' }]
    );
  };

  if (isLoading) {
    return (
      <View style={styles.loadingContainer}>
        <StatusBar barStyle="light-content" backgroundColor="#4CAF50" />
        <Icon name="fitness-center" size={60} color="white" />
        <Text style={styles.loadingText}>Loading...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#4CAF50" />
      
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity
          style={styles.infoButton}
          onPress={showAppInfo}
        >
          <Icon name="info" size={24} color="white" />
        </TouchableOpacity>
        
        <Text style={styles.headerTitle}>Pose Correction</Text>
        
        <View style={styles.headerSpacer} />
      </View>
      
      {/* Main Content */}
      <View style={styles.content}>
        {/* Hero Section */}
        <View style={styles.heroSection}>
          <View style={styles.iconContainer}>
            <Icon name="fitness-center" size={80} color="#4CAF50" />
          </View>
          
          <Text style={styles.heroTitle}>Perfect Your Form</Text>
          <Text style={styles.heroSubtitle}>
            Get real-time feedback on your exercise technique to prevent injuries and maximize results
          </Text>
        </View>
        
        {/* Features */}
        <View style={styles.featuresContainer}>
          <View style={styles.featureItem}>
            <Icon name="security" size={24} color="#4CAF50" />
            <Text style={styles.featureText}>Injury Prevention</Text>
          </View>
          
          <View style={styles.featureItem}>
            <Icon name="offline-bolt" size={24} color="#4CAF50" />
            <Text style={styles.featureText}>Offline Operation</Text>
          </View>
          
          <View style={styles.featureItem}>
            <Icon name="record-voice-over" size={24} color="#4CAF50" />
            <Text style={styles.featureText}>Voice Guidance</Text>
          </View>
          
          <View style={styles.featureItem}>
            <Icon name="visibility" size={24} color="#4CAF50" />
            <Text style={styles.featureText}>Real-time Analysis</Text>
          </View>
        </View>
        
        {/* Supported Exercises */}
        <View style={styles.exercisesContainer}>
          <Text style={styles.sectionTitle}>Supported Exercises</Text>
          
          <View style={styles.exerciseGrid}>
            {[
              { name: 'Push-ups', icon: 'fitness-center', color: '#4CAF50' },
              { name: 'Squats', icon: 'accessibility', color: '#2196F3' },
              { name: 'Lunges', icon: 'directions-walk', color: '#FF9800' },
              { name: 'Side Lunges', icon: 'open-with', color: '#9C27B0' },
              { name: 'Plank', icon: 'horizontal-rule', color: '#795548' },
              { name: 'Chair Dips', icon: 'chair', color: '#607D8B' },
            ].map((exercise, index) => (
              <View key={index} style={styles.exerciseItem}>
                <View style={[styles.exerciseIcon, { backgroundColor: exercise.color }]}>
                  <Icon name={exercise.icon} size={20} color="white" />
                </View>
                <Text style={styles.exerciseName}>{exercise.name}</Text>
              </View>
            ))}
          </View>
        </View>
        
        {/* Permission Status */}
        <View style={styles.permissionContainer}>
          <Icon 
            name={permissionsGranted ? "check-circle" : "error"} 
            size={20} 
            color={permissionsGranted ? "#4CAF50" : "#F44336"} 
          />
          <Text style={[
            styles.permissionText, 
            { color: permissionsGranted ? "#4CAF50" : "#F44336" }
          ]}>
            {permissionsGranted ? "Camera permission granted" : "Camera permission required"}
          </Text>
        </View>
      </View>
      
      {/* Action Buttons */}
      <View style={styles.actionContainer}>
        <TouchableOpacity
          style={[
            styles.primaryButton,
            !permissionsGranted && styles.disabledButton
          ]}
          onPress={navigateToLibrary}
          disabled={!permissionsGranted}
        >
          <Icon name="play-arrow" size={24} color="white" />
          <Text style={styles.primaryButtonText}>Start Workout</Text>
        </TouchableOpacity>
        
        <TouchableOpacity
          style={styles.secondaryButton}
          onPress={() => navigation.navigate('ExerciseLibrary')}
        >
          <Icon name="library-books" size={20} color="#4CAF50" />
          <Text style={styles.secondaryButtonText}>Exercise Library</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  loadingContainer: {
    flex: 1,
    backgroundColor: '#4CAF50',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: 'white',
    fontSize: 18,
    marginTop: 20,
  },
  header: {
    backgroundColor: '#4CAF50',
    paddingTop: 50,
    paddingBottom: 20,
    paddingHorizontal: 20,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  infoButton: {
    padding: 8,
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: 'white',
  },
  headerSpacer: {
    width: 40,
  },
  content: {
    flex: 1,
    paddingHorizontal: 20,
  },
  heroSection: {
    alignItems: 'center',
    paddingVertical: 40,
  },
  iconContainer: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: 'white',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 4,
    },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 8,
  },
  heroTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 10,
    textAlign: 'center',
  },
  heroSubtitle: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
    lineHeight: 24,
    paddingHorizontal: 20,
  },
  featuresContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
    marginBottom: 30,
  },
  featureItem: {
    width: '48%',
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 15,
    borderRadius: 10,
    marginBottom: 10,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3,
    elevation: 3,
  },
  featureText: {
    marginLeft: 10,
    fontSize: 14,
    fontWeight: '500',
    color: '#333',
  },
  exercisesContainer: {
    marginBottom: 30,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 15,
  },
  exerciseGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  exerciseItem: {
    width: '30%',
    alignItems: 'center',
    marginBottom: 15,
  },
  exerciseIcon: {
    width: 50,
    height: 50,
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  exerciseName: {
    fontSize: 12,
    textAlign: 'center',
    color: '#666',
    fontWeight: '500',
  },
  permissionContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 20,
  },
  permissionText: {
    marginLeft: 8,
    fontSize: 14,
    fontWeight: '500',
  },
  actionContainer: {
    paddingHorizontal: 20,
    paddingBottom: 30,
  },
  primaryButton: {
    backgroundColor: '#4CAF50',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 15,
    borderRadius: 25,
    marginBottom: 15,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 4,
    },
    shadowOpacity: 0.2,
    shadowRadius: 8,
    elevation: 8,
  },
  disabledButton: {
    backgroundColor: '#ccc',
  },
  primaryButtonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginLeft: 8,
  },
  secondaryButton: {
    backgroundColor: 'white',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 15,
    borderRadius: 25,
    borderWidth: 2,
    borderColor: '#4CAF50',
  },
  secondaryButtonText: {
    color: '#4CAF50',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 8,
  },
});

export default HomeScreen;
