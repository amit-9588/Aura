# utils/math_utils.py
# ─────────────────────────────────────────────────────────────────────────────
# Pure math helpers — distances, angles, finger-state detection.
# No side-effects; safe to import anywhere.
# ─────────────────────────────────────────────────────────────────────────────

import math
from typing import List, Tuple


# ── Type alias ────────────────────────────────────────────────────────────────
Landmark = Tuple[float, float, float]   # (x, y, z)  normalised 0-1


# ── Distance & Geometry ───────────────────────────────────────────────────────

def distance(p1: Landmark, p2: Landmark) -> float:
    """Euclidean distance between two (x, y) landmarks (z ignored)."""
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def midpoint(p1: Landmark, p2: Landmark) -> Tuple[float, float]:
    """Return the midpoint between two 2D points."""
    return ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)


def angle_between(p1: Landmark, p2: Landmark) -> float:
    """Angle (degrees) of the vector from p1 → p2, measured from +X axis."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.degrees(math.atan2(dy, dx))


def velocity(prev: Landmark, curr: Landmark, dt: float = 1.0) -> Tuple[float, float]:
    """
    Velocity vector (vx, vy) between two positions.
    dt defaults to 1 frame; pass real elapsed seconds for physical units.
    """
    if dt == 0:
        return (0.0, 0.0)
    return ((curr[0] - prev[0]) / dt, (curr[1] - prev[1]) / dt)


# ── Finger State Detection ────────────────────────────────────────────────────

def is_finger_up(landmarks: List[Landmark], finger_tip: int, finger_pip: int) -> bool:
    """
    True if a finger is extended.
    Works by checking whether the tip is ABOVE (smaller y) the PIP joint.
    MediaPipe landmark y increases downward, so tip_y < pip_y = extended.
    """
    return landmarks[finger_tip][1] < landmarks[finger_pip][1]


def fingers_up(landmarks: List[Landmark]) -> List[int]:
    """
    Returns [thumb, index, middle, ring, pinky] — 1 if extended, 0 if folded.

    Thumb uses x-axis comparison (opens sideways to the left for a right hand).
    All other fingers compare y-axis (tip above pip = extended).

    Landmark indices (MediaPipe):
        Thumb:  4(tip), 3(ip), 2(mcp), 1(cmc)
        Index:  8(tip), 6(pip)
        Middle: 12(tip), 10(pip)
        Ring:   16(tip), 14(pip)
        Pinky:  20(tip), 18(pip)
    """
    if not landmarks or len(landmarks) < 21:
        return [0, 0, 0, 0, 0]

    f = []

    # Thumb — compare x (tip left of IP joint for a right hand facing camera)
    f.append(1 if landmarks[4][0] < landmarks[3][0] else 0)

    # Four fingers — compare y
    for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        f.append(1 if is_finger_up(landmarks, tip, pip) else 0)

    return f


def is_pinching(landmarks: List[Landmark], tip_a: int, tip_b: int,
                threshold: float = 0.05) -> bool:
    """
    True when two fingertips are closer than `threshold`.
    Scale-invariant: Normalizes pinch distance by the hand's overall size 
    (distance from wrist to middle finger MCP) so pinches work identically 
    whether the hand is close to or far from the camera.
    """
    pinch_dist = distance(landmarks[tip_a], landmarks[tip_b])
    
    # Hand scale: wrist (0) to middle finger MCP (9)
    hand_scale = distance(landmarks[0], landmarks[9])
    
    if hand_scale < 0.001:  # Avoid division by zero
        return False
        
    normalized_dist = pinch_dist / hand_scale
    
    # The old absolute thresholds were around 0.04-0.05.
    # A natural normalized pinch distance is ~0.20 - 0.30.
    # We multiply the config threshold by 6.0 to maintain backward 
    # compatibility with the user's existing settings.py values.
    return normalized_dist < (threshold * 6.0)


def hand_openness(landmarks: List[Landmark]) -> float:
    """
    Returns a rough 0→1 openness score based on average tip-to-wrist distance.
    0 = fully closed fist, 1 = fully open palm.
    """
    wrist = landmarks[0]
    tips = [landmarks[i] for i in [4, 8, 12, 16, 20]]
    avg_dist = sum(distance(wrist, t) for t in tips) / len(tips)
    # Normalise: experimentally ~0.15 = fist, ~0.40 = open palm (normalised coords)
    return min(max((avg_dist - 0.10) / 0.30, 0.0), 1.0)


def wrist_rotation_angle(landmarks: List[Landmark]) -> float:
    """
    Approximate wrist rotation by the angle of the line from wrist(0) → middle_mcp(9).
    Returns degrees; 0° = hand pointing straight up.
    """
    wrist = landmarks[0]
    mid_mcp = landmarks[9]
    return angle_between(wrist, mid_mcp) - (-90)   # offset so upright = 0


def scale_to_screen(
    norm_x: float, norm_y: float,
    screen_w: int, screen_h: int,
    frame_w: int, frame_h: int,
    margin: int = 100,
) -> Tuple[int, int]:
    """
    Convert a normalised (0-1) landmark coordinate to screen pixel coordinates,
    using a reduced 'active zone' (margin cropped from each side of frame).
    """
    # Active zone boundaries in normalised space
    active_w = frame_w - 2 * margin
    active_h = frame_h - 2 * margin
    px = norm_x * frame_w
    py = norm_y * frame_h
    # Clamp and remap to active zone
    px = max(margin, min(frame_w - margin, px)) - margin
    py = max(margin, min(frame_h - margin, py)) - margin
    sx = int(px / active_w * screen_w)
    sy = int(py / active_h * screen_h)
    return (sx, sy)
