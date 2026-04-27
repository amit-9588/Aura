# utils/cooldown.py
# ─────────────────────────────────────────────────────────────────────────────
# Prevents a gesture from firing repeatedly within a short time window.
# ─────────────────────────────────────────────────────────────────────────────

import time
from typing import Dict


class Cooldown:
    """
    Per-gesture cooldown timer.

    Parameters
    ----------
    delay : float
        Default cooldown in seconds if a gesture-specific value is not provided.
    gesture_delays : dict
        Optional mapping of gesture_name → cooldown seconds.
        Takes precedence over the default delay.
    """

    def __init__(self, delay: float = 1.0, gesture_delays: Dict[str, float] | None = None):
        self.default_delay = delay
        self.gesture_delays: Dict[str, float] = gesture_delays or {}
        self._last_trigger: Dict[str, float] = {}

    # ── Public API ─────────────────────────────────────────────────────────────

    def ready(self, gesture_name: str) -> bool:
        """
        Returns True if the gesture is allowed to fire (enough time has passed).
        Automatically records the current time when it returns True.
        """
        now = time.time()
        last = self._last_trigger.get(gesture_name, 0.0)
        delay = self.gesture_delays.get(gesture_name, self.default_delay)
        if now - last >= delay:
            self._last_trigger[gesture_name] = now
            return True
        return False

    def time_remaining(self, gesture_name: str) -> float:
        """Seconds left before the gesture can fire again (0 if ready)."""
        now = time.time()
        last = self._last_trigger.get(gesture_name, 0.0)
        delay = self.gesture_delays.get(gesture_name, self.default_delay)
        remaining = delay - (now - last)
        return max(0.0, remaining)

    def force_reset(self, gesture_name: str) -> None:
        """Manually reset the cooldown for a specific gesture."""
        self._last_trigger.pop(gesture_name, None)

    def reset_all(self) -> None:
        """Reset all cooldown timers."""
        self._last_trigger.clear()

    def set_delay(self, gesture_name: str, delay: float) -> None:
        """Dynamically update the cooldown for a specific gesture."""
        self.gesture_delays[gesture_name] = delay
