import requests
import sqlite3
import os

def test_server_connection():
    """Test if the server is running and responding"""
    try:
        response = requests.get('http://localhost:5000', timeout=5)
        if response.status_code == 200:
            print("✅ Server is running and responding")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to server: {e}")
        return False

def test_database():
    """Test database connectivity and tables"""
    try:
        conn = sqlite3.connect('voting.db')
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        required_tables = ['users', 'admins', 'candidates', 'votes']
        missing_tables = [table for table in required_tables if table not in tables]
        
        if not missing_tables:
            print("✅ Database tables exist")
            
            # Check sample data
            cursor.execute("SELECT COUNT(*) FROM admins")
            admin_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM candidates")
            candidate_count = cursor.fetchone()[0]
            
            print(f"✅ Database has {admin_count} admin(s) and {candidate_count} candidate(s)")
            return True
        else:
            print(f"❌ Missing tables: {missing_tables}")
            return False
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False
    finally:
        conn.close()

def test_routes():
    """Test main application routes"""
    routes_to_test = [
        ('/', 'Home page'),
        ('/register', 'Registration page'),
        ('/login', 'Login page'),
        ('/admin-login', 'Admin login page'),
        ('/results', 'Results page')
    ]
    
    all_routes_working = True
    
    for route, description in routes_to_test:
        try:
            response = requests.get(f'http://localhost:5000{route}', timeout=5)
            if response.status_code == 200:
                print(f"✅ {description} is accessible")
            else:
                print(f"❌ {description} returned status {response.status_code}")
                all_routes_working = False
        except Exception as e:
            print(f"❌ {description} error: {e}")
            all_routes_working = False
    
    return all_routes_working

def test_static_files():
    """Test if static directories exist"""
    static_dirs = ['static/css', 'static/js', 'static/candidates']
    all_dirs_exist = True
    
    for dir_path in static_dirs:
        if os.path.exists(dir_path):
            print(f"✅ {dir_path} directory exists")
        else:
            print(f"❌ {dir_path} directory missing")
            all_dirs_exist = False
    
    return all_dirs_exist

def test_templates():
    """Test if template files exist"""
    template_files = [
        'templates/base.html',
        'templates/index.html',
        'templates/register.html',
        'templates/login.html',
        'templates/facial_verification.html',
        'templates/vote.html',
        'templates/results.html',
        'templates/admin_login.html',
        'templates/admin_dashboard.html'
    ]
    
    all_templates_exist = True
    
    for template in template_files:
        if os.path.exists(template):
            print(f"✅ {template} exists")
        else:
            print(f"❌ {template} missing")
            all_templates_exist = False
    
    return all_templates_exist

def main():
    print("🧪 Testing Online Voting System Functionality")
    print("=" * 50)
    
    tests = [
        ("Server Connection", test_server_connection),
        ("Database", test_database),
        ("Routes", test_routes),
        ("Static Files", test_static_files),
        ("Templates", test_templates)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed_tests += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! The system is working properly.")
        print("\n🌐 You can now access the application at:")
        print("   http://localhost:5000")
        print("\n👤 Admin Login:")
        print("   Username: admin")
        print("   Password: admin123")
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
    
    print("\n💡 To stop the server, press Ctrl+C in the terminal where it's running.")

if __name__ == "__main__":
    main() 