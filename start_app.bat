@echo off
echo Starting AI Waste Management & Recycling Assistant...
echo.

REM Change to backend directory
cd /d "%~dp0backend"

echo Launching backend server...
echo Access the application at: http://localhost:8000
echo Access API docs at: http://localhost:8000/docs
echo.

REM Start the FastAPI server
python main.py

pause