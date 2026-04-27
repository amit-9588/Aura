import threading
import time
import subprocess
from typing import Optional

class AppTracker:
    """
    Constantly tracks the active macOS application in the background.
    Uses a daemon thread to avoid blocking the main OpenCV/MediaPipe loop.
    """

    def __init__(self, poll_interval: float = 0.5):
        self.poll_interval = poll_interval
        self._active_app: Optional[str] = "Unknown"
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self):
        """Starts the background tracking thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stops the background tracking thread."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)

    @property
    def active_app(self) -> str:
        """Returns the name of the currently active application."""
        return self._active_app or "Unknown"

    def _poll_loop(self):
        """Repeatedly polls for the active macOS app via AppleScript."""
        applescript = 'tell application "System Events" to get name of first application process whose frontmost is true'
        
        while self._running:
            try:
                # Use subprocess to run the applescript
                result = subprocess.run(
                    ['osascript', '-e', applescript],
                    capture_output=True,
                    text=True,
                    check=True
                )
                
                app_name = result.stdout.strip()
                if app_name:
                    self._active_app = app_name
                    
            except subprocess.CalledProcessError:
                pass # Failed to get active app, keep the last known value
            except Exception as e:
                print(f"AppTracker Error: {e}")
                
            time.sleep(self.poll_interval)
