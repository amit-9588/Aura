# tests/test_actions.py
# ─────────────────────────────────────────────────────────────────────────────
# Unit tests for action modules (smoother, cooldown, math_utils).
# No actual mouse/keyboard events are fired — action calls are mocked.
# Run: python -m pytest tests/ -v
# ─────────────────────────────────────────────────────────────────────────────

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import time
import pytest
from unittest.mock import patch, MagicMock

from utils.smoother import Smoother, MultiSmoother
from utils.cooldown import Cooldown
from utils.math_utils import scale_to_screen, midpoint, angle_between, velocity


# ── Smoother ──────────────────────────────────────────────────────────────────

class TestSmoother:

    def test_single_sample_returned_as_is(self):
        s = Smoother(size=5)
        sx, sy = s.smooth(100.0, 200.0)
        assert sx == pytest.approx(100.0)
        assert sy == pytest.approx(200.0)

    def test_average_converges(self):
        s = Smoother(size=4)
        # Feed 4 samples: 0, 0, 100, 100 → average = 50
        s.smooth(0.0, 0.0)
        s.smooth(0.0, 0.0)
        s.smooth(100.0, 100.0)
        sx, sy = s.smooth(100.0, 100.0)
        assert sx == pytest.approx(50.0)
        assert sy == pytest.approx(50.0)

    def test_reset_clears_history(self):
        s = Smoother(size=3)
        s.smooth(50.0, 50.0)
        s.smooth(50.0, 50.0)
        s.reset()
        sx, sy = s.smooth(10.0, 10.0)
        assert sx == pytest.approx(10.0)
        assert sy == pytest.approx(10.0)

    def test_ready_only_after_full_buffer(self):
        s = Smoother(size=3)
        assert s.ready is False
        s.smooth(1, 1)
        s.smooth(1, 1)
        assert s.ready is False
        s.smooth(1, 1)
        assert s.ready is True

    def test_multismoother_separate_channels(self):
        ms = MultiSmoother(size=3)
        ms.smooth("ch1", 10.0, 10.0)
        ms.smooth("ch2", 90.0, 90.0)
        x1, _ = ms.smooth("ch1", 10.0, 10.0)
        x2, _ = ms.smooth("ch2", 90.0, 90.0)
        assert x1 < 50
        assert x2 > 50


# ── Cooldown ──────────────────────────────────────────────────────────────────

class TestCooldown:

    def test_first_call_always_ready(self):
        cd = Cooldown(delay=5.0)
        assert cd.ready("test") is True

    def test_second_call_blocked(self):
        cd = Cooldown(delay=5.0)
        cd.ready("test")
        assert cd.ready("test") is False

    def test_ready_after_delay(self):
        cd = Cooldown(delay=0.05)
        cd.ready("test")
        time.sleep(0.06)
        assert cd.ready("test") is True

    def test_per_gesture_custom_delay(self):
        cd = Cooldown(delay=10.0, gesture_delays={"fast": 0.01})
        cd.ready("fast")
        time.sleep(0.02)
        assert cd.ready("fast") is True

    def test_force_reset(self):
        cd = Cooldown(delay=100.0)
        cd.ready("gesture")
        assert cd.ready("gesture") is False
        cd.force_reset("gesture")
        assert cd.ready("gesture") is True

    def test_reset_all(self):
        cd = Cooldown(delay=100.0)
        cd.ready("a")
        cd.ready("b")
        cd.reset_all()
        assert cd.ready("a") is True
        assert cd.ready("b") is True

    def test_time_remaining_decreases(self):
        cd = Cooldown(delay=1.0)
        cd.ready("g")
        r1 = cd.time_remaining("g")
        time.sleep(0.05)
        r2 = cd.time_remaining("g")
        assert r2 < r1


# ── Math utils ────────────────────────────────────────────────────────────────

class TestMathUtils:

    def test_scale_to_screen_centre(self):
        sx, sy = scale_to_screen(
            norm_x=0.5, norm_y=0.5,
            screen_w=1920, screen_h=1080,
            frame_w=640, frame_h=480,
            margin=100
        )
        assert sx == pytest.approx(960, abs=20)
        assert sy == pytest.approx(540, abs=20)

    def test_scale_to_screen_top_left(self):
        sx, sy = scale_to_screen(
            norm_x=0.0, norm_y=0.0,
            screen_w=1920, screen_h=1080,
            frame_w=640, frame_h=480,
            margin=0
        )
        assert sx == 0
        assert sy == 0

    def test_midpoint(self):
        p1 = (0.0, 0.0, 0.0)
        p2 = (1.0, 1.0, 0.0)
        mx, my = midpoint(p1, p2)
        assert mx == pytest.approx(0.5)
        assert my == pytest.approx(0.5)

    def test_angle_right(self):
        p1 = (0.0, 0.0, 0.0)
        p2 = (1.0, 0.0, 0.0)
        assert angle_between(p1, p2) == pytest.approx(0.0)

    def test_velocity_zero_dt(self):
        p = (0.5, 0.5, 0.0)
        vx, vy = velocity(p, p, dt=0)
        assert vx == 0.0
        assert vy == 0.0

    def test_velocity_right(self):
        p1 = (0.0, 0.5, 0.0)
        p2 = (0.1, 0.5, 0.0)
        vx, vy = velocity(p1, p2, dt=1.0)
        assert vx == pytest.approx(0.1)
        assert vy == pytest.approx(0.0)


# ── MouseController (mocked) ──────────────────────────────────────────────────

class TestMouseControllerMocked:

    @patch("pyautogui.moveTo")
    def test_move_calls_pyautogui(self, mock_move):
        from actions.mouse import MouseController
        mc = MouseController()
        mc.move(500, 300)
        mock_move.assert_called_once_with(500, 300, duration=0)

    @patch("pyautogui.click")
    def test_left_click(self, mock_click):
        from actions.mouse import MouseController
        mc = MouseController()
        mc.left_click()
        mock_click.assert_called_once()

    @patch("pyautogui.scroll")
    def test_scroll_up(self, mock_scroll):
        from actions.mouse import MouseController
        mc = MouseController()
        mc.scroll_up(3)
        mock_scroll.assert_called_once_with(3)


# ── VolumeController (mocked for non-Windows) ────────────────────────────────

class TestVolumeController:

    @patch("subprocess.run")
    def test_set_volume_called(self, mock_run):
        """Just check it doesn't crash on macOS/Linux."""
        mock_run.return_value = MagicMock(stdout="50\n", returncode=0)
        from actions.volume import VolumeController
        vc = VolumeController()
        # Should not raise
        try:
            vc.set(70)
        except Exception as e:
            pytest.fail(f"VolumeController.set raised: {e}")
