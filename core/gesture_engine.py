# core/gesture_engine.py
# ─────────────────────────────────────────────────────────────────────────────
# Central gesture recognition brain.
# Takes raw landmarks → outputs a gesture name string.
# ─────────────────────────────────────────────────────────────────────────────

import time
import collections
from typing import List, Tuple, Optional

from utils.math_utils import (
    fingers_up, distance, is_pinching, hand_openness, velocity,
    wrist_rotation_angle
)
from config.settings import (
    CLICK_THRESHOLD, RIGHT_CLICK_THRESHOLD, SCROLL_THRESHOLD,
    SWIPE_MIN_DISTANCE, DOUBLE_CLICK_VELOCITY
)

# Type alias
Landmark = Tuple[float, float, float]


class GestureEngine:
    """
    Stateful gesture recogniser.

    Call `detect(landmarks, all_hands_landmarks)` once per frame.
    Returns a gesture name string from config.gesture_map.GESTURE_LABELS keys.
    """

    def __init__(self):
        self._prev_index_tip: Optional[Landmark] = None
        self._prev_time: float = time.time()
        self._swipe_start_x: Optional[float] = None
        self._swipe_start_hand: Optional[str] = None   # "peace"
        self._hold_start: dict = {}                    # gesture → start time
        self._prev_hand_y: Optional[float] = None
        # New state for completed features
        self._draw_mode: bool = False
        self._prev_rotation_angle: Optional[float] = None
        self._prev_wrist: Optional[Landmark] = None
        
        # Debouncing state
        self._gesture_history = collections.deque(maxlen=5)
        self._stable_gesture = "idle"

    # ── Main entry point ──────────────────────────────────────────────────────

    def detect(
        self,
        landmarks: List[Landmark],
        all_hands: List[List[Landmark]] | None = None,
    ) -> str:
        """
        Classify the current hand pose with debouncing to prevent hallucinations.
        """
        raw_gesture = self._detect_raw(landmarks, all_hands)
        
        # Continuous actions should NOT be debounced to avoid input lag
        continuous = {
            "mouse_move", "air_draw", "scroll", "brightness_ctrl", 
            "idle", "pan_up", "pan_down", "pan_left", "pan_right",
            "zoom_in", "zoom_out"
        }
        
        if raw_gesture in continuous:
            self._gesture_history.clear()
            self._stable_gesture = raw_gesture
            return raw_gesture
            
        # For discrete actions (clicks, skips, screenshots), require 3 out of 5 frames
        self._gesture_history.append(raw_gesture)
        if self._gesture_history.count(raw_gesture) >= 3:
            self._stable_gesture = raw_gesture
            self._gesture_history.clear() # Reset so it doesn't double-fire
            return raw_gesture
            
        return self._stable_gesture

    def _detect_raw(
        self,
        landmarks: List[Landmark],
        all_hands: List[List[Landmark]] | None = None,
    ) -> str:
        """
        Classify the current hand pose.

        Parameters
        ----------
        landmarks : list of 21 (x, y, z) tuples for the primary hand.
        all_hands : all detected hands (for two-hand gestures like zoom).

        Returns
        -------
        str — gesture name, e.g. "left_click", "play_pause", "idle".
        """
        if not landmarks:
            self._reset_transient_state()
            return "idle"

        fingers = fingers_up(landmarks)
        now = time.time()
        dt = now - self._prev_time
        self._prev_time = now

        # ── Index tip ─────────────────────────────────────────────────────────
        index_tip = landmarks[8]
        thumb_tip  = landmarks[4]
        middle_tip = landmarks[12]
        ring_tip   = landmarks[16]

        # ── Two-hand gestures (zoom + clap) ──────────────────────────────────
        if all_hands and len(all_hands) == 2:
            gesture = self._detect_two_hand(all_hands)
            if gesture:
                self._prev_index_tip = index_tip
                return gesture

        # ── Open palm ─────────────────────────────────────────────────────────
        if fingers == [1, 1, 1, 1, 1]:
            pan = self._detect_pan(landmarks, dt)
            if pan:
                self._prev_index_tip = index_tip
                return pan
            return "play_pause"

        # ── Closed fist ── wrist flick, rotation, screenshot ─────────────────
        if fingers == [0, 0, 0, 0, 0]:
            wrist = landmarks[0]

            # Fist rotation (wrist rotation angle delta between frames)
            curr_angle = wrist_rotation_angle(landmarks)
            if self._prev_rotation_angle is not None:
                delta = curr_angle - self._prev_rotation_angle
                if abs(delta) < 90:   # guard against wrap-around jumps
                    if delta > 8:
                        self._prev_rotation_angle = curr_angle
                        self._prev_index_tip = index_tip
                        return "rotate_cw"
                    elif delta < -8:
                        self._prev_rotation_angle = curr_angle
                        self._prev_index_tip = index_tip
                        return "rotate_ccw"
            self._prev_rotation_angle = curr_angle

            # Wrist flick upward (fast upward velocity → scroll to top)
            if self._prev_wrist is not None:
                _, vy = velocity(self._prev_wrist, wrist, dt)
                if vy < -0.18:   # strong upward flick (y decreases going up)
                    self._prev_wrist = wrist
                    self._prev_index_tip = index_tip
                    return "wrist_flick_up"
            self._prev_wrist = wrist

            # Hold 2s → screenshot
            held = self._check_hold("closed_fist", now, required=2.0)
            self._prev_index_tip = index_tip
            return "screenshot" if held else "idle"

        # ── Thumb only ────────────────────────────────────────────────────────
        if fingers == [1, 0, 0, 0, 0]:
            # Determine thumb direction (up/down) via y comparison
            if landmarks[4][1] < landmarks[3][1]:   # tip above ip → thumb up
                held = self._check_hold("thumb_up_hold", now, required=2.0)
                return "voice_assistant" if held else "volume_up"
            else:
                return "volume_down"

        # ── Rock sign [index + pinky] ──────────────────────────────────────────
        if fingers == [0, 1, 0, 0, 1]:
            return "lock_screen"

        # ── Index only → mouse move + click + shh mute + air draw ───────────
        if fingers == [0, 1, 0, 0, 0]:
            # Pinch index+thumb → left click
            if is_pinching(landmarks, 8, 4, CLICK_THRESHOLD):
                self._prev_index_tip = index_tip
                return "left_click"

            # Shh gesture: index tip at roughly chin/wrist level (pointing sideways)
            # Heuristic: tip_y is close to wrist_y (not pointing up) and in lower frame
            wrist_y = landmarks[0][1]
            index_y = landmarks[8][1]
            if abs(index_y - wrist_y) < 0.08 and index_y > 0.45:
                self._prev_index_tip = index_tip
                return "mute"   # reuse mute action

            # Air draw mode: index draws instead of moving mouse
            if self._draw_mode:
                self._prev_index_tip = index_tip
                return "air_draw"

            # Double-click via fast downward flick
            if self._prev_index_tip:
                vx, vy = velocity(self._prev_index_tip, index_tip, dt)
                if vy > DOUBLE_CLICK_VELOCITY:
                    self._prev_index_tip = index_tip
                    return "double_click"
            self._prev_index_tip = index_tip
            return "mouse_move"

        # ── Middle+thumb → right click ─────────────────────────────────────────
        if is_pinching(landmarks, 12, 4, RIGHT_CLICK_THRESHOLD) and fingers[1] == 0:
            self._prev_index_tip = index_tip
            return "right_click"

        # ── Ring+thumb → scroll ───────────────────────────────────────────────
        if is_pinching(landmarks, 16, 4, SCROLL_THRESHOLD):
            # Hand moving up/down → scroll direction
            if self._prev_index_tip:
                _, vy = velocity(self._prev_index_tip, landmarks[0], dt)
                self._prev_index_tip = index_tip
                if vy < -0.03:
                    return "scroll_up"
                elif vy > 0.03:
                    return "scroll_down"
            self._prev_index_tip = index_tip
            return "scroll"

        # ── Peace ✌️ ── tab switch / skip ─────────────────────────────────────
        if fingers == [0, 1, 1, 0, 0]:
            swipe = self._detect_peace_swipe(index_tip, dt)
            if swipe:
                self._prev_index_tip = index_tip
                return swipe
            self._prev_index_tip = index_tip
            return "idle"

        # ── Three fingers up → volume gestures OR brightness (when stable) ────
        if fingers == [0, 1, 1, 1, 0]:
            if self._prev_index_tip:
                _, vy = velocity(self._prev_index_tip, index_tip, dt)
                self._prev_index_tip = index_tip
                if vy < -0.04:
                    return "volume_max"
                elif vy > 0.04:
                    return "volume_min"
            self._prev_index_tip = index_tip
            # Stable three-finger pose → continuous brightness via hand height
            return "brightness_ctrl"

        # ── OK sign (index tip ≈ thumb tip, rest up) ──────────────────────────
        if (
            is_pinching(landmarks, 8, 4, 0.05)
            and fingers[2] == 1
            and fingers[3] == 1
        ):
            return "confirm"

        # ── Peace held → toggle draw mode (1.5s) or gesture mode (3s) ────────
        if fingers == [0, 1, 1, 0, 0]:
            if self._check_hold("toggle_draw_hold", now, required=1.5):
                return "toggle_draw_mode"
            if self._check_hold("toggle_mode_hold", now, required=3.0):
                return "toggle_mode"

        # ── Thumb swipe for browser nav ───────────────────────────────────────
        if fingers == [1, 0, 0, 0, 0]:
            if self._prev_index_tip:
                vx, _ = velocity(self._prev_index_tip, thumb_tip, dt)
                self._prev_index_tip = index_tip
                if vx < -0.06:
                    return "go_back"
                elif vx > 0.06:
                    return "go_forward"

        self._prev_index_tip = index_tip
        return "idle"

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _detect_peace_swipe(self, index_tip: Landmark, dt: float) -> Optional[str]:
        """Detect horizontal swipe of a ✌️ gesture for tab/skip control."""
        if self._swipe_start_x is None:
            self._swipe_start_x = index_tip[0]
            return None
        dx = index_tip[0] - self._swipe_start_x
        if abs(dx) >= SWIPE_MIN_DISTANCE:
            self._swipe_start_x = None
            if dx < 0:
                return "tab_left"   # swiped left
            else:
                return "tab_right"  # swiped right
        return None

    def _detect_pan(self, landmarks: List[Landmark], dt: float) -> Optional[str]:
        """Detect open-palm drag direction for panning."""
        wrist = landmarks[0]
        if self._prev_index_tip is None:
            return None
        vx, vy = velocity(self._prev_index_tip, wrist, dt)
        THRESH = 0.05
        if abs(vx) > abs(vy):
            if vx > THRESH:   return "pan_right"
            if vx < -THRESH:  return "pan_left"
        else:
            if vy > THRESH:   return "pan_down"
            if vy < -THRESH:  return "pan_up"
        return None

    def _detect_two_hand(self, all_hands: List[List[Landmark]]) -> Optional[str]:
        """Detect two-hand clap, pinch zoom."""
        h1, h2 = all_hands[0], all_hands[1]
        d = distance(h1[0], h2[0])   # wrist-to-wrist distance

        # ── Two-hand clap: both wrists very close together ────────────────────
        if d < 0.12:
            return "two_hand_clap"

        # ── Pinch zoom: track distance change ─────────────────────────────────
        key = "_last_two_hand_dist"
        prev = getattr(self, key, None)
        setattr(self, key, d)
        if prev is None:
            return None
        delta = d - prev
        if delta > 0.02:   return "zoom_in"
        if delta < -0.02:  return "zoom_out"
        return None

    def _check_hold(self, key: str, now: float, required: float) -> bool:
        """Return True once a pose has been held continuously for `required` seconds."""
        if key not in self._hold_start:
            self._hold_start[key] = now
            return False
        return (now - self._hold_start[key]) >= required

    def toggle_draw_mode(self) -> bool:
        """Flip air-draw mode on/off. Returns new state."""
        self._draw_mode = not self._draw_mode
        return self._draw_mode

    @property
    def draw_mode(self) -> bool:
        return self._draw_mode

    def _reset_transient_state(self):
        """Clear per-frame state when no hand is visible."""
        self._prev_index_tip = None
        self._swipe_start_x = None
        self._hold_start.clear()
        self._prev_wrist = None
        self._prev_rotation_angle = None
        self._gesture_history.clear()
        self._stable_gesture = "idle"
        if hasattr(self, "_last_two_hand_dist"):
            del self._last_two_hand_dist
