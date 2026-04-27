# ui/debug.py
# ─────────────────────────────────────────────────────────────────────────────
# Debug visualisation — landmark dots, finger state indicators, gesture labels.
# Enable/disable via config.settings.SHOW_DEBUG_OVERLAY
# ─────────────────────────────────────────────────────────────────────────────

import cv2
from typing import List, Tuple

from utils.math_utils import fingers_up

Landmark = Tuple[float, float, float]


class DebugVisualizer:
    """
    Draws additional debug information on the video frame:
    - Numbered landmark circles
    - Finger-up indicator row (5 boxes at top-right)
    - Current gesture string
    - Active finger pattern
    """

    DOT_COLOR    = (0, 255, 200)
    DOT_RADIUS   = 4
    TEXT_COLOR   = (255, 255, 0)
    BOX_ON       = (0, 220, 0)
    BOX_OFF      = (50, 50, 50)
    BOX_LABELS   = ["T", "I", "M", "R", "P"]   # Thumb, Index, Middle, Ring, Pinky

    def draw(
        self,
        frame,
        landmarks: List[Landmark],
        gesture: str = "",
        draw_numbers: bool = False,
    ) -> "frame":
        """
        Render debug overlays onto `frame` and return it.

        Parameters
        ----------
        frame         : OpenCV BGR frame (will be modified in-place)
        landmarks     : 21 (x, y, z) normalised landmarks
        gesture       : current gesture name
        draw_numbers  : if True, draw landmark index numbers (noisy but informative)
        """
        if not landmarks:
            return frame

        h, w = frame.shape[:2]

        # ── Landmark dots ─────────────────────────────────────────────────────
        for i, lm in enumerate(landmarks):
            px = int(lm[0] * w)
            py = int(lm[1] * h)
            cv2.circle(frame, (px, py), self.DOT_RADIUS, self.DOT_COLOR, -1)
            if draw_numbers:
                cv2.putText(frame, str(i), (px + 5, py - 5),
                            cv2.FONT_HERSHEY_PLAIN, 0.7, self.TEXT_COLOR, 1)

        # ── Finger state boxes (top-right) ────────────────────────────────────
        fingers = fingers_up(landmarks)
        box_size = 30
        padding  = 5
        start_x  = w - (box_size + padding) * 5 - 10
        start_y  = 10

        for i, (label, up) in enumerate(zip(self.BOX_LABELS, fingers)):
            bx = start_x + i * (box_size + padding)
            by = start_y
            color = self.BOX_ON if up else self.BOX_OFF
            cv2.rectangle(frame, (bx, by), (bx + box_size, by + box_size), color, -1)
            cv2.putText(frame, label,
                        (bx + 8, by + 21),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                        (255, 255, 255), 1)

        # ── Gesture name (small, top-left corner below mode text) ─────────────
        if gesture and gesture != "idle":
            cv2.putText(frame,
                        f"[{gesture}]",
                        (10, 60),
                        cv2.FONT_HERSHEY_PLAIN, 1.2,
                        self.TEXT_COLOR, 1)

        # ── Landmark 8 (index tip) highlight ─────────────────────────────────
        tip = landmarks[8]
        tx, ty = int(tip[0] * w), int(tip[1] * h)
        cv2.circle(frame, (tx, ty), 10, (0, 140, 255), 2)

        return frame
