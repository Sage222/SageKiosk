"""
=============================================================
  Motion-Activated Screen & Browser Monitor
  For Windows 10/11
=============================================================
  - Watches your webcam for movement
  - On motion: wakes the screen & opens a URL in your browser
  - Screen stays on while motion is detected
  - After NO_MOTION_TIMEOUT seconds of stillness: screen turns off
  - Loops forever until you press Ctrl+C
=============================================================
"""

import cv2
import ctypes
import time
import webbrowser
import sys
from datetime import datetime

# ============================================================
#  CONFIGURATION  —  Edit these to suit your needs
# ============================================================

URL_TO_OPEN        = "https://www.google.com"   # URL to open when motion is detected
NO_MOTION_TIMEOUT  = 5 * 60                     # Seconds of stillness before screen turns off (default: 5 min)
MOTION_THRESHOLD   = 5000                        # Sensitivity. Lower = more sensitive. Range: 1000–50000
CAMERA_INDEX       = 0                           # 0 = your default/first webcam
CHECK_INTERVAL     = 0.3                         # Seconds between each motion check (0.3 = ~3 fps)
BLUR_SIZE          = 21                          # Gaussian blur kernel size (must be odd). Higher = less noise
DIFF_THRESHOLD     = 25                          # Pixel brightness change needed to count as motion (0–255)

# ============================================================
#  Windows API constants  (do not edit)
# ============================================================
ES_CONTINUOUS       = 0x80000000
ES_SYSTEM_REQUIRED  = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002
SC_MONITORPOWER     = 0xF170
HWND_BROADCAST      = 0xFFFF
WM_SYSCOMMAND       = 0x0112
MOUSEEVENTF_MOVE    = 0x0001


# ──────────────────────────────────────────────────────────
#  Helpers
# ──────────────────────────────────────────────────────────

def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def turn_screen_on() -> None:
    """Wake the monitor via WM_SYSCOMMAND and a tiny mouse nudge."""
    ctypes.windll.user32.SendMessageW(HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, -1)
    # Nudge mouse to guarantee the OS considers the desktop active
    ctypes.windll.user32.mouse_event(MOUSEEVENTF_MOVE, 1, 0, 0, 0)
    ctypes.windll.user32.mouse_event(MOUSEEVENTF_MOVE, ctypes.c_ulong(-1), 0, 0, 0)
    log("▶  Screen ON")


def turn_screen_off() -> None:
    """Send monitor to sleep."""
    time.sleep(1)  # Brief pause so any pending UI settles first
    ctypes.windll.user32.SendMessageW(HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, 2)
    log("■  Screen OFF  (waiting for motion…)")


def keep_screen_awake() -> None:
    """Tell Windows not to blank/sleep while we are active."""
    ctypes.windll.kernel32.SetThreadExecutionState(
        ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
    )


def allow_screen_sleep() -> None:
    """Release the keep-awake lock so Windows power plan takes over."""
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)


def fmt_seconds(secs: float) -> str:
    m, s = divmod(int(secs), 60)
    return f"{m}m {s:02d}s" if m else f"{s}s"


# ──────────────────────────────────────────────────────────
#  Motion Monitor
# ──────────────────────────────────────────────────────────

class MotionMonitor:
    def __init__(self):
        self.cap             = None
        self.prev_frame      = None
        self.screen_on       = False
        self.url_opened      = False
        self.last_motion_ts  = None   # time.time() of last detected motion
        self.running         = False
        self._last_warn_ts   = 0      # throttle "screen off in Xs" warnings

    # ── Camera ────────────────────────────────────────────

    def _open_camera(self) -> bool:
        log(f"Opening camera (index {CAMERA_INDEX})…")
        self.cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            log("ERROR: Could not open camera. Check CAMERA_INDEX in config.")
            return False
        # Warm-up: discard the first few frames (exposure settling)
        for _ in range(10):
            self.cap.read()
        log("Camera ready.")
        return True

    # ── Motion detection ──────────────────────────────────

    def _motion_score(self, frame) -> float:
        """Return a score representing the amount of motion in the frame."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

        if self.prev_frame is None:
            self.prev_frame = gray
            return 0.0

        diff   = cv2.absdiff(self.prev_frame, gray)
        thresh = cv2.threshold(diff, DIFF_THRESHOLD, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        contours, _ = cv2.findContours(
            thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        self.prev_frame = gray
        return sum(cv2.contourArea(c) for c in contours)

    # ── Screen / URL actions ──────────────────────────────

    def _on_motion(self) -> None:
        self.last_motion_ts = time.time()

        if not self.screen_on:
            log(f"🚶 Motion detected! (score > {MOTION_THRESHOLD})")
            turn_screen_on()
            keep_screen_awake()
            self.screen_on  = True
            self.url_opened = False

        if not self.url_opened:
            log(f"🌐 Opening: {URL_TO_OPEN}")
            webbrowser.open(URL_TO_OPEN)
            self.url_opened = True

    def _check_timeout(self) -> None:
        if not (self.screen_on and self.last_motion_ts):
            return

        elapsed   = time.time() - self.last_motion_ts
        remaining = NO_MOTION_TIMEOUT - elapsed

        if elapsed >= NO_MOTION_TIMEOUT:
            log(f"⏱  No motion for {fmt_seconds(NO_MOTION_TIMEOUT)}.")
            allow_screen_sleep()
            turn_screen_off()
            self.screen_on   = False
            self.url_opened  = False
            self.last_motion_ts = None
            self.prev_frame  = None   # reset baseline after long pause

        elif remaining <= 60:
            # Print a countdown warning at most once every 10 s
            now = time.time()
            if now - self._last_warn_ts >= 10:
                log(f"   ↳ No motion – screen off in {fmt_seconds(remaining)}")
                self._last_warn_ts = now

    # ── Main loop ─────────────────────────────────────────

    def run(self) -> None:
        if not self._open_camera():
            sys.exit(1)

        log("=" * 52)
        log(f"  Monitoring started")
        log(f"  URL            : {URL_TO_OPEN}")
        log(f"  Timeout        : {fmt_seconds(NO_MOTION_TIMEOUT)}")
        log(f"  Sensitivity    : {MOTION_THRESHOLD}  (lower = more sensitive)")
        log(f"  Press Ctrl+C to stop")
        log("=" * 52)

        self.running = True

        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    log("⚠  Frame read failed – retrying…")
                    time.sleep(1)
                    self.prev_frame = None
                    continue

                score = self._motion_score(frame)

                if score > MOTION_THRESHOLD:
                    self._on_motion()

                self._check_timeout()
                time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            log("\nStopping – Ctrl+C received.")
        except Exception as exc:
            log(f"Unexpected error: {exc}")
            raise
        finally:
            self.cap.release()
            allow_screen_sleep()
            log("Monitor stopped. Goodbye!")


# ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    MotionMonitor().run()
