# utils/smoother.py
# ─────────────────────────────────────────────────────────────────────────────
# Smooths jittery finger/hand position data using a rolling average.
# ─────────────────────────────────────────────────────────────────────────────

from collections import deque
from typing import Tuple


class Smoother:
    """
    Adaptive Exponential Moving Average (EMA) smoother for (x, y) positions.
    Provides better ergonomics than a rolling average by reducing jitter when 
    the hand is still, but remaining responsive when the hand moves quickly.
    """

    def __init__(self, size: int = 5):
        # 'size' parameter kept for backward compatibility with navigation.py
        # We map it to a base alpha. Larger size = more smoothing (smaller alpha)
        self.base_alpha = max(0.05, 1.0 / (size + 1))
        self.prev_x = None
        self.prev_y = None

    def smooth(self, x: float, y: float) -> Tuple[float, float]:
        """
        Feed a new (x, y) sample and return the smoothed value using adaptive EMA.
        """
        if self.prev_x is None or self.prev_y is None:
            self.prev_x = x
            self.prev_y = y
            return x, y

        # Calculate velocity (distance moved since last frame)
        dx = x - self.prev_x
        dy = y - self.prev_y
        velocity = (dx**2 + dy**2)**0.5

        # Adaptive alpha: increase alpha (less smoothing) when moving fast
        # Decrease alpha (more smoothing) when moving slow to kill jitter
        adaptive_alpha = min(1.0, self.base_alpha + (velocity * 0.01))

        smoothed_x = adaptive_alpha * x + (1 - adaptive_alpha) * self.prev_x
        smoothed_y = adaptive_alpha * y + (1 - adaptive_alpha) * self.prev_y

        self.prev_x = smoothed_x
        self.prev_y = smoothed_y

        return smoothed_x, smoothed_y

    def reset(self) -> None:
        """Clear history (call when hand disappears from frame)."""
        self.prev_x = None
        self.prev_y = None

    @property
    def ready(self) -> bool:
        """True once initialized."""
        return self.prev_x is not None


class MultiSmoother:
    """
    Convenience wrapper: manages one Smoother per named landmark/channel.
    Usage:
        ms = MultiSmoother(size=5)
        sx, sy = ms.smooth("index_tip", raw_x, raw_y)
    """

    def __init__(self, size: int = 5):
        self._smoothers: dict = {}
        self._size = size

    def smooth(self, key: str, x: float, y: float) -> Tuple[float, float]:
        if key not in self._smoothers:
            self._smoothers[key] = Smoother(self._size)
        return self._smoothers[key].smooth(x, y)

    def reset(self, key: str | None = None) -> None:
        """Reset one channel or all channels (key=None)."""
        if key is None:
            for s in self._smoothers.values():
                s.reset()
        elif key in self._smoothers:
            self._smoothers[key].reset()
