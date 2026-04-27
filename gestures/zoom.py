# gestures/zoom.py
# ─────────────────────────────────────────────────────────────────────────────
# Zoom & pan gesture handlers.
# Zoom uses two-hand pinch; pan uses open-palm drag.
# ─────────────────────────────────────────────────────────────────────────────

from actions.keyboard import KeyboardController
from actions.mouse import MouseController
from config.settings import SCROLL_SPEED


class ZoomGestures:
    """Handles zoom in/out, pan, and fullscreen toggle gestures."""

    def __init__(self, keyboard: KeyboardController, mouse: MouseController):
        self.keyboard = keyboard
        self.mouse = mouse

    # ── Zoom (two-hand pinch) ─────────────────────────────────────────────────

    def zoom_in(self) -> None:
        """Ctrl/Cmd + scroll up — universal zoom in."""
        self.mouse.scroll_up.__doc__   # access to make linter happy
        import pyautogui as ag
        import platform
        ctrl = "command" if platform.system() == "Darwin" else "ctrl"
        ag.hotkey(ctrl, "=")

    def zoom_out(self) -> None:
        import pyautogui as ag
        import platform
        ctrl = "command" if platform.system() == "Darwin" else "ctrl"
        ag.hotkey(ctrl, "-")

    # ── Pan (open-palm directional drag) ──────────────────────────────────────

    def pan_up(self) -> None:
        self.mouse.scroll_up(2)

    def pan_down(self) -> None:
        self.mouse.scroll_down(2)

    def pan_left(self) -> None:
        self.mouse.scroll_left(2)

    def pan_right(self) -> None:
        self.mouse.scroll_right(2)

    # ── Fullscreen ────────────────────────────────────────────────────────────

    def fullscreen_toggle(self) -> None:
        self.keyboard.fullscreen()
