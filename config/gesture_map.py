# config/gesture_map.py
# ─────────────────────────────────────────────────────────────────────────────
# Maps gesture engine output (string names) → callable action functions.
# Import this after all action modules are loaded to avoid circular imports.
# ─────────────────────────────────────────────────────────────────────────────

# finger pattern reference (from math_utils.fingers_up):
# [thumb, index, middle, ring, pinky]  1 = up / extended, 0 = down / folded

FINGER_PATTERNS = {
    "index_only":  [0, 1, 0, 0, 0],   # mouse move
    "peace":       [0, 1, 1, 0, 0],   # swipe for tab / skip
    "three_up":    [0, 1, 1, 1, 0],   # volume gestures
    "open_palm":   [1, 1, 1, 1, 1],   # play/pause, pan
    "closed_fist": [0, 0, 0, 0, 0],   # screenshot / play-resume
    "thumb_up":    [1, 0, 0, 0, 0],   # volume up
    "thumb_down":  [0, 0, 0, 0, 0],   # detected via thumb direction separately
    "rock":        [0, 1, 0, 0, 1],   # lock screen
    "ok_sign":     "pinch_detected",  # confirm / enter — detected geometrically
}

# Human-readable descriptions (used in HUD overlay)
GESTURE_LABELS = {
    "mouse_move":       "🖱  Mouse Move",
    "left_click":       "👆 Left Click",
    "right_click":      "✌️ Right Click",
    "scroll":           "🔃 Scroll",
    "double_click":     "⚡ Double Click",
    "tab_left":         "⬅  Tab ←",
    "tab_right":        "➡  Tab →",
    "go_back":          "◀  Go Back",
    "go_forward":       "▶  Go Forward",
    "zoom_in":          "🔍 Zoom In",
    "zoom_out":         "🔍 Zoom Out",
    "pan_up":           "⬆  Pan Up",
    "pan_down":         "⬇  Pan Down",
    "pan_left":         "⬅  Pan Left",
    "pan_right":        "➡  Pan Right",
    "fullscreen":       "⛶  Fullscreen",
    "play_pause":       "⏯  Play/Pause",
    "volume_up":        "🔊 Volume Up",
    "volume_down":      "🔈 Volume Down",
    "skip_forward":     "⏩ Skip +10s",
    "skip_backward":    "⏪ Skip -10s",
    "mute":             "🔇 Mute",
    "volume_max":       "🔊 Volume Max",
    "volume_min":       "🔇 Volume Min",
    "screenshot":       "📸 Screenshot",
    "confirm":          "✅ Confirm",
    "lock_screen":      "🔒 Lock Screen",
    "brightness_ctrl":  "☀  Brightness",
    "spotlight":        "🔎 Search",
    "voice_assistant":  "🎙  Assistant",
    "toggle_mode":      "🔄 Mode Toggle",
    "toggle_draw_mode": "✏️  Draw Mode Toggle",
    "wrist_flick_up":   "⬆  Scroll to Top",
    "two_hand_clap":    "👏 Close Window",
    "rotate_cw":        "🔃 Rotate Clockwise",
    "rotate_ccw":       "🔄 Rotate Counter-CW",
    "air_draw":         "✏️  Air Drawing",
    "idle":             "",
}
