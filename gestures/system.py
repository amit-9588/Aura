# gestures/system.py
# ─────────────────────────────────────────────────────────────────────────────
# System control gesture handlers: screenshot, brightness, lock, assistant.
# ─────────────────────────────────────────────────────────────────────────────

from typing import List, Tuple

from actions.keyboard import KeyboardController
from actions.brightness import BrightnessController

Landmark = Tuple[float, float, float]


class SystemGestures:
    """
    Handles operating-system-level gesture actions.
    """

    def __init__(self, keyboard: KeyboardController, brightness: BrightnessController):
        self.keyboard = keyboard
        self.brightness = brightness
        self._gesture_mode = True   # can be toggled on/off

    # ── Screenshot ────────────────────────────────────────────────────────────

    def screenshot(self) -> None:
        """Capture a screenshot using the system shortcut."""
        self.keyboard.screenshot()

    # ── Brightness (continuous hand-height control) ────────────────────────────

    def brightness_from_hand(self, landmarks: List[Landmark]) -> None:
        """
        Control brightness based on wrist Y position.
        Wrist is landmark 0; y=0 is top of frame, y=1 is bottom.
        """
        wrist_y = landmarks[0][1]
        self.brightness.set_from_hand_y(wrist_y)

    # ── Confirm ───────────────────────────────────────────────────────────────

    def confirm(self) -> None:
        self.keyboard.confirm()

    # ── Lock Screen ───────────────────────────────────────────────────────────

    def lock_screen(self) -> None:
        self.keyboard.lock_screen()

    # ── Search / Spotlight ────────────────────────────────────────────────────

    def spotlight(self) -> None:
        self.keyboard.spotlight()

    # ── Voice Assistant ───────────────────────────────────────────────────────

    def voice_assistant(self) -> None:
        self.keyboard.voice_assistant()

    # ── Mode Toggle ───────────────────────────────────────────────────────────

    def toggle_gesture_mode(self) -> bool:
        """Flip gesture mode on/off. Returns the new state."""
        self._gesture_mode = not self._gesture_mode
        return self._gesture_mode

    @property
    def gesture_mode_active(self) -> bool:
        return self._gesture_mode
