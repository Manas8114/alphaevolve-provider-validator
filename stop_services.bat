@echo off
title Alpha Evolve v2.0 - Stop All Services
color 0C

cls
echo ======================================================================
echo          Alpha Evolve v2.0 - Service Shutdown
echo ======================================================================
echo.

echo [INFO] Stopping all Alpha Evolve services...
echo.

REM Stop FastAPI
echo Stopping FastAPI backend...
taskkill /FI "WINDOWTITLE eq Alpha Evolve - FastAPI*" /F >nul 2>&1
for /f "tokens=2" %%a in ('netstat -ano ^| findstr :8000') do (
    taskkill /F /PID %%a >nul 2>&1
)

REM Stop Streamlit
echo Stopping Streamlit dashboard...
taskkill /FI "WINDOWTITLE eq Alpha Evolve - Dashboard*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Alpha Evolve - Demo*" /F >nul 2>&1
for /f "tokens=2" %%a in ('netstat -ano ^| findstr :8501') do (
    taskkill /F /PID %%a >nul 2>&1
)

REM Stop any Python processes related to Alpha Evolve
echo Stopping Python processes...
taskkill /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq Alpha Evolve*" /F >nul 2>&1

echo.
echo [OK] All services stopped successfully!
echo.
timeout /t 2 /nobreak >nul


