# core/hand_detector.py
# ─────────────────────────────────────────────────────────────────────────────
# MediaPipe hand detection wrapper.
# Extracts 21 normalised landmarks per hand from each video frame.
# ─────────────────────────────────────────────────────────────────────────────

import cv2
import mediapipe as mp
from typing import List, Tuple, Optional
from config.settings import MAX_HANDS, DETECTION_CONFIDENCE, TRACKING_CONFIDENCE


# Type alias: one landmark is (x, y, z) all normalised 0→1
Landmark = Tuple[float, float, float]


class HandDetector:
    """
    Detects one or two hands in a BGR frame using Google MediaPipe.

    Attributes
    ----------
    results : mediapipe results object | None
        Last raw MediaPipe result; available after calling find_hands().
    """

    def __init__(
        self,
        max_hands: int = MAX_HANDS,
        detection_confidence: float = DETECTION_CONFIDENCE,
        tracking_confidence: float = TRACKING_CONFIDENCE,
        draw: bool = True,
    ):
        self.max_hands = max_hands
        self.draw = draw

        self._mp_hands = mp.solutions.hands
        self._mp_draw  = mp.solutions.drawing_utils
        self._draw_style = mp.solutions.drawing_styles

        self.hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.results = None

    # ── Main processing ───────────────────────────────────────────────────────

    def find_hands(self, frame) -> "frame":
        """
        Process a BGR frame, optionally draw landmarks on it, and store results.

        Parameters
        ----------
        frame : numpy.ndarray  (BGR)
            Raw webcam frame.

        Returns
        -------
        numpy.ndarray
            Same frame with landmark skeleton drawn (if self.draw=True).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False          # minor performance hint
        self.results = self.hands.process(rgb)
        rgb.flags.writeable = True

        if self.draw and self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                self._mp_draw.draw_landmarks(
                    frame,
                    hand_lms,
                    self._mp_hands.HAND_CONNECTIONS,
                    self._draw_style.get_default_hand_landmarks_style(),
                    self._draw_style.get_default_hand_connections_style(),
                )
        return frame

    # ── Landmark extraction ───────────────────────────────────────────────────

    def get_landmarks(self, hand_index: int = 0) -> List[Landmark]:
        """
        Return the 21 landmarks for the hand at `hand_index`.

        Returns
        -------
        list of (x, y, z) tuples, normalised 0→1.
        Empty list if no hand is detected.
        """
        if (
            self.results is None
            or not self.results.multi_hand_landmarks
            or hand_index >= len(self.results.multi_hand_landmarks)
        ):
            return []

        hand = self.results.multi_hand_landmarks[hand_index]
        return [(lm.x, lm.y, lm.z) for lm in hand.landmark]

    def get_all_hands_landmarks(self) -> List[List[Landmark]]:
        """Return landmarks for ALL detected hands (up to max_hands)."""
        if not self.results or not self.results.multi_hand_landmarks:
            return []
        return [
            [(lm.x, lm.y, lm.z) for lm in hand.landmark]
            for hand in self.results.multi_hand_landmarks
        ]

    def get_handedness(self, hand_index: int = 0) -> Optional[str]:
        """
        Return 'Left' or 'Right' for the detected hand (from MediaPipe's perspective,
        which is mirrored when the camera is flipped).
        Returns None if no hand found.
        """
        if (
            not self.results
            or not self.results.multi_handedness
            or hand_index >= len(self.results.multi_handedness)
        ):
            return None
        return self.results.multi_handedness[hand_index].classification[0].label

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def hand_count(self) -> int:
        """Number of hands currently detected (0, 1, or 2)."""
        if not self.results or not self.results.multi_hand_landmarks:
            return 0
        return len(self.results.multi_hand_landmarks)

    @property
    def hand_detected(self) -> bool:
        return self.hand_count > 0

    def __del__(self):
        self.hands.close()
