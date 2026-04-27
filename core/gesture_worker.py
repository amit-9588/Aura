import time
import cv2
from PyQt6.QtCore import QThread, pyqtSignal

from config.settings import FPS_TARGET, SHOW_DEBUG_OVERLAY
from core.camera import Camera
from core.hand_detector import HandDetector

class GestureWorker(QThread):
    """
    Background thread running the gesture detection loop.
    Emits signals to the PyQt GUI when a gesture occurs.
    """
    
    # Signals to communicate with the GUI (Main Thread)
    # emit(gesture_name, active_app)
    signal_gesture = pyqtSignal(str, str)
    # emit(is_gesture_mode_active)
    signal_mode_changed = pyqtSignal(bool)
    
    def __init__(self, engine, app_tracker, profile_manager, nav, system, dispatch_func, draw_layer):
        super().__init__()
        self.engine = engine
        self.app_tracker = app_tracker
        self.profile_manager = profile_manager
        self.nav = nav
        self.system = system
        self.dispatch_func = dispatch_func
        self.draw_layer = draw_layer
        self.running = False
        
        # Track state to avoid spamming the UI with the same signal
        self._last_emitted_gesture = None
        self._last_mode = None

    def run(self):
        self.running = True
        frame_interval = 1.0 / FPS_TARGET
        
        self.app_tracker.start()
        
        # Initialize camera and detector inside the thread
        with Camera() as cam:
            detector = HandDetector(draw=SHOW_DEBUG_OVERLAY)
            
            while self.running:
                t_start = time.time()
                
                frame = cam.read()
                if frame is None:
                    time.sleep(0.1)
                    continue

                # ── Hand detection ─────────────────────────────────────────────
                frame = detector.find_hands(frame)
                landmarks = detector.get_landmarks(0)
                all_hands = detector.get_all_hands_landmarks()

                # ── Gesture recognition ────────────────────────────────────────
                raw_gesture = self.engine.detect(landmarks, all_hands if len(all_hands) > 1 else None)

                # ── Profile routing ────────────────────────────────────────────
                active_app = self.app_tracker.active_app
                gesture = self.profile_manager.get_action(raw_gesture, active_app)

                # ── Dispatch action ────────────────────────────────────────────
                if gesture == "mouse_move" and landmarks:
                    self.nav.move_mouse(landmarks)
                elif gesture == "air_draw" and landmarks:
                    pass
                elif gesture != "idle":
                    self.dispatch_func(gesture, landmarks, all_hands)
                    
                # ── Signal UI ──────────────────────────────────────────────────
                # Emit gesture name if it's a discrete action (not mouse_move/idle)
                if gesture not in ("idle", "mouse_move", "air_draw", "brightness_ctrl"):
                    if gesture != self._last_emitted_gesture:
                        self.signal_gesture.emit(gesture, active_app)
                        self._last_emitted_gesture = gesture
                else:
                    self._last_emitted_gesture = None
                    
                # Emit mode change if toggled
                current_mode = self.system.gesture_mode_active
                if current_mode != self._last_mode:
                    self.signal_mode_changed.emit(current_mode)
                    self._last_mode = current_mode

                # ── Air draw (hidden overlay handling if needed) ───────────────
                # If draw mode is active, it still manages its internal canvas, 
                # though we don't show the OpenCV window anymore.
                if self.draw_layer.active and landmarks:
                    self.draw_layer.draw(frame, landmarks)
                    
                # ── FPS throttle ───────────────────────────────────────────────
                elapsed = time.time() - t_start
                sleep_t = frame_interval - elapsed
                if sleep_t > 0:
                    time.sleep(sleep_t)

        self.app_tracker.stop()

    def stop(self):
        self.running = False
        self.wait()
