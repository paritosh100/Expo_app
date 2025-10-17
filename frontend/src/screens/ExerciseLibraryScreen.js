import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  FlatList,
  Alert,
  StatusBar,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';

const ExerciseLibraryScreen = ({ navigation }) => {
  const [exercises, setExercises] = useState([
    {
      id: 'pushup',
      name: 'Push-ups',
      description: 'Upper body strength exercise',
      difficulty: 'Beginner',
      duration: '30 seconds',
      icon: 'fitness-center',
      color: '#4CAF50',
      tips: [
        'Keep your back straight',
        'Engage your core',
        'Control the movement',
        'Breathe properly'
      ],
      commonErrors: [
        'Back sagging',
        'Head dropping',
        'Hands too wide/narrow',
        'Incomplete range of motion'
      ]
    },
    {
      id: 'squat',
      name: 'Squats',
      description: 'Lower body strength exercise',
      difficulty: 'Beginner',
      duration: '45 seconds',
      icon: 'accessibility',
      color: '#2196F3',
      tips: [
        'Keep knees over toes',
        'Engage glutes',
        'Maintain upright posture',
        'Go to parallel depth'
      ],
      commonErrors: [
        'Knee cave',
        'Excessive forward lean',
        'Shallow depth',
        'Heel lifting'
      ]
    },
    {
      id: 'lunge',
      name: 'Lunges',
      description: 'Single leg strength exercise',
      difficulty: 'Intermediate',
      duration: '60 seconds',
      icon: 'directions-walk',
      color: '#FF9800',
      tips: [
        'Step back far enough',
        'Keep front knee over ankle',
        'Maintain upright torso',
        'Control the movement'
      ],
      commonErrors: [
        'Knee over toe',
        'Torso tilting',
        'Back leg position',
        'Insufficient depth'
      ]
    },
    {
      id: 'side_lunge',
      name: 'Side Lunges',
      description: 'Lateral strength exercise',
      difficulty: 'Intermediate',
      duration: '60 seconds',
      icon: 'open-with',
      color: '#9C27B0',
      tips: [
        'Wide stance',
        'Track knee over ankle',
        'Push hips back',
        'Maintain balance'
      ],
      commonErrors: [
        'Knee alignment',
        'Narrow stance',
        'Loss of balance',
        'Insufficient depth'
      ]
    },
    {
      id: 'plank',
      name: 'Plank',
      description: 'Core stability exercise',
      difficulty: 'Beginner',
      duration: '30 seconds',
      icon: 'horizontal-rule',
      color: '#795548',
      tips: [
        'Engage core continuously',
        'Maintain straight line',
        'Breathe normally',
        'Keep hips level'
      ],
      commonErrors: [
        'Hips too high/low',
        'Head position',
        'Core disengagement',
        'Breath holding'
      ]
    },
    {
      id: 'chair_dip',
      name: 'Chair Dips',
      description: 'Tricep strength exercise',
      difficulty: 'Intermediate',
      duration: '45 seconds',
      icon: 'chair',
      color: '#607D8B',
      tips: [
        'Keep shoulders down',
        'Control the movement',
        'Full range of motion',
        'Engage core'
      ],
      commonErrors: [
        'Shoulder shrugging',
        'Shallow depth',
        'Excessive lean',
        'Rapid movement'
      ]
    }
  ]);

  const getDifficultyColor = (difficulty) => {
    const colors = {
      'Beginner': '#4CAF50',
      'Intermediate': '#FF9800',
      'Advanced': '#F44336'
    };
    return colors[difficulty] || '#4CAF50';
  };

  const startExercise = (exercise) => {
    navigation.navigate('Exercise', { exerciseType: exercise.id });
  };

  const showExerciseInfo = (exercise) => {
    Alert.alert(
      exercise.name,
      `${exercise.description}\n\nDifficulty: ${exercise.difficulty}\nDuration: ${exercise.duration}\n\nTips:\n${exercise.tips.map(tip => `• ${tip}`).join('\n')}\n\nCommon Errors:\n${exercise.commonErrors.map(error => `• ${error}`).join('\n')}`,
      [
        { text: 'Cancel', style: 'cancel' },
        { text: 'Start Exercise', onPress: () => startExercise(exercise) }
      ]
    );
  };

  const renderExerciseItem = ({ item }) => (
    <TouchableOpacity
      style={[styles.exerciseCard, { borderLeftColor: item.color }]}
      onPress={() => startExercise(item)}
      onLongPress={() => showExerciseInfo(item)}
    >
      <View style={styles.exerciseHeader}>
        <View style={[styles.iconContainer, { backgroundColor: item.color }]}>
          <Icon name={item.icon} size={24} color="white" />
        </View>
        
        <View style={styles.exerciseInfo}>
          <Text style={styles.exerciseName}>{item.name}</Text>
          <Text style={styles.exerciseDescription}>{item.description}</Text>
        </View>
        
        <View style={styles.exerciseMeta}>
          <View style={[styles.difficultyBadge, { backgroundColor: getDifficultyColor(item.difficulty) }]}>
            <Text style={styles.difficultyText}>{item.difficulty}</Text>
          </View>
          <Text style={styles.durationText}>{item.duration}</Text>
        </View>
      </View>
      
      <View style={styles.exerciseFooter}>
        <TouchableOpacity
          style={styles.infoButton}
          onPress={() => showExerciseInfo(item)}
        >
          <Icon name="info" size={16} color="#666" />
          <Text style={styles.infoButtonText}>Info</Text>
        </TouchableOpacity>
        
        <TouchableOpacity
          style={[styles.startButton, { backgroundColor: item.color }]}
          onPress={() => startExercise(item)}
        >
          <Icon name="play-arrow" size={16} color="white" />
          <Text style={styles.startButtonText}>Start</Text>
        </TouchableOpacity>
      </View>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <StatusBar barStyle="dark-content" backgroundColor="#f5f5f5" />
      
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Exercise Library</Text>
        <Text style={styles.headerSubtitle}>Choose an exercise to start your workout</Text>
      </View>
      
      {/* Exercise List */}
      <FlatList
        data={exercises}
        renderItem={renderExerciseItem}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.listContainer}
        showsVerticalScrollIndicator={false}
      />
      
      {/* Quick Start Button */}
      <View style={styles.quickStartContainer}>
        <TouchableOpacity
          style={styles.quickStartButton}
          onPress={() => {
            Alert.alert(
              'Quick Start',
              'Choose a random exercise to start your workout',
              [
                { text: 'Cancel', style: 'cancel' },
                { 
                  text: 'Start Random', 
                  onPress: () => {
                    const randomExercise = exercises[Math.floor(Math.random() * exercises.length)];
                    startExercise(randomExercise);
                  }
                }
              ]
            );
          }}
        >
          <Icon name="shuffle" size={20} color="white" />
          <Text style={styles.quickStartText}>Quick Start</Text>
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
  header: {
    backgroundColor: 'white',
    paddingTop: 50,
    paddingBottom: 20,
    paddingHorizontal: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 5,
  },
  headerSubtitle: {
    fontSize: 16,
    color: '#666',
  },
  listContainer: {
    padding: 20,
  },
  exerciseCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    marginBottom: 15,
    padding: 20,
    borderLeftWidth: 4,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3.84,
    elevation: 5,
  },
  exerciseHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 15,
  },
  iconContainer: {
    width: 50,
    height: 50,
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 15,
  },
  exerciseInfo: {
    flex: 1,
  },
  exerciseName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 5,
  },
  exerciseDescription: {
    fontSize: 14,
    color: '#666',
  },
  exerciseMeta: {
    alignItems: 'flex-end',
  },
  difficultyBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    marginBottom: 5,
  },
  difficultyText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  durationText: {
    fontSize: 12,
    color: '#666',
  },
  exerciseFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  infoButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#f0f0f0',
  },
  infoButtonText: {
    marginLeft: 5,
    fontSize: 14,
    color: '#666',
  },
  startButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 25,
  },
  startButtonText: {
    marginLeft: 5,
    fontSize: 14,
    fontWeight: 'bold',
    color: 'white',
  },
  quickStartContainer: {
    padding: 20,
    backgroundColor: 'white',
    borderTopWidth: 1,
    borderTopColor: '#e0e0e0',
  },
  quickStartButton: {
    backgroundColor: '#333',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 15,
    borderRadius: 25,
  },
  quickStartText: {
    marginLeft: 8,
    fontSize: 16,
    fontWeight: 'bold',
    color: 'white',
  },
});

export default ExerciseLibraryScreen;
