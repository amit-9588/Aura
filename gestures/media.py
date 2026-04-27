# gestures/media.py
# ─────────────────────────────────────────────────────────────────────────────
# Media control gesture handlers: play/pause, volume, skip, mute.
# ─────────────────────────────────────────────────────────────────────────────

from actions.keyboard import KeyboardController
from actions.volume import VolumeController


class MediaGestures:
    """
    Handles media playback and audio control gestures.
    """

    def __init__(self, keyboard: KeyboardController, volume: VolumeController):
        self.keyboard = keyboard
        self.volume = volume

    # ── Playback ──────────────────────────────────────────────────────────────

    def play_pause(self) -> None:
        """Toggle play/pause (Space key — works in most media players)."""
        self.keyboard.play_pause()

    def skip_forward(self) -> None:
        """Skip forward 10 seconds (L key)."""
        self.keyboard.skip_forward()

    def skip_backward(self) -> None:
        """Skip backward 10 seconds (J key)."""
        self.keyboard.skip_backward()

    # ── Volume ────────────────────────────────────────────────────────────────

    def volume_up(self) -> None:
        self.volume.up()

    def volume_down(self) -> None:
        self.volume.down()

    def volume_max(self) -> None:
        self.volume.max()

    def volume_min(self) -> None:
        self.volume.min()

    def mute(self) -> None:
        """Toggle mute state."""
        self.volume.toggle_mute()
