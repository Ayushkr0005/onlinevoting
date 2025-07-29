#!/usr/bin/env python3
"""
Test script for the Online Voting System
"""

import requests
import time
import sys

def test_server():
    """Test if the server is running"""
    try:
        response = requests.get('http://localhost:5000', timeout=5)
        if response.status_code == 200:
            print("✅ Server is running successfully!")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server with: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error testing server: {e}")
        return False

def test_database():
    """Test database connectivity"""
    try:
        import sqlite3
        conn = sqlite3.connect('voting.db')
        cursor = conn.cursor()
        
        # Test if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        expected_tables = ['users', 'admins', 'candidates', 'votes']
        existing_tables = [table[0] for table in tables]
        
        missing_tables = set(expected_tables) - set(existing_tables)
        
        if missing_tables:
            print(f"❌ Missing tables: {missing_tables}")
            return False
        else:
            print("✅ Database tables created successfully!")
            return True
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_dependencies():
    """Test if all required dependencies are installed"""
    required_packages = [
        'flask',
        'face_recognition',
        'opencv-python',
        'pillow',
        'werkzeug'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'opencv-python':
                import cv2
            elif package == 'face_recognition':
                import face_recognition
            elif package == 'pillow':
                from PIL import Image
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {missing_packages}")
        print("Please install missing packages with: pip install -r requirements.txt")
        return False
    else:
        print("✅ All dependencies are installed!")
        return True

def main():
    """Run all tests"""
    print("🧪 Testing Online Voting System...")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Database", test_database),
        ("Server", test_server)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
        time.sleep(1)
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\n📝 Next steps:")
        print("1. Open http://localhost:5000 in your browser")
        print("2. Register as a voter or login as admin")
        print("3. Test the facial recognition features")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 