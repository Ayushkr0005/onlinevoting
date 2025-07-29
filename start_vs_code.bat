@echo off
echo 🚀 Starting Online Voting System in VS Code...
echo.

echo 📁 Opening project in VS Code...
code .

echo.
echo ⏳ Waiting for VS Code to open...
timeout /t 3 /nobreak >nul

echo.
echo 🐍 Setting up Python environment...
echo.
echo 📋 Next steps in VS Code:
echo 1. Open Terminal (Ctrl + `)
echo 2. Create virtual environment: python -m venv venv
echo 3. Activate environment: venv\Scripts\activate
echo 4. Install dependencies: pip install -r requirements.txt
echo 5. Run the app: python app_simple.py
echo.
echo 🌐 Then open: http://localhost:5000
echo.
echo 💡 Or use VS Code tasks:
echo - Ctrl + Shift + P → Tasks: Run Task → Start Voting System
echo - F5 to run with debugging
echo.
echo 🎉 Happy coding!
pause 