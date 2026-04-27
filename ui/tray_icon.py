from PyQt6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QStyle
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import pyqtSignal

class TrayIcon(QSystemTrayIcon):
    """
    Menu bar icon for macOS to control the background gesture application.
    """
    
    # Signal emitted when user clicks Pause/Resume
    signal_toggle_mode = pyqtSignal()
    # Signal emitted when user clicks Quit
    signal_quit = pyqtSignal()

    def __init__(self, system_gestures, parent=None):
        super().__init__(parent)
        self.system = system_gestures
        
        # Load a standard system icon
        icon = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.setIcon(icon)
        self.setToolTip("Gesture Control System")
        
        self.menu = QMenu()
        
        self.pause_action = QAction("Pause Gestures", self)
        self.pause_action.triggered.connect(self.toggle_pause)
        self.menu.addAction(self.pause_action)
        
        self.menu.addSeparator()
        
        self.quit_action = QAction("Quit", self)
        self.quit_action.triggered.connect(self.signal_quit.emit)
        self.menu.addAction(self.quit_action)
        
        self.setContextMenu(self.menu)

    def toggle_pause(self):
        """Toggles the system gesture mode and updates the menu text."""
        self.signal_toggle_mode.emit()
        self.update_menu_text()
        
    def update_menu_text(self):
        """Updates the text based on current state."""
        if self.system.gesture_mode_active:
            self.pause_action.setText("Pause Gestures")
        else:
            self.pause_action.setText("Resume Gestures")
