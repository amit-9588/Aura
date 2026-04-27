from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QApplication
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QColor, QPalette

from config.gesture_map import GESTURE_LABELS

class FloatingHUD(QWidget):
    """
    A beautiful, borderless, click-through floating window that displays
    gesture names temporarily.
    """
    def __init__(self):
        super().__init__()
        
        # Make the window frameless, always on top, and click-through
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool |
            Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Layout and Label
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.label = QLabel("", self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("""
            QLabel {
                background-color: rgba(20, 20, 20, 220);
                color: white;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
                font-size: 22px;
                font-weight: bold;
                border-radius: 15px;
                padding: 10px 30px;
                border-left: 5px solid #00C878;
            }
        """)
        self.layout.addWidget(self.label)
        
        # Fade out timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.hide_hud)
        
        self.setWindowOpacity(0.0)
        self.hide()

    def show_gesture(self, gesture: str, active_app: str):
        """Called by the worker thread signal to display a gesture."""
        human_readable = GESTURE_LABELS.get(gesture, gesture.replace("_", " ").title())
        text = f"{human_readable}"
        if active_app and active_app != "Unknown":
            text = f"[{active_app}] {human_readable}"
            
        self.label.setText(text)
        
        # Position at bottom center of the screen
        screen = QApplication.primaryScreen().geometry()
        self.adjustSize()
        x = (screen.width() - self.width()) // 2
        y = screen.height() - 150
        self.move(x, y)
        
        # Show and reset fade
        self.setWindowOpacity(1.0)
        self.show()
        
        # Start timer to hide after 1.5 seconds
        self.timer.start(1500)

    def hide_hud(self):
        """Fades out and hides the HUD."""
        self.timer.stop()
        self.hide()
        
    def set_mode(self, is_active: bool):
        """Shows a temporary banner indicating if gestures are paused."""
        if is_active:
            self.label.setStyleSheet(self.label.styleSheet().replace("border-left: 5px solid #FF5050;", "border-left: 5px solid #00C878;"))
            self.show_gesture("toggle_mode", "")
        else:
            self.label.setStyleSheet(self.label.styleSheet().replace("border-left: 5px solid #00C878;", "border-left: 5px solid #FF5050;"))
            self.label.setText("Gestures Paused")
            self.setWindowOpacity(1.0)
            self.show()
            self.timer.start(2000)
