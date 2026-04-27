# gestures/drawing.py
# ─────────────────────────────────────────────────────────────────────────────
# Air drawing — optional advanced feature.
# Tracks index finger tip and draws a trail on the overlay canvas.
# ─────────────────────────────────────────────────────────────────────────────

import cv2
import numpy as np
from typing import List, Tuple, Optional
from config.settings import FRAME_WIDTH, FRAME_HEIGHT

Landmark = Tuple[float, float, float]


class AirDrawing:
    """
    Maintains an in-memory canvas that overlays the webcam feed.
    The user draws by moving the index finger while only it is extended.

    Usage
    -----
    drawing = AirDrawing(FRAME_WIDTH, FRAME_HEIGHT)
    # In your main loop:
    frame = drawing.draw(frame, landmarks)  # adds to canvas
    frame = drawing.overlay(frame)          # blends canvas onto frame
    drawing.clear()                         # wipe the canvas
    """

    # Colour palette (BGR)
    COLORS = {
        "red":    (0, 0, 220),
        "green":  (0, 200, 0),
        "blue":   (220, 0, 0),
        "yellow": (0, 220, 220),
        "white":  (255, 255, 255),
    }

    def __init__(self, width: int = FRAME_WIDTH, height: int = FRAME_HEIGHT):
        self.width = width
        self.height = height
        self._canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self._prev_point: Optional[Tuple[int, int]] = None
        self.color = "red"
        self.thickness = 4
        self.active = False   # set True externally when in draw mode

    # ── Main draw call ────────────────────────────────────────────────────────

    def draw(self, frame, landmarks: List[Landmark]) -> "frame":
        """
        If air-draw mode is active, draw a line from the previous to the
        current index finger tip position.
        """
        if not self.active or not landmarks:
            self._prev_point = None
            return frame

        tip = landmarks[8]
        px = int(tip[0] * self.width)
        py = int(tip[1] * self.height)

        if self._prev_point:
            cv2.line(
                self._canvas,
                self._prev_point,
                (px, py),
                self.COLORS.get(self.color, (255, 255, 255)),
                self.thickness,
            )
        self._prev_point = (px, py)
        return frame

    def overlay(self, frame) -> "frame":
        """
        Blend the drawing canvas onto the frame.
        Canvas pixels that are not black are overlaid.
        """
        mask = cv2.cvtColor(self._canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(mask, 1, 255, cv2.THRESH_BINARY)
        frame_bg = cv2.bitwise_and(frame, frame, mask=cv2.bitwise_not(mask))
        canvas_fg = cv2.bitwise_and(self._canvas, self._canvas, mask=mask)
        return cv2.add(frame_bg, canvas_fg)

    # ── Controls ──────────────────────────────────────────────────────────────

    def clear(self) -> None:
        """Wipe the entire drawing canvas."""
        self._canvas[:] = 0
        self._prev_point = None

    def set_color(self, color: str) -> None:
        if color in self.COLORS:
            self.color = color

    def toggle(self) -> bool:
        self.active = not self.active
        if not self.active:
            self._prev_point = None
        return self.active

    @property
    def canvas(self) -> np.ndarray:
        return self._canvas
