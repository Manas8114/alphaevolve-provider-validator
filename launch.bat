@echo off
echo 🏥 Healthcare Provider Validation System
echo ================================================
echo.
echo Starting the system...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.9+ and try again
    pause
    exit /b 1
)

REM Run the launcher
python launch.py

pause






