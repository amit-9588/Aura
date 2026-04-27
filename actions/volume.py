# actions/volume.py
# ─────────────────────────────────────────────────────────────────────────────
# System volume control.
# Windows → pycaw (COM-based, precise dB control)
# macOS   → osascript AppleScript commands
# Linux   → amixer / pactl via subprocess
# ─────────────────────────────────────────────────────────────────────────────

import platform
import subprocess
from config.settings import VOLUME_STEP

_OS = platform.system()


# ── Windows (pycaw) ────────────────────────────────────────────────────────────
if _OS == "Windows":
    try:
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
        from comtypes import CLSCTX_ALL
        import ctypes

        _devices = AudioUtilities.GetSpeakers()
        _interface = _devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        _volume = _interface.QueryInterface(IAudioEndpointVolume)
        _PYCAW_OK = True
    except Exception:
        _PYCAW_OK = False
else:
    _PYCAW_OK = False


def _get_volume_windows() -> int:
    """Returns current master volume 0–100 on Windows."""
    if _PYCAW_OK:
        return int(_volume.GetMasterVolumeLevelScalar() * 100)
    return 50


def _set_volume_windows(level: int) -> None:
    if _PYCAW_OK:
        _volume.SetMasterVolumeLevelScalar(max(0, min(100, level)) / 100.0, None)


# ── macOS (osascript) ─────────────────────────────────────────────────────────
def _get_volume_macos() -> int:
    result = subprocess.run(
        ["osascript", "-e", "output volume of (get volume settings)"],
        capture_output=True, text=True
    )
    try:
        return int(result.stdout.strip())
    except ValueError:
        return 50


def _set_volume_macos(level: int) -> None:
    level = max(0, min(100, level))
    subprocess.run(["osascript", "-e", f"set volume output volume {level}"])


def _mute_macos(state: bool) -> None:
    val = "true" if state else "false"
    subprocess.run(["osascript", "-e", f"set volume output muted {val}"])


# ── Linux (amixer) ────────────────────────────────────────────────────────────
def _set_volume_linux(level: int) -> None:
    level = max(0, min(100, level))
    subprocess.run(["amixer", "-q", "sset", "Master", f"{level}%"])


def _get_volume_linux() -> int:
    result = subprocess.run(
        ["amixer", "sget", "Master"],
        capture_output=True, text=True
    )
    for line in result.stdout.splitlines():
        if "%" in line:
            start = line.index("[") + 1
            end = line.index("%")
            try:
                return int(line[start:end])
            except ValueError:
                pass
    return 50


# ── Public API ────────────────────────────────────────────────────────────────

class VolumeController:
    """Unified cross-platform volume control."""

    def get(self) -> int:
        """Return current volume 0–100."""
        if _OS == "Windows":   return _get_volume_windows()
        if _OS == "Darwin":    return _get_volume_macos()
        return _get_volume_linux()

    def set(self, level: int) -> None:
        """Set absolute volume 0–100."""
        if _OS == "Windows":   _set_volume_windows(level)
        elif _OS == "Darwin":  _set_volume_macos(level)
        else:                  _set_volume_linux(level)

    def up(self, step: int = VOLUME_STEP) -> None:
        self.set(self.get() + step)

    def down(self, step: int = VOLUME_STEP) -> None:
        self.set(self.get() - step)

    def max(self) -> None:
        self.set(100)

    def min(self) -> None:
        self.set(0)

    def mute(self) -> None:
        if _OS == "Darwin":
            _mute_macos(True)
        elif _OS == "Windows" and _PYCAW_OK:
            _volume.SetMute(1, None)
        else:
            subprocess.run(["amixer", "-q", "sset", "Master", "toggle"])

    def unmute(self) -> None:
        if _OS == "Darwin":
            _mute_macos(False)
        elif _OS == "Windows" and _PYCAW_OK:
            _volume.SetMute(0, None)
        else:
            subprocess.run(["amixer", "-q", "sset", "Master", "unmute"])

    def toggle_mute(self) -> None:
        if _OS == "Windows" and _PYCAW_OK:
            current = _volume.GetMute()
            _volume.SetMute(not current, None)
        elif _OS == "Darwin":
            result = subprocess.run(
                ["osascript", "-e", "output muted of (get volume settings)"],
                capture_output=True, text=True
            )
            muted = result.stdout.strip() == "true"
            _mute_macos(not muted)
        else:
            subprocess.run(["amixer", "-q", "sset", "Master", "toggle"])
