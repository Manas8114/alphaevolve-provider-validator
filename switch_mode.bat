@echo off
echo 🏥 Healthcare Provider Validation System - Mode Switcher
echo ========================================================
echo.

if "%1"=="" (
    echo Usage:
    echo   switch_mode.bat mock    - Run in mock mode (no APIs)
    echo   switch_mode.bat api     - Run in API mode (with APIs)
    echo   switch_mode.bat status  - Show current status
    echo.
    goto :end
)

if "%1"=="mock" (
    echo 🎭 Switching to MOCK mode...
    python config.py mode mock
    echo.
    echo ✅ System configured for MOCK mode
    echo    • No external API calls
    echo    • Simulated responses
    echo    • Perfect for development
    echo.
    echo 🚀 Starting system...
    python run_system.py
    goto :end
)

if "%1"=="api" (
    echo 🌐 Switching to API mode...
    python config.py mode api
    echo.
    echo ✅ System configured for API mode
    echo    • Real external API calls
    echo    • Live data validation
    echo    • Requires valid API keys
    echo.
    echo 🔑 Setting up API keys...
    python config.py setup
    echo.
    echo 🚀 Starting system...
    python run_system.py
    goto :end
)

if "%1"=="status" (
    echo 📊 Current system status:
    python config.py status
    goto :end
)

echo ❌ Unknown mode: %1
echo Use: mock, api, or status

:end
pause






