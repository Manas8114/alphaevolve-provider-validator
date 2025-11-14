@echo off
title Alpha Evolve v2.0 - Quick Demo
color 0B

cls
echo ======================================================================
echo          Alpha Evolve v2.0 - Quick Demo Launcher
echo ======================================================================
echo.
echo  This will start the Demo Mode with mock data.
echo  No external APIs required - perfect for quick demonstrations!
echo.
echo ======================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ and try again.
    pause
    exit /b 1
)

REM Activate virtual environment if exists
if exist "healthcare_env\Scripts\activate.bat" (
    echo [INFO] Activating virtual environment...
    call healthcare_env\Scripts\activate.bat
)

REM Set demo mode environment variables
set ALPHA_EVOLVE_MODE=demo
set DEMO_MODE=true
set USE_MOCK_DATA=true

echo.
echo [INFO] Starting Alpha Evolve v2.0 Demo Mode...
echo [INFO] Dashboard will open at http://localhost:8501
echo.
echo Press Ctrl+C to stop the demo
echo.
timeout /t 2 /nobreak >nul

REM Start Streamlit in demo mode
streamlit run src/dashboard/app.py --server.port 8501

pause


