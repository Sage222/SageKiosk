# SageKiosk
A PC Windows version of Fully Kiosk (kind of)


What it does
The app watches your webcam continuously in the background. The moment someone moves in front of the camera, it wakes your PC screen and opens a URL in your default browser. The screen stays on for as long as movement is detected, and once the room is still for 5 minutes, the screen turns itself back off — ready to repeat the cycle indefinitely.

How it works
Motion Detection — OpenCV (a computer vision library) grabs frames from your webcam several times per second. Each frame is converted to greyscale, blurred slightly to filter out noise, then compared against the previous frame pixel by pixel. Where pixels have changed significantly in brightness, contours (blobs of change) are found and their areas are added up into a single "motion score". If that score exceeds your threshold, motion is declared.

Waking the Screen — Windows is told to power the monitor on via a low-level system message (WM_SYSCOMMAND), and a tiny invisible mouse nudge is sent to make sure Windows considers the session active. A second Windows API call (SetThreadExecutionState) then tells the OS not to auto-sleep the display while monitoring is active.

Opening the URL — Python's built-in webbrowser module fires the URL in whatever your default browser is. This only happens once per wake cycle — it won't spam a new tab every time more movement is detected.

The 5-Minute Countdown — Every loop iteration, the script checks how long ago motion was last seen. Once that gap hits your timeout, it releases the keep-awake lock and sends the monitor-off system message, putting the screen back to sleep.
The Loop — The whole thing runs in a simple while True loop, checking frames every ~0.3 seconds, with clean shutdown on Ctrl+C.

Dependencies Python and opencv-python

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

What keeps it efficient

Low frame rate — it only grabs a frame every 0.3 seconds (~3 fps), not 30fps like a video stream. The time.sleep(0.3) between checks gives the CPU a rest between each cycle.
Greyscale + blur — frames are immediately downgraded from full colour to greyscale, cutting the data the CPU has to process by two thirds before the comparison even starts.
Simple pixel diffing — the motion detection is basic maths (subtract one frame from another, count bright pixels). It's not running a neural network or any heavy AI — just arithmetic.
OpenCV is C++ under the hood — even though the script is Python, OpenCV does all the image processing in compiled C++ code, which is very fast.

What to realistically expect
On a modern PC you'd likely see 1–5% CPU usage during idle monitoring, and a brief spike to maybe 10–15% for a fraction of a second when motion is detected and extra processing kicks in. RAM usage would sit around 50–100 MB.
