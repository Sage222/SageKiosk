@echo off
echo ============================================
echo   Motion Monitor - Starting...
echo ============================================
echo.
echo  - Watching webcam for movement
echo  - Screen will wake on motion
echo  - URL opens in your default browser
echo  - Press Ctrl+C to stop
echo.

:: Run the monitor. Keep the window open if it crashes.
python motion_monitor.py

echo.
echo Script exited.
pause
