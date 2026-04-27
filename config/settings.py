# config/settings.py
# ─────────────────────────────────────────────────────────────────────────────
# Central configuration for the Gesture Control System.
# Tune these values to match your camera position and preference.
# ─────────────────────────────────────────────────────────────────────────────

import pyautogui

# ── Camera ────────────────────────────────────────────────────────────────────
CAMERA_INDEX        = 0          # 0 = default webcam; change to 1/2 for external
FRAME_WIDTH         = 640
FRAME_HEIGHT        = 480
FLIP_HORIZONTAL     = True       # Mirror the feed so it feels natural

# ── MediaPipe Hand Detection ───────────────────────────────────────────────────
MAX_HANDS           = 2          # 1 for single-hand mode, 2 for zoom gestures
DETECTION_CONFIDENCE  = 0.75
TRACKING_CONFIDENCE   = 0.75     # Increased from 0.5 to stop landmark jitter

# ── Mouse Mapping ─────────────────────────────────────────────────────────────
SCREEN_W, SCREEN_H  = pyautogui.size()
# Reduce the active "gesture zone" so you don't have to move to screen edges
MARGIN              = 100        # pixels cropped from each edge of frame
SMOOTH_FACTOR       = 5          # number of frames averaged for smoothing

# ── Click Detection ───────────────────────────────────────────────────────────
CLICK_THRESHOLD     = 0.04       # pinch distance (normalised) → left click
RIGHT_CLICK_THRESHOLD = 0.04
SCROLL_THRESHOLD    = 0.04
DOUBLE_CLICK_VELOCITY = 0.12     # index tip downward velocity for double-click

# ── Scroll ────────────────────────────────────────────────────────────────────
SCROLL_SPEED        = 3          # pyautogui scroll units per gesture

# ── Swipe / Tab Switching ─────────────────────────────────────────────────────
SWIPE_MIN_DISTANCE  = 0.12       # minimum normalised horizontal displacement

# ── Volume ────────────────────────────────────────────────────────────────────
VOLUME_STEP         = 5          # % per gesture

# ── Cooldowns (seconds) ───────────────────────────────────────────────────────
COOLDOWNS = {
    "left_click":       0.4,
    "right_click":      0.6,
    "double_click":     0.5,
    "scroll_up":        0.2,
    "scroll_down":      0.2,
    "tab_left":         0.8,
    "tab_right":        0.8,
    "go_back":          0.8,
    "go_forward":       0.8,
    "zoom_in":          0.3,
    "zoom_out":         0.3,
    "pan_up":           0.2,
    "pan_down":         0.2,
    "pan_left":         0.2,
    "pan_right":        0.2,
    "fullscreen":       1.0,
    "play_pause":       0.6,
    "volume_up":        0.4,
    "volume_down":      0.4,
    "skip_forward":     0.8,
    "skip_backward":    0.8,
    "mute":             0.8,
    "volume_max":       0.8,
    "volume_min":       0.8,
    "screenshot":       2.0,
    "confirm":          0.6,
    "lock_screen":      2.0,
    "spotlight":        1.5,
    "voice_assistant":  2.0,
    "toggle_mode":      1.5,
}

# ── Brightness ────────────────────────────────────────────────────────────────
# Hand Y position is mapped 0→1 (top→bottom of frame).
# We INVERT it so raising hand = more brightness.
BRIGHTNESS_MIN      = 10        # %
BRIGHTNESS_MAX      = 100       # %

# ── Debug / UI ────────────────────────────────────────────────────────────────
SHOW_DEBUG_OVERLAY  = True       # draw landmark dots
SHOW_HUD            = True       # show gesture name on screen
HUD_DURATION        = 1.5        # seconds the label stays on screen
FPS_TARGET          = 30
