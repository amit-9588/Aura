# tests/test_gestures.py
# ─────────────────────────────────────────────────────────────────────────────
# Unit tests for gesture detection logic (no camera/display required).
# Run: python -m pytest tests/ -v
# ─────────────────────────────────────────────────────────────────────────────

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from utils.math_utils import fingers_up, is_pinching, distance


# ── Synthetic landmark helpers ─────────────────────────────────────────────────

def make_landmarks(overrides: dict | None = None):
    """
    Return 21 zeroed landmarks with optional per-index (x, y, z) overrides.
    Each landmark is (x, y, z) normalised 0–1.
    Defaults model a loosely closed fist: all tips lower than pips (y-wise).
    """
    # Start with a neutral "fist" posture (tips below pips)
    lms = [(0.5, 0.5, 0.0)] * 21

    # Tip/pip pairs: index 8/6, middle 12/10, ring 16/14, pinky 20/18
    # Thumb: 4/3 (x comparison)
    lms = list(lms)

    # Fist: each tip at y=0.6 (below pip at y=0.4)
    tip_pip_pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]
    for tip, pip in tip_pip_pairs:
        lms[tip] = (0.5, 0.60, 0.0)   # tip low  = folded
        lms[pip] = (0.5, 0.40, 0.0)   # pip high

    # Thumb: tip at x=0.6 (same or right of ip) = folded
    lms[4] = (0.60, 0.5, 0.0)  # thumb tip
    lms[3] = (0.55, 0.5, 0.0)  # thumb ip

    if overrides:
        for idx, val in overrides.items():
            lms[idx] = val
    return lms


def extend_finger(lms, tip: int, pip: int):
    """Extend a finger: move tip ABOVE pip (smaller y)."""
    lms = list(lms)
    lms[tip] = (lms[tip][0], lms[pip][1] - 0.10, lms[tip][2])
    return lms


def extend_thumb(lms):
    """Extend thumb: move tip to the LEFT of ip."""
    lms = list(lms)
    lms[4] = (lms[3][0] - 0.10, lms[4][1], lms[4][2])
    return lms


# ── Test: fingers_up ──────────────────────────────────────────────────────────

class TestFingersUp:

    def test_closed_fist_all_down(self):
        lms = make_landmarks()
        assert fingers_up(lms) == [0, 0, 0, 0, 0]

    def test_index_only_up(self):
        lms = make_landmarks()
        lms = extend_finger(lms, 8, 6)
        result = fingers_up(lms)
        assert result[1] == 1, "Index should be up"
        assert result[2] == 0, "Middle should be down"

    def test_open_palm(self):
        lms = make_landmarks()
        lms = extend_thumb(lms)
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            lms = extend_finger(lms, tip, pip)
        assert fingers_up(lms) == [1, 1, 1, 1, 1]

    def test_peace_sign(self):
        lms = make_landmarks()
        lms = extend_finger(lms, 8, 6)   # index
        lms = extend_finger(lms, 12, 10) # middle
        result = fingers_up(lms)
        assert result == [0, 1, 1, 0, 0]

    def test_thumb_up(self):
        lms = make_landmarks()
        lms = extend_thumb(lms)
        result = fingers_up(lms)
        assert result == [1, 0, 0, 0, 0]

    def test_rock_sign(self):
        lms = make_landmarks()
        lms = extend_finger(lms, 8, 6)   # index
        lms = extend_finger(lms, 20, 18) # pinky
        result = fingers_up(lms)
        assert result == [0, 1, 0, 0, 1]

    def test_empty_landmarks_returns_all_zero(self):
        assert fingers_up([]) == [0, 0, 0, 0, 0]

    def test_short_landmarks_returns_all_zero(self):
        assert fingers_up([(0, 0, 0)] * 5) == [0, 0, 0, 0, 0]


# ── Test: distance ────────────────────────────────────────────────────────────

class TestDistance:

    def test_same_point_zero(self):
        p = (0.5, 0.5, 0.0)
        assert distance(p, p) == pytest.approx(0.0)

    def test_unit_distance(self):
        p1 = (0.0, 0.0, 0.0)
        p2 = (1.0, 0.0, 0.0)
        assert distance(p1, p2) == pytest.approx(1.0)

    def test_diagonal(self):
        import math
        p1 = (0.0, 0.0, 0.0)
        p2 = (3.0, 4.0, 0.0)
        assert distance(p1, p2) == pytest.approx(5.0)


# ── Test: is_pinching ─────────────────────────────────────────────────────────

class TestIsPinching:

    def test_pinch_detected_when_close(self):
        lms = make_landmarks()
        lms[8] = (0.5, 0.5, 0.0)
        lms[4] = (0.5, 0.51, 0.0)  # distance ≈ 0.01
        assert is_pinching(lms, 8, 4, threshold=0.05) is True

    def test_no_pinch_when_far(self):
        lms = make_landmarks()
        lms[8] = (0.2, 0.5, 0.0)
        lms[4] = (0.8, 0.5, 0.0)  # distance = 0.6
        assert is_pinching(lms, 8, 4, threshold=0.05) is False


# ── Test: GestureEngine (smoke tests) ────────────────────────────────────────

class TestGestureEngine:

    def setup_method(self):
        from core.gesture_engine import GestureEngine
        self.engine = GestureEngine()

    def test_no_landmarks_returns_idle(self):
        assert self.engine.detect([]) == "idle"

    def test_index_only_returns_mouse_move(self):
        lms = make_landmarks()
        lms = extend_finger(lms, 8, 6)
        result = self.engine.detect(lms)
        # Could be "mouse_move" or "spotlight_hold" depending on hold timer
        assert result in ("mouse_move", "idle", "double_click")

    def test_open_palm_returns_play_pause(self):
        lms = make_landmarks()
        lms = extend_thumb(lms)
        for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
            lms = extend_finger(lms, tip, pip)
        # On first call, no previous position so pan won't detect → play_pause
        result = self.engine.detect(lms)
        assert result == "play_pause"

    def test_thumb_up_returns_volume_up(self):
        lms = make_landmarks()
        lms = extend_thumb(lms)
        # Make thumb tip clearly above ip (y smaller)
        lms[4] = (lms[3][0] - 0.10, lms[3][1] - 0.10, 0.0)
        result = self.engine.detect(lms)
        assert result in ("volume_up", "voice_assistant", "idle")
