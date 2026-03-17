@echo off
:: ============================================================
:: Adds Motion Monitor to Windows Startup (runs on login)
:: Run this once. To remove, run REMOVE_FROM_STARTUP.bat
:: ============================================================

set "SCRIPT_DIR=%~dp0"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT=%STARTUP%\MotionMonitor.bat"

echo @echo off                                              > "%SHORTCUT%"
echo start "" /MIN pythonw "%SCRIPT_DIR%motion_monitor.py" >> "%SHORTCUT%"

echo.
echo [OK] Motion Monitor added to Windows Startup.
echo      It will run silently (minimised) every time you log in.
echo.
echo      To remove: run REMOVE_FROM_STARTUP.bat
pause
