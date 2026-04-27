# actions/brightness.py
# ─────────────────────────────────────────────────────────────────────────────
# Screen brightness control using `screen-brightness-control` library.
# Falls back to platform-specific commands if the library is unavailable.
# ─────────────────────────────────────────────────────────────────────────────

import platform
from config.settings import BRIGHTNESS_MIN, BRIGHTNESS_MAX

_OS = platform.system()

try:
    import screen_brightness_control as sbc
    _SBC_OK = True
except ImportError:
    _SBC_OK = False


class BrightnessController:
    """
    Controls screen brightness from 0% to 100%.
    Uses `screen-brightness-control` where available.
    """

    def get(self) -> int:
        """Return current brightness percentage (0–100)."""
        if _SBC_OK:
            try:
                val = sbc.get_brightness()
                # Returns list for multi-monitor; take first
                return int(val[0]) if isinstance(val, list) else int(val)
            except Exception:
                pass
        return 50   # fallback

    def set(self, level: int) -> None:
        """Set brightness to `level` % (clamped to configured min/max)."""
        level = max(BRIGHTNESS_MIN, min(BRIGHTNESS_MAX, level))
        if _SBC_OK:
            try:
                sbc.set_brightness(level)
                return
            except Exception:
                pass
        # Fallback for macOS
        if _OS == "Darwin":
            self._set_macos(level)

    def _set_macos(self, level: int) -> None:
        import subprocess
        # brightness CLI tool (if installed via homebrew)
        norm = level / 100.0
        try:
            subprocess.run(["brightness", str(norm)], capture_output=True)
        except FileNotFoundError:
            pass # Silently fail if brightness CLI isn't installed

    def set_from_hand_y(self, norm_y: float) -> None:
        """
        Map a normalised hand Y position (0=top, 1=bottom) to brightness.
        Invert so that raising your hand = brighter.
        """
        inverted = 1.0 - norm_y          # 0=low/hand down, 1=high/hand up
        level = int(inverted * (BRIGHTNESS_MAX - BRIGHTNESS_MIN) + BRIGHTNESS_MIN)
        self.set(level)

    def up(self, step: int = 10) -> None:
        self.set(self.get() + step)

    def down(self, step: int = 10) -> None:
        self.set(self.get() - step)
