@echo off
title Alpha Evolve v2.0 - Launcher
color 0A

:MENU
cls
echo ======================================================================
echo          Alpha Evolve v2.0 - Healthcare Provider Validation
echo                      FOSS Edition Launcher
echo ======================================================================
echo.
echo  Select mode:
echo.
echo  [1] Full API Mode - Complete system with all features
echo      - FastAPI Backend (port 8000)
echo      - Streamlit Dashboard (port 8501)
echo      - All validation services enabled
echo      - Requires: Redis, ChromaDB, all dependencies
echo.
echo  [2] Demo Mode - Simplified version without external APIs
echo      - Streamlit Dashboard only (port 8501)
echo      - Mock data and validation
echo      - No external API dependencies
echo      - Perfect for quick demos
echo.
echo  [3] Stop All Services
echo.
echo  [4] Exit
echo.
echo ======================================================================
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" goto FULL_MODE
if "%choice%"=="2" goto DEMO_MODE
if "%choice%"=="3" goto STOP_SERVICES
if "%choice%"=="4" goto EXIT
goto MENU

:FULL_MODE
cls
echo ======================================================================
echo  Starting Full API Mode...
echo ======================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ and try again.
    pause
    goto MENU
)

REM Check if virtual environment exists
if exist "healthcare_env\Scripts\activate.bat" (
    echo [INFO] Activating virtual environment...
    call healthcare_env\Scripts\activate.bat
) else (
    echo [WARNING] Virtual environment not found. Using system Python.
)

REM Check if Redis is running (optional warning)
tasklist /FI "IMAGENAME eq redis-server.exe" 2>NUL | find /I /N "redis-server.exe">NUL
if errorlevel 1 (
    echo [WARNING] Redis server not detected. Some features may be limited.
    echo.
)

echo.
echo [INFO] Starting FastAPI Backend on port 8000...
start "Alpha Evolve - FastAPI Backend" cmd /k "python -m uvicorn src.api.fastapi_gateway:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 3 /nobreak >nul

echo [INFO] Starting Streamlit Dashboard on port 8501...
start "Alpha Evolve - Streamlit Dashboard" cmd /k "streamlit run src/dashboard/app.py --server.port 8501"
timeout /t 3 /nobreak >nul

echo.
echo ======================================================================
echo  Services Started Successfully!
echo ======================================================================
echo.
echo  FastAPI Backend:  http://localhost:8000
echo  API Documentation: http://localhost:8000/docs
echo  Streamlit Dashboard: http://localhost:8501
echo.
echo  Press any key to return to menu...
pause >nul
goto MENU

:DEMO_MODE
cls
echo ======================================================================
echo  Starting Demo Mode...
echo ======================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.9+ and try again.
    pause
    goto MENU
)

REM Check if virtual environment exists
if exist "healthcare_env\Scripts\activate.bat" (
    echo [INFO] Activating virtual environment...
    call healthcare_env\Scripts\activate.bat
) else (
    echo [WARNING] Virtual environment not found. Using system Python.
)

echo.
echo [INFO] Starting Demo Mode Dashboard...
echo [INFO] Using mock data - no external APIs required
echo.

REM Set environment variable for demo mode
set ALPHA_EVOLVE_MODE=demo
set DEMO_MODE=true

start "Alpha Evolve - Demo Dashboard" cmd /k "streamlit run src/dashboard/app.py --server.port 8501 --server.headless true"

timeout /t 3 /nobreak >nul

echo.
echo ======================================================================
echo  Demo Mode Started!
echo ======================================================================
echo.
echo  Streamlit Dashboard: http://localhost:8501
echo  Mode: DEMO (Mock data only)
echo.
echo  Features:
echo  - View sample provider data
echo  - See validation workflow
echo  - Explore dashboard features
echo  - No external API calls
echo.
echo  Press any key to return to menu...
pause >nul
goto MENU

:STOP_SERVICES
cls
echo ======================================================================
echo  Stopping All Services...
echo ======================================================================
echo.

echo [INFO] Stopping FastAPI processes...
taskkill /FI "WINDOWTITLE eq Alpha Evolve - FastAPI Backend*" /F >nul 2>&1
for /f "tokens=2" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo [INFO] Stopping Streamlit processes...
taskkill /FI "WINDOWTITLE eq Alpha Evolve - Streamlit Dashboard*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Alpha Evolve - Demo Dashboard*" /F >nul 2>&1
for /f "tokens=2" %%a in ('netstat -ano ^| findstr :8501') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo [INFO] Stopping Python processes (if any)...
taskkill /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq Alpha Evolve*" /F >nul 2>&1

echo.
echo [OK] All Alpha Evolve services stopped.
echo.
timeout /t 2 /nobreak >nul
goto MENU

:EXIT
cls
echo.
echo ======================================================================
echo  Thank you for using Alpha Evolve v2.0!
echo ======================================================================
echo.
timeout /t 2 /nobreak >nul
exit


