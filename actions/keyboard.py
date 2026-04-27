# actions/keyboard.py
# ─────────────────────────────────────────────────────────────────────────────
# Keyboard shortcuts and hotkey dispatch via PyAutoGUI.
# ─────────────────────────────────────────────────────────────────────────────

import pyautogui as ag
import platform

ag.PAUSE = 0.0


class KeyboardController:
    """
    Sends keyboard events for gesture-triggered actions.
    Handles cross-platform differences (macOS vs Windows/Linux).
    """

    def __init__(self):
        self._os = platform.system()   # "Darwin", "Windows", "Linux"

    # ── Meta key helper ───────────────────────────────────────────────────────

    @property
    def _ctrl(self) -> str:
        """Returns 'command' on macOS, 'ctrl' elsewhere."""
        return "command" if self._os == "Darwin" else "ctrl"

    # ── Navigation ────────────────────────────────────────────────────────────

    def tab_left(self) -> None:
        """Switch to the tab to the left (Ctrl+Shift+Tab)."""
        ag.hotkey(self._ctrl, "shift", "tab")

    def tab_right(self) -> None:
        """Switch to the tab to the right (Ctrl+Tab)."""
        ag.hotkey(self._ctrl, "tab")

    def go_back(self) -> None:
        """Browser / Finder back (Alt+Left or Cmd+[)."""
        if self._os == "Darwin":
            ag.hotkey("command", "[")
        else:
            ag.hotkey("alt", "left")

    def go_forward(self) -> None:
        if self._os == "Darwin":
            ag.hotkey("command", "]")
        else:
            ag.hotkey("alt", "right")

    # ── Zoom / View ───────────────────────────────────────────────────────────

    def zoom_in(self) -> None:
        ag.hotkey(self._ctrl, "=")

    def zoom_out(self) -> None:
        ag.hotkey(self._ctrl, "-")

    def zoom_reset(self) -> None:
        ag.hotkey(self._ctrl, "0")

    def fullscreen(self) -> None:
        if self._os == "Darwin":
            ag.hotkey("command", "control", "f")
        else:
            ag.press("f11")

    # ── Media ─────────────────────────────────────────────────────────────────

    def play_pause(self) -> None:
        ag.press("space")

    def skip_forward(self) -> None:
        """Skip forward 10s (L key in most media players / YouTube)."""
        ag.press("l")

    def skip_backward(self) -> None:
        """Skip backward 10s (J key)."""
        ag.press("j")

    def mute(self) -> None:
        ag.press("m")

    # ── System ────────────────────────────────────────────────────────────────

    def screenshot(self) -> None:
        if self._os == "Darwin":
            ag.hotkey("command", "shift", "3")
        else:
            ag.press("printscreen")

    def scroll_to_top(self) -> None:
        """Scroll to the very top of the page (wrist flick up gesture)."""
        if self._os == "Darwin":
            ag.hotkey("command", "up")
        else:
            ag.hotkey("ctrl", "home")

    def close_window(self) -> None:
        """Close the active window (two-hand clap gesture)."""
        if self._os == "Darwin":
            ag.hotkey("command", "w")
        elif self._os == "Windows":
            ag.hotkey("alt", "f4")
        else:
            ag.hotkey("alt", "f4")

    def rotate_cw(self) -> None:
        """Rotate clockwise — works in Preview (macOS) and image viewers."""
        if self._os == "Darwin":
            ag.hotkey("command", "r")           # Preview: rotate right
        else:
            ag.hotkey("ctrl", "r")              # common image viewer shortcut

    def rotate_ccw(self) -> None:
        """Rotate counter-clockwise."""
        if self._os == "Darwin":
            ag.hotkey("command", "shift", "r")  # Preview: rotate left
        else:
            ag.hotkey("ctrl", "shift", "r")

    def confirm(self) -> None:
        ag.press("enter")

    def lock_screen(self) -> None:
        if self._os == "Darwin":
            ag.hotkey("command", "control", "q")
        elif self._os == "Windows":
            ag.hotkey("win", "l")
        else:
            ag.hotkey("super", "l")

    def spotlight(self) -> None:
        """Open spotlight search (macOS) or Start (Windows)."""
        if self._os == "Darwin":
            ag.hotkey("command", "space")
        else:
            ag.press("win")

    def voice_assistant(self) -> None:
        if self._os == "Darwin":
            ag.hotkey("command", "space")   # Siri via Spotlight
        elif self._os == "Windows":
            ag.hotkey("win", "h")

    # ── General ───────────────────────────────────────────────────────────────

    def press(self, key: str) -> None:
        ag.press(key)

    def hotkey(self, *keys: str) -> None:
        ag.hotkey(*keys)

    def type_text(self, text: str, interval: float = 0.02) -> None:
        ag.typewrite(text, interval=interval)
