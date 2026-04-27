# core/camera.py
# ─────────────────────────────────────────────────────────────────────────────
# Webcam capture + raw frame delivery.
# Wraps OpenCV VideoCapture with sensible defaults.
# ─────────────────────────────────────────────────────────────────────────────

import cv2
import platform
import time
from config.settings import (
    CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, FLIP_HORIZONTAL
)


class Camera:
    """
    Thin wrapper around cv2.VideoCapture.

    Usage
    -----
    with Camera() as cam:
        while True:
            frame = cam.read()
            if frame is None:
                break
            cv2.imshow("Gesture Control", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    """

    def __init__(
        self,
        index: int = CAMERA_INDEX,
        width: int = FRAME_WIDTH,
        height: int = FRAME_HEIGHT,
        flip: bool = FLIP_HORIZONTAL,
    ):
        self.index = index
        self.width = width
        self.height = height
        self.flip = flip
        self._cap: cv2.VideoCapture | None = None

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    # macOS sends a permission popup on the FIRST attempt, which makes
    # VideoCapture fail immediately. We retry for up to PERMISSION_TIMEOUT
    # seconds to give the user time to click "OK" in the dialog.
    PERMISSION_TIMEOUT = 15   # seconds to wait for macOS permission dialog
    RETRY_INTERVAL    = 1.0

    def open(self) -> None:
        """
        Open the video capture device.
        On macOS the first call triggers the camera-permission dialog.
        We retry automatically until the permission is granted or
        PERMISSION_TIMEOUT seconds elapse.
        """
        _os = platform.system()
        deadline = time.time() + self.PERMISSION_TIMEOUT

        while True:
            self._cap = cv2.VideoCapture(self.index)
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

            if self._cap.isOpened():
                return   # success

            self._cap.release()

            if time.time() >= deadline:
                break

            if _os == "Darwin":
                remaining = int(deadline - time.time())
                print(
                    f"\n[Camera] Waiting for macOS camera permission… ({remaining}s left)"
                    "\n         ➜  System Settings → Privacy & Security → Camera"
                    "\n            → enable your Terminal app in the list\n"
                )
            time.sleep(self.RETRY_INTERVAL)

        # Final failure — raise with a clear, actionable message
        if _os == "Darwin":
            raise RuntimeError(
                "\n\n  ❌  Camera permission denied on macOS.\n\n"
                "  Fix:\n"
                "  1. Open:  System Settings → Privacy & Security → Camera\n"
                "  2. Find your terminal app (Terminal / iTerm2 / VS Code)\n"
                "  3. Toggle the switch ON\n"
                "  4. Re-run:  python main.py\n"
            )
        raise RuntimeError(
            f"Cannot open camera at index {self.index}. "
            "Check that no other application is using it and that "
            "camera permissions are granted."
        )

    def close(self) -> None:
        """Release the video capture device."""
        if self._cap and self._cap.isOpened():
            self._cap.release()
        cv2.destroyAllWindows()

    # ── Context manager ───────────────────────────────────────────────────────

    def __enter__(self) -> "Camera":
        self.open()
        return self

    def __exit__(self, *_) -> None:
        self.close()

    # ── Frame reading ─────────────────────────────────────────────────────────

    def read(self):
        """
        Read one frame from the webcam.

        Returns
        -------
        numpy.ndarray | None
            BGR frame, horizontally flipped if `self.flip` is True.
            Returns None if the read fails.
        """
        if self._cap is None or not self._cap.isOpened():
            return None
        ret, frame = self._cap.read()
        if not ret or frame is None:
            return None
        if self.flip:
            frame = cv2.flip(frame, 1)
        return frame

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    @property
    def actual_width(self) -> int:
        return int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH)) if self._cap else 0

    @property
    def actual_height(self) -> int:
        return int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) if self._cap else 0

    @property
    def fps(self) -> float:
        return self._cap.get(cv2.CAP_PROP_FPS) if self._cap else 0.0
