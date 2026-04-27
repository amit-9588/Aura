# gestures/navigation.py
# ─────────────────────────────────────────────────────────────────────────────
# Navigation gesture handlers — mouse, tabs, scrolling, browser nav.
# Called by the action dispatcher in main.py.
# ─────────────────────────────────────────────────────────────────────────────

from typing import List, Tuple
from actions.mouse import MouseController
from actions.keyboard import KeyboardController
from utils.smoother import Smoother
from utils.math_utils import scale_to_screen
from config.settings import (
    SCREEN_W, SCREEN_H, FRAME_WIDTH, FRAME_HEIGHT,
    MARGIN, SMOOTH_FACTOR, SCROLL_SPEED
)

Landmark = Tuple[float, float, float]


class NavigationGestures:
    """
    Handles all navigation-related gesture actions.

    Parameters
    ----------
    mouse : MouseController
    keyboard : KeyboardController
    """

    def __init__(self, mouse: MouseController, keyboard: KeyboardController):
        self.mouse = mouse
        self.keyboard = keyboard
        self.smoother = Smoother(size=SMOOTH_FACTOR)

    # ── Mouse Movement ────────────────────────────────────────────────────────

    def move_mouse(self, landmarks: List[Landmark]) -> None:
        """
        Move mouse cursor using the index finger tip (landmark 8).
        Applies smoothing to reduce jitter.
        """
        tip = landmarks[8]
        raw_sx, raw_sy = scale_to_screen(
            tip[0], tip[1],
            SCREEN_W, SCREEN_H,
            FRAME_WIDTH, FRAME_HEIGHT,
            MARGIN
        )
        sx, sy = self.smoother.smooth(raw_sx, raw_sy)
        self.mouse.move(int(sx), int(sy))

    # ── Clicks ────────────────────────────────────────────────────────────────

    def left_click(self) -> None:
        self.mouse.left_click()

    def right_click(self) -> None:
        self.mouse.right_click()

    def double_click(self) -> None:
        self.mouse.double_click()

    # ── Scroll ────────────────────────────────────────────────────────────────

    def scroll_up(self) -> None:
        self.mouse.scroll_up(SCROLL_SPEED)

    def scroll_down(self) -> None:
        self.mouse.scroll_down(SCROLL_SPEED)

    # ── Tab / Browser Navigation ──────────────────────────────────────────────

    def tab_left(self) -> None:
        self.keyboard.tab_left()

    def tab_right(self) -> None:
        self.keyboard.tab_right()

    def go_back(self) -> None:
        self.keyboard.go_back()

    def go_forward(self) -> None:
        self.keyboard.go_forward()
