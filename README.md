# ✋ Aura (formerly Gesture Control System)

A real-time, camera-based gesture control system for your laptop.  
Control your mouse, media, volume, brightness, and more — **no extra hardware, just your webcam and Python**. Aura runs completely invisibly in the background with a beautiful, seamless macOS floating HUD and Menu Bar integration.

```text
Webcam → MediaPipe (21 landmarks) → Aura Gesture Engine → Action Dispatcher → OS
```

---

## 🚀 Quick Start

```bash
# 1. Clone / navigate to the project folder
cd Aura

# 2. Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate.bat     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run Aura in the background
python main.py
```

Look for the **Aura icon** in your macOS Menu Bar to pause gestures or quit the app.

---

## 🧠 How the Gestures Work Under the Hood

This section explains the exact mathematical rules and logic the `GestureEngine` uses to detect each gesture, and what actions are executed on your computer. All gestures start by extracting **21 3D landmarks** from your hand using MediaPipe. 

### 🖱 Navigation & Mouse Control

#### 1. Mouse Movement
* **Rule:** Only the **Index Finger** is up. 
* **Mechanics:** The X and Y coordinates of the index finger tip are captured. We run these coordinates through an **Adaptive Exponential Moving Average (EMA)** to eliminate webcam jitter, then map them to your screen's resolution.

#### 2. Left Click
* **Rule:** Index Finger + Thumb are "pinched" together.
* **Mechanics:** Calculates the scale-invariant distance between the thumb and the index finger. If the distance is below the threshold, it fires a left click.

#### 3. Right Click
* **Rule:** Middle Finger + Thumb pinched.
* **Mechanics:** Similar to left click, but measures the distance between the thumb and the middle finger tip.

#### 4. Double Click
* **Rule:** Index finger is up, and you perform a **fast downward flick**.
* **Mechanics:** Compares the index finger's Y-position in the current frame to the previous frame. If the downward velocity exceeds the threshold, it fires a double click.

#### 5. Scroll Up / Scroll Down
* **Rule:** Ring Finger + Thumb pinched together.
* **Mechanics:** Once the pinch is locked in, the engine tracks the Y-velocity of your whole hand. Moving your hand up triggers `scroll_up`, moving it down triggers `scroll_down`.

### 🔊 Media & Brightness

#### 6. Volume Control (Up / Down)
* **Rule:** Only the **Thumb** is up.
* **Mechanics:** Compares the Y-coordinate of the thumb tip to the thumb joint. If the tip is higher, it's "Thumb Up" (Volume Up). If lower, it's "Thumb Down" (Volume Down). 

#### 7. Play / Pause
* **Rule:** **Open Palm** (All 5 fingers up).
* **Mechanics:** If all fingers are straight up and the hand is relatively still, it presses the `Spacebar`.

#### 8. Mute ("Shh" Gesture)
* **Rule:** Index finger only, pointing sideways near the bottom of the camera frame.
* **Mechanics:** Checks if the index finger tip's Y-coordinate is roughly equal to the wrist's Y-coordinate. If it's in the lower half of the screen, it triggers the `M` key.

#### 9. Brightness (Hand-Height Mapping)
* **Rule:** 3 Fingers Up (Index, Middle, Ring).
* **Mechanics:** When held stable, the Y-position of your wrist is mapped from 0% (bottom of camera) to 100% (top of camera). Raising your hand makes the screen brighter.

### 💻 System & Advanced Actions

#### 10. Screenshot
* **Rule:** **Closed Fist** held completely still for 2 seconds.
* **Mechanics:** If all 5 fingers are curled down, a timer starts. If the pose is maintained for `2.0` seconds without moving, it triggers `Cmd + Shift + 3` (Mac) or `PrintScreen` (Windows).

#### 11. Lock Screen
* **Rule:** **Rock Sign** 🤘 (Index and Pinky up).
* **Mechanics:** Triggers `Cmd + Ctrl + Q` on Mac or `Win + L` on Windows.

#### 12. Zoom In / Zoom Out
* **Rule:** **Two Hands** visible on camera.
* **Mechanics:** Tracks the distance between your left wrist and right wrist. If the distance increases, it fires `Cmd + =` (Zoom In). If it decreases, it fires `Cmd + -` (Zoom Out).

#### 13. Close Window (Two-Hand Clap)
* **Rule:** Two hands visible, brought very close together.
* **Mechanics:** If the distance between the two wrists drops below the threshold, it fires `Cmd + W` (Mac) or `Alt + F4` (Windows).

#### 14. Scroll to Top (Wrist Flick)
* **Rule:** Closed fist, flicked rapidly upward.
* **Mechanics:** Tracks the Y-velocity of the wrist while in a fist. If a strong upward velocity is detected, it triggers `Cmd + Up Arrow`.

#### 15. Rotate Image
* **Rule:** Closed fist, twist your wrist.
* **Mechanics:** Calculates the rotation angle of the wrist. If the angle changes significantly clockwise or counter-clockwise, it triggers the system rotate shortcuts.

#### 16. Spotlight / Windows Search
* **Rule:** Index finger pointing, held completely still for 1 second.
* **Mechanics:** Triggers `Cmd + Space` (Mac) or the `Windows Key`.

#### 17. Confirm (Enter Key)
* **Rule:** **"OK" Sign** 👌.
* **Mechanics:** Index tip and thumb tip are pinched together, but the Middle, Ring, and Pinky fingers must be strictly up. Presses `Enter`.

### 🎨 Special Modes

#### 18. Air Drawing Mode
* **Rule:** **Peace Sign** ✌️ held still for 1.5 seconds.
* **Mechanics:** Toggles a special draw mode. Pointing your index finger records coordinates and paints a colored trail on a hidden canvas.

#### 19. Pause System (Toggle Mode)
* **Rule:** Peace Sign ✌️ held completely still for 3.0 seconds.
* **Mechanics:** Pauses the entire gesture system. The camera still runs, but the dispatcher ignores all commands until you hold the peace sign for 3 seconds again to resume. Useful if you need to talk with your hands!
