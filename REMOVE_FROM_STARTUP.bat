@echo off
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT=%STARTUP%\MotionMonitor.bat"

if exist "%SHORTCUT%" (
    del "%SHORTCUT%"
    echo [OK] Motion Monitor removed from Windows Startup.
) else (
    echo [INFO] Motion Monitor was not in Startup - nothing to remove.
)
pause
