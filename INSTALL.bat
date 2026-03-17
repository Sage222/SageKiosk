@echo off
echo ============================================
echo   Motion Monitor - Dependency Installer
echo ============================================
echo.

:: Check Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found.
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    echo Make sure to tick "Add Python to PATH" during install.
    pause
    exit /b 1
)

echo [OK] Python found.
echo.
echo Installing required packages...
echo.

pip install opencv-python

if errorlevel 1 (
    echo.
    echo [ERROR] Installation failed. Try running this as Administrator.
    pause
    exit /b 1
)

echo.
echo ============================================
echo   Installation complete!
echo   Run START_MONITOR.bat to begin.
echo ============================================
pause
