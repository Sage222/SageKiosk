============================================================
  Motion-Activated Screen & Browser Monitor
  README
============================================================

WHAT IT DOES
------------
- Continuously watches your webcam for movement
- When motion is detected → wakes your screen & opens a URL
- Screen stays on (and won't sleep) while motion is present
- After 5 minutes of no motion → turns screen off
- Repeats forever until you stop it

REQUIREMENTS
------------
- Windows 10 or 11
- Python 3.8 or newer  →  https://www.python.org/downloads/
  (tick "Add Python to PATH" when installing)
- A webcam (built-in or USB)

QUICK START
-----------
1. Run INSTALL.bat          (one time only — installs OpenCV)
2. Open motion_monitor.py in Notepad and set:
     URL_TO_OPEN  — the website to open on motion
     NO_MOTION_TIMEOUT — seconds before screen turns off (default 300 = 5 min)
3. Run START_MONITOR.bat    (a console window shows live status)
4. Press Ctrl+C in the window to stop

OPTIONAL — RUN ON WINDOWS STARTUP
----------------------------------
Run ADD_TO_STARTUP.bat once.
The monitor will start silently (minimised) each time you log in.
Run REMOVE_FROM_STARTUP.bat to undo this.

CONFIGURATION (edit motion_monitor.py)
---------------------------------------
  URL_TO_OPEN        — URL to open when motion is detected
  NO_MOTION_TIMEOUT  — seconds of stillness before screen turns off (default: 300)
  MOTION_THRESHOLD   — sensitivity. Lower number = more sensitive (default: 5000)
  CAMERA_INDEX       — 0 = first/default webcam, 1 = second, etc.
  CHECK_INTERVAL     — seconds between checks (default: 0.3)

TROUBLESHOOTING
---------------
- "Could not open camera"  →  Another app may be using the camera.
  Close Teams/Zoom/etc., or change CAMERA_INDEX to 1.

- Too many false triggers  →  Increase MOTION_THRESHOLD (try 15000–30000)
  or point the camera away from windows/lights that flicker.

- Not sensitive enough     →  Decrease MOTION_THRESHOLD (try 1000–3000)

- URL opens every time     →  This is intentional on first motion after
  the screen wakes. The browser only opens once per wake cycle.

- Screen won't turn off    →  Windows power settings may override the signal.
  Ensure your plan has "Turn off the display" enabled.

============================================================
