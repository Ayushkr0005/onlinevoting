#!/usr/bin/env python3
"""
Setup script for Online Voting System
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        "static/candidates",
        "static/css",
        "static/js"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ Directories created successfully!")

def check_system_requirements():
    """Check system requirements"""
    print("🔍 Checking system requirements...")
    
    system = platform.system()
    print(f"Operating System: {system}")
    
    if system == "Windows":
        print("ℹ️  Windows detected. Make sure Visual C++ Build Tools are installed.")
    elif system == "Linux":
        print("ℹ️  Linux detected. You may need to install python3-dev:")
        print("   sudo apt-get install python3-dev")
    elif system == "Darwin":
        print("ℹ️  macOS detected. Make sure Xcode Command Line Tools are installed:")
        print("   xcode-select --install")
    
    return True

def run_tests():
    """Run system tests"""
    print("🧪 Running system tests...")
    try:
        subprocess.check_call([sys.executable, "test_system.py"])
        return True
    except subprocess.CalledProcessError:
        print("❌ Tests failed. Please check the errors above.")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Online Voting System...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check system requirements
    check_system_requirements()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Run tests
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\n📝 To start the application:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Login as admin (admin/admin123) or register as voter")
    
    # Ask if user wants to start the server
    try:
        response = input("\n🤔 Would you like to start the server now? (y/n): ").lower()
        if response in ['y', 'yes']:
            print("\n🚀 Starting server...")
            subprocess.call([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Setup completed. Run 'python app.py' to start the server.")

if __name__ == "__main__":
    main() 