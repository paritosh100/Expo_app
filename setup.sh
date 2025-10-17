#!/bin/bash

# Pose Correction App Setup Script
# This script sets up the complete development environment

set -e  # Exit on any error

echo "🚀 Setting up Pose Correction App..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Node.js is installed
check_node() {
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 16+ from https://nodejs.org/"
        exit 1
    fi
    
    NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -lt 16 ]; then
        print_error "Node.js version 16+ is required. Current version: $(node -v)"
        exit 1
    fi
    
    print_status "Node.js version: $(node -v)"
}

# Check if Python is installed
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.8+ from https://python.org/"
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    print_status "Python version: $PYTHON_VERSION"
}

# Check if React Native CLI is installed
check_react_native() {
    if ! command -v react-native &> /dev/null; then
        print_warning "React Native CLI not found. Installing..."
        npm install -g react-native-cli
    fi
    
    print_status "React Native CLI version: $(react-native --version)"
}

# Install React Native dependencies
install_react_native_deps() {
    print_status "Installing React Native dependencies..."
    cd frontend
    
    if [ ! -f "package.json" ]; then
        print_error "package.json not found in frontend directory"
        exit 1
    fi
    
    npm install
    
    # Install iOS dependencies if on macOS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        print_status "Installing iOS dependencies..."
        cd ios
        pod install
        cd ..
    fi
    
    cd ..
    print_status "React Native dependencies installed successfully"
}

# Setup Python environment
setup_python_env() {
    print_status "Setting up Python environment..."
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install requirements
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    
    cd ..
    print_status "Python environment setup complete"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p frontend/src/components
    mkdir -p frontend/src/screens
    mkdir -p frontend/src/services
    mkdir -p frontend/src/utils
    mkdir -p backend/models
    mkdir -p backend/data
    mkdir -p backend/training
    mkdir -p tests
    mkdir -p docs
    
    print_status "Directories created successfully"
}

# Setup Android development environment
setup_android() {
    if [[ "$OSTYPE" == "linux-gnu"* ]] || [[ "$OSTYPE" == "darwin"* ]]; then
        print_status "Setting up Android development environment..."
        
        # Check if Android SDK is installed
        if [ -z "$ANDROID_HOME" ]; then
            print_warning "ANDROID_HOME not set. Please install Android Studio and set ANDROID_HOME"
            print_warning "You can continue without Android setup for now"
        else
            print_status "Android SDK found at: $ANDROID_HOME"
        fi
    fi
}

# Setup iOS development environment
setup_ios() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        print_status "Setting up iOS development environment..."
        
        # Check if Xcode is installed
        if ! command -v xcodebuild &> /dev/null; then
            print_warning "Xcode not found. Please install Xcode from App Store"
        else
            print_status "Xcode version: $(xcodebuild -version | head -n1)"
        fi
    else
        print_warning "iOS development requires macOS"
    fi
}

# Create configuration files
create_config_files() {
    print_status "Creating configuration files..."
    
    # Create .env file
    cat > .env << EOF
# Pose Correction App Configuration
REACT_NATIVE_PYTHON_BRIDGE=true
CAMERA_PERMISSION_REQUIRED=true
VOICE_FEEDBACK_ENABLED=true
OFFLINE_MODE=true
DEBUG_MODE=false
EOF
    
    # Create .gitignore
    cat > .gitignore << EOF
# Dependencies
node_modules/
frontend/node_modules/
backend/venv/
backend/__pycache__/

# Build outputs
frontend/android/app/build/
frontend/ios/build/
frontend/android/.gradle/

# IDE files
.vscode/
.idea/
*.swp
*.swo

# OS files
.DS_Store
Thumbs.db

# Logs
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Environment variables
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# Python
*.pyc
*.pyo
*.pyd
__pycache__/
*.so
.Python
env/
venv/
ENV/

# React Native
.expo/
.expo-shared/

# Temporary files
*.tmp
*.temp
EOF
    
    print_status "Configuration files created"
}

# Run tests
run_tests() {
    print_status "Running tests..."
    
    # Python tests
    cd backend
    source venv/bin/activate
    python -m pytest tests/ -v || print_warning "Some Python tests failed"
    cd ..
    
    # React Native tests
    cd frontend
    npm test -- --watchAll=false || print_warning "Some React Native tests failed"
    cd ..
    
    print_status "Tests completed"
}

# Main setup function
main() {
    echo "🎯 Pose Correction App Setup"
    echo "=============================="
    
    # Check prerequisites
    check_node
    check_python
    check_react_native
    
    # Setup environment
    create_directories
    create_config_files
    install_react_native_deps
    setup_python_env
    
    # Platform-specific setup
    setup_android
    setup_ios
    
    # Run tests
    run_tests
    
    echo ""
    echo "✅ Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Connect your Android/iOS device or start an emulator"
    echo "2. Run: cd frontend && npm run android (or npm run ios)"
    echo "3. Grant camera permissions when prompted"
    echo "4. Start exercising!"
    echo ""
    echo "For development:"
    echo "- Frontend: cd frontend && npm start"
    echo "- Backend: cd backend && source venv/bin/activate && python main_processor.py"
    echo ""
}

# Run main function
main "$@"
