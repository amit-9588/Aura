# actions/mouse.py
# ─────────────────────────────────────────────────────────────────────────────
# Mouse movement, clicking, scrolling, and drag via PyAutoGUI.
# ─────────────────────────────────────────────────────────────────────────────

import pyautogui
import pyautogui as ag
from typing import Tuple

from config.settings import SCROLL_SPEED

# Disable PyAutoGUI's fail-safe for smoother operation
# (move mouse to top-left corner to trigger it anyway)
ag.FAILSAFE = True
ag.PAUSE = 0.0   # remove built-in delay — we handle timing ourselves


class MouseController:
    """
    Wraps PyAutoGUI mouse functions.
    All coordinate inputs are already mapped to screen pixels by the caller.
    """

    def __init__(self):
        self._dragging = False

    # ── Movement ──────────────────────────────────────────────────────────────

    def move(self, x: int, y: int) -> None:
        """Move mouse cursor to absolute screen position (x, y)."""
        ag.moveTo(x, y, duration=0)

    def move_relative(self, dx: int, dy: int) -> None:
        """Move mouse relative to its current position."""
        ag.moveRel(dx, dy, duration=0)

    # ── Clicks ────────────────────────────────────────────────────────────────

    def left_click(self, x: int | None = None, y: int | None = None) -> None:
        """Left click. If (x, y) given, moves first."""
        if x is not None and y is not None:
            ag.click(x, y)
        else:
            ag.click()

    def right_click(self, x: int | None = None, y: int | None = None) -> None:
        """Right click at current or given position."""
        ag.rightClick(x, y) if x is not None else ag.rightClick()

    def double_click(self, x: int | None = None, y: int | None = None) -> None:
        """Double left-click."""
        ag.doubleClick(x, y) if x is not None else ag.doubleClick()

    def middle_click(self) -> None:
        ag.middleClick()

    # ── Scroll ────────────────────────────────────────────────────────────────

    def scroll_up(self, clicks: int = SCROLL_SPEED) -> None:
        """Scroll up by `clicks` units."""
        ag.scroll(clicks)

    def scroll_down(self, clicks: int = SCROLL_SPEED) -> None:
        """Scroll down by `clicks` units."""
        ag.scroll(-clicks)

    def scroll_left(self, clicks: int = SCROLL_SPEED) -> None:
        ag.hscroll(-clicks)

    def scroll_right(self, clicks: int = SCROLL_SPEED) -> None:
        ag.hscroll(clicks)

    # ── Drag ─────────────────────────────────────────────────────────────────

    def start_drag(self, x: int, y: int) -> None:
        ag.mouseDown(x, y, button="left")
        self._dragging = True

    def continue_drag(self, x: int, y: int) -> None:
        if self._dragging:
            ag.moveTo(x, y, duration=0)

    def release_drag(self) -> None:
        if self._dragging:
            ag.mouseUp(button="left")
            self._dragging = False

    @property
    def is_dragging(self) -> bool:
        return self._dragging

    # ── Utility ───────────────────────────────────────────────────────────────

    @staticmethod
    def get_position() -> Tuple[int, int]:
        return ag.position()

    @staticmethod
    def screen_size() -> Tuple[int, int]:
        return ag.size()
