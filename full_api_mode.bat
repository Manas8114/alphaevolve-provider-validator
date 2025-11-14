@echo off
title Alpha Evolve v2.0 - Full API Mode
color 0E

cls
echo ======================================================================
echo          Alpha Evolve v2.0 - Full API Mode Launcher
echo ======================================================================
echo.
echo  This will start the complete system with all features:
echo  - FastAPI Backend (port 8000)
echo  - Streamlit Dashboard (port 8501)
echo  - All validation services enabled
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

REM Check for Redis (optional)
tasklist /FI "IMAGENAME eq redis-server.exe" 2>NUL | find /I /N "redis-server.exe">NUL
if errorlevel 1 (
    echo [WARNING] Redis server not detected.
    echo Some caching features may be limited.
    echo.
)

echo.
echo [INFO] Starting FastAPI Backend...
start "Alpha Evolve - FastAPI" cmd /k "python -m uvicorn src.api.fastapi_gateway:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul

echo [INFO] Starting Streamlit Dashboard...
start "Alpha Evolve - Dashboard" cmd /k "streamlit run src/dashboard/app.py --server.port 8501"
timeout /t 3 /nobreak >nul

echo.
echo ======================================================================
echo  Services Started!
echo ======================================================================
echo.
echo  FastAPI Backend:  http://localhost:8000
echo  API Docs:        http://localhost:8000/docs
echo  Dashboard:       http://localhost:8501
echo.
echo  Services are running in separate windows.
echo  Close those windows to stop the services.
echo.
echo ======================================================================
pause


