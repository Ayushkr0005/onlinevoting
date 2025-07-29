# 🚀 Running Online Voting System in VS Code

## 📋 Prerequisites

1. **Python 3.7+** installed on your system
2. **VS Code** with Python extension
3. **Git** (optional, for version control)

## 🛠️ VS Code Setup

### 1. **Install VS Code Extensions**
Open VS Code and install these extensions:
- **Python** (Microsoft)
- **Python Extension Pack** (Microsoft)
- **Auto Rename Tag** (for HTML editing)
- **Bracket Pair Colorizer** (for better code readability)
- **Live Server** (optional, for HTML preview)

### 2. **Open the Project**
```bash
# In VS Code:
File → Open Folder → Select 'onlinevoting' folder
```

## 🐍 Python Environment Setup

### 1. **Create Virtual Environment (Recommended)**
```bash
# In VS Code Terminal (Ctrl + `)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

## 🚀 Running the Application

### **Method 1: Using VS Code Terminal**

1. **Open VS Code Terminal** (`Ctrl + `` `)
2. **Navigate to project directory** (if not already there)
3. **Run the application:**
```bash
python app_simple.py
```

### **Method 2: Using VS Code Run Configuration**

1. **Create `.vscode/launch.json`:**
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Run Voting System",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/app_simple.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}",
            "env": {
                "FLASK_ENV": "development"
            }
        }
    ]
}
```

2. **Run using F5** or **Run → Start Debugging**

### **Method 3: Using VS Code Tasks**

1. **Create `.vscode/tasks.json`:**
```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Start Voting System",
            "type": "shell",
            "command": "python",
            "args": ["app_simple.py"],
            "group": {
                "kind": "build",
                "isDefault": true
            },
            "presentation": {
                "echo": true,
                "reveal": "always",
                "focus": false,
                "panel": "shared"
            },
            "problemMatcher": []
        }
    ]
}
```

2. **Run using Ctrl + Shift + P → Tasks: Run Task → Start Voting System**

## 🌐 Accessing the Application

Once running, open your browser and go to:
- **Main URL:** `http://localhost:5000`
- **Admin Login:** `http://localhost:5000/admin-login`
- **Results:** `http://localhost:5000/results`

## 👤 Default Credentials

- **Admin Username:** `admin`
- **Admin Password:** `admin123`

## 🔧 VS Code Features for Development

### **1. Integrated Terminal**
- **Open:** `Ctrl + `` ` (backtick)
- **Split Terminal:** `Ctrl + Shift + `` `
- **New Terminal:** `Ctrl + Shift + `` ` then `Ctrl + Shift + `` `

### **2. Debugging**
- **Set Breakpoints:** Click on line numbers
- **Start Debugging:** `F5`
- **Step Over:** `F10`
- **Step Into:** `F11`
- **Continue:** `F5`

### **3. Code Navigation**
- **Go to Definition:** `F12`
- **Find All References:** `Shift + F12`
- **Quick Open:** `Ctrl + P`
- **Command Palette:** `Ctrl + Shift + P`

### **4. File Explorer**
- **Toggle Sidebar:** `Ctrl + B`
- **New File:** `Ctrl + N`
- **Save:** `Ctrl + S`
- **Save All:** `Ctrl + K, S`

## 🐛 Troubleshooting

### **Port Already in Use**
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

### **Module Not Found Errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install individually
pip install flask opencv-python pillow werkzeug
```

### **Database Issues**
```bash
# Delete and recreate database
del voting.db
python app_simple.py
```

### **Permission Errors**
```bash
# Run VS Code as Administrator (Windows)
# Or use sudo on macOS/Linux
```

## 📁 Project Structure in VS Code

```
onlinevoting/
├── 📁 .vscode/              # VS Code settings
├── 📁 static/               # Static files
│   ├── 📁 css/
│   ├── 📁 js/
│   └── 📁 candidates/       # Candidate photos
├── 📁 templates/            # HTML templates
├── 📄 app_simple.py         # Main application
├── 📄 requirements.txt      # Python dependencies
├── 📄 README.md            # Project documentation
└── 📄 voting.db            # SQLite database
```

## 🎯 Quick Start Commands

```bash
# 1. Open VS Code in project directory
code .

# 2. Open terminal in VS Code
Ctrl + `

# 3. Create virtual environment
python -m venv venv

# 4. Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# 5. Install dependencies
pip install -r requirements.txt

# 6. Run the application
python app_simple.py

# 7. Open browser
# Navigate to: http://localhost:5000
```

## 🔄 Development Workflow

1. **Make changes** to code in VS Code
2. **Save files** (`Ctrl + S`)
3. **Server auto-restarts** (Flask debug mode)
4. **Refresh browser** to see changes
5. **Use browser dev tools** for frontend debugging

## 📝 Tips for VS Code Development

- **Use IntelliSense** for code completion
- **Enable auto-save** in VS Code settings
- **Use the integrated terminal** for running commands
- **Set up debugging** for step-by-step execution
- **Use the file explorer** for quick navigation
- **Enable Git integration** for version control

## 🎉 Success!

Your Online Voting System is now running in VS Code with:
- ✅ Flask development server
- ✅ Auto-reload on code changes
- ✅ Integrated debugging
- ✅ Terminal access
- ✅ File management
- ✅ Code completion and IntelliSense

**Happy coding!** 🚀 