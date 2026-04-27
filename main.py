#!/usr/bin/env python3
# main.py
# ─────────────────────────────────────────────────────────────────────────────
# Gesture Control System — Entry Point
# Phase 3: PyQt6 Background Application with Seamless HUD.
# ─────────────────────────────────────────────────────────────────────────────

import sys
import argparse
import platform
from PyQt6.QtWidgets import QApplication

# ── CLI args ──────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Hand Gesture Control System")
parser.add_argument("--camera",    type=int, default=None,  help="Camera index (default from settings)")
parser.add_argument("--max-hands", type=int, default=None,  help="Maximum hands to detect (1 or 2)")
parser.add_argument("--verbose",   action="store_true",     help="Print every detected gesture + action to terminal")
args = parser.parse_args()
VERBOSE = args.verbose

# ── Override settings before importing modules that read them ─────────────────
import config.settings as _settings
if args.camera is not None:
    _settings.CAMERA_INDEX = args.camera
if args.max_hands is not None:
    _settings.MAX_HANDS = args.max_hands

# ── Imports ───────────────────────────────────────────────────────────────────
from config.settings import COOLDOWNS, FRAME_WIDTH, FRAME_HEIGHT
from core.gesture_engine  import GestureEngine
from core.app_tracker     import AppTracker
from core.profile_manager import ProfileManager
from core.gesture_worker  import GestureWorker

from actions.mouse        import MouseController
from actions.keyboard     import KeyboardController
from actions.volume       import VolumeController
from actions.brightness   import BrightnessController

from gestures.navigation  import NavigationGestures
from gestures.zoom        import ZoomGestures
from gestures.media       import MediaGestures
from gestures.system      import SystemGestures
from gestures.drawing     import AirDrawing

from utils.cooldown       import Cooldown

from ui.debug             import DebugVisualizer
from ui.floating_hud      import FloatingHUD
from ui.tray_icon         import TrayIcon

# ─────────────────────────────────────────────────────────────────────────────
# macOS Accessibility permission check
# ─────────────────────────────────────────────────────────────────────────────
def _check_accessibility():
    """On macOS, warn if Accessibility is not granted."""
    if platform.system() != "Darwin":
        return
    try:
        import subprocess
        result = subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to get name of every process'],
            capture_output=True, timeout=3
        )
        if result.returncode != 0:
            raise PermissionError()
    except Exception:
        print("\n⚠️ ACCESSIBILITY PERMISSION MISSING - Gestures will not fire actions.\n")

# ─────────────────────────────────────────────────────────────────────────────
# Initialise logic modules
# ─────────────────────────────────────────────────────────────────────────────
mouse      = MouseController()
keyboard   = KeyboardController()
volume     = VolumeController()
brightness = BrightnessController()

nav    = NavigationGestures(mouse, keyboard)
zoom   = ZoomGestures(keyboard, mouse)
media  = MediaGestures(keyboard, volume)
system = SystemGestures(keyboard, brightness)
draw   = AirDrawing(FRAME_WIDTH, FRAME_HEIGHT)

engine          = GestureEngine()
app_tracker     = AppTracker()
profile_manager = ProfileManager()
cooldown        = Cooldown(delay=0.5, gesture_delays=COOLDOWNS)

# ─────────────────────────────────────────────────────────────────────────────
# Action dispatcher
# ─────────────────────────────────────────────────────────────────────────────
def dispatch(gesture: str, landmarks, all_hands):
    if not system.gesture_mode_active and gesture not in ("toggle_mode",):
        if VERBOSE: print(f"[BLOCKED] {gesture}")
        return
    if not cooldown.ready(gesture):
        return
    if VERBOSE: print(f"[ACTION] {gesture}")

    try:
        _do_dispatch(gesture, landmarks, all_hands)
    except Exception as e:
        print(f"[ERROR] Action failed for '{gesture}': {e}")

def _do_dispatch(gesture: str, landmarks, all_hands):
    match gesture:
        case "left_click":        nav.left_click()
        case "right_click":       nav.right_click()
        case "double_click":      nav.double_click()
        case "scroll_up":         nav.scroll_up()
        case "scroll_down":       nav.scroll_down()
        case "tab_left":          nav.tab_left()
        case "tab_right":         nav.tab_right()
        case "go_back":           nav.go_back()
        case "go_forward":        nav.go_forward()
        case "zoom_in":           zoom.zoom_in()
        case "zoom_out":          zoom.zoom_out()
        case "pan_up":            zoom.pan_up()
        case "pan_down":          zoom.pan_down()
        case "pan_left":          zoom.pan_left()
        case "pan_right":         zoom.pan_right()
        case "fullscreen":        zoom.fullscreen_toggle()
        case "play_pause":        media.play_pause()
        case "volume_up":         media.volume_up()
        case "volume_down":       media.volume_down()
        case "skip_forward":      media.skip_forward()
        case "skip_backward":     media.skip_backward()
        case "mute":              media.mute()
        case "volume_max":        media.volume_max()
        case "volume_min":        media.volume_min()
        case "screenshot":        system.screenshot()
        case "confirm":           system.confirm()
        case "lock_screen":       system.lock_screen()
        case "spotlight":         system.spotlight()
        case "voice_assistant":   system.voice_assistant()
        case "brightness_ctrl":   system.brightness_from_hand(landmarks)
        case "toggle_mode":       system.toggle_gesture_mode()
        case "wrist_flick_up":    keyboard.scroll_to_top()
        case "two_hand_clap":     keyboard.close_window()
        case "rotate_cw":         keyboard.rotate_cw()
        case "rotate_ccw":        keyboard.rotate_ccw()
        case "toggle_draw_mode":
            new_state = engine.toggle_draw_mode()
            draw.active = new_state
            if not new_state: draw.clear()

# ─────────────────────────────────────────────────────────────────────────────
# Application Entry
# ─────────────────────────────────────────────────────────────────────────────
def main():
    _check_accessibility()
    
    # Initialize the PyQt Application
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) # Keep running in menu bar
    
    # Initialize UI
    hud = FloatingHUD()
    tray = TrayIcon(system)
    tray.show()
    
    # Initialize Background Worker
    worker = GestureWorker(engine, app_tracker, profile_manager, nav, system, dispatch, draw)
    
    # Connect signals
    worker.signal_gesture.connect(hud.show_gesture)
    worker.signal_mode_changed.connect(hud.set_mode)
    
    tray.signal_toggle_mode.connect(system.toggle_gesture_mode)
    tray.signal_quit.connect(app.quit)
    
    # Start thread
    worker.start()
    
    print("🚀 Gesture Control running in background. Look for the tray icon!")
    
    # Run the UI Event Loop
    exit_code = app.exec()
    
    # Cleanup
    worker.stop()
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
