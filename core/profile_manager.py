import json
import os
from typing import Dict

class ProfileManager:
    """
    Loads app-specific gesture mappings from config/profiles.json
    and routes gestures dynamically based on the active macOS application.
    """

    def __init__(self, config_path: str = "config/profiles.json"):
        self.config_path = config_path
        self.profiles: Dict[str, Dict[str, str]] = {}
        self.load_profiles()

    def load_profiles(self):
        """Loads or reloads the profiles.json file."""
        if not os.path.exists(self.config_path):
            print(f"[WARN] Profile config not found at {self.config_path}")
            self.profiles = {"global": {}}
            return
            
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.profiles = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[ERROR] Invalid JSON in {self.config_path}: {e}")
            self.profiles = {"global": {}}

    def get_action(self, gesture: str, active_app: str) -> str:
        """
        Given a gesture name and the active application, return the mapped action.
        Falls back to 'global' profile if the app or gesture mapping doesn't exist.
        """
        if gesture == "idle" or gesture == "":
            return gesture

        # 1. Check if the active app has a specific mapping for this gesture
        app_profile = self.profiles.get(active_app, {})
        if gesture in app_profile:
            return app_profile[gesture]

        # 2. Fallback to global mapping
        global_profile = self.profiles.get("global", {})
        if gesture in global_profile:
            return global_profile[gesture]
            
        # 3. If no mapping exists, return the original gesture name
        return gesture
