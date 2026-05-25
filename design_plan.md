# MediaPipe Hand Control Project - Design Plan

This document contains a summary of the understanding, assumptions, architectural decisions, and implementation plan for the laptop control project using the MediaPipe camera hand sensor.

---

## 📋 Understanding Summary

* **Description:** A computer vision-based Python application using **MediaPipe Hands** and **OpenCV** to control audio volume, screen brightness, and mouse cursor (movement, click, and scroll) in real-time through the laptop camera.
* **Goal:** To provide an intuitive, responsive, and contactless interface for controlling major laptop functions directly via hand gestures.
* **Target Users:** Windows operating system developers and users who want practical laptop control using a built-in webcam.
* **Key Constraints:**
  * Runs optimally on Windows OS with low latency.
  * Minimizes gesture conflicts when detecting multiple commands simultaneously without a manual mode-switching system.
  * Optimizes CPU usage to prevent hand-tracking from overloading the system when used alongside other applications.
* **Non-Goals (Not Project Focus):**
  * Training a new deep learning model from scratch (utilizing the built-in MediaPipe model).
  * Full cross-platform support (focusing entirely on optimization for Windows API).
  * Dual-hand gestures (focusing on single-hand optimization).

---

## 🔍 Assumptions (System Assumptions)

1. **Operating System:** Windows 10 or Windows 11.
2. **Camera:** Built-in laptop webcam or standard USB webcam (minimum 720p @ 30 FPS).
3. **Supporting Libraries:**
   * `opencv-python` for video capture and visualization rendering.
   * `mediapipe` for hand landmark extraction (21 3D coordinates).
   * `pycaw` (Python Audio Control Library) for Windows volume control.
   * `screen-brightness-control` for Windows screen brightness control.
   * `pyautogui` or `pynput` for mouse cursor simulation.
4. **Gesture Mapping:**
   * **Cursor Movement:** Coordinates of the index fingertip (Landmark 8).
   * **Mouse Click:** Pinch distance between the thumb tip (Landmark 4) and middle fingertip (Landmark 12).
   * **Volume Control:** Relative distance between the thumb tip (Landmark 4) and index fingertip (Landmark 8).
   * **Brightness Control:** Relative distance between the thumb tip (Landmark 4) and pinky fingertip (Landmark 20).
5. **Cursor Stability:** A combination of Exponential Moving Average (EMA) for movement smoothing and a minimum dead-zone threshold for cursor stability during click actions.
6. **Visual Feedback:** OpenCV camera feed preview window showing the MediaPipe landmark skeleton, along with the current status text (can be minimized).

---

## 🛠️ Decision Log

### 1. Priority Feature Scope
* **Decision:** Implement Volume Control, Screen Brightness Control, and Mouse Cursor (movement, click, scroll).
* **Alternatives Considered:** Only volume & brightness, or adding custom keyboard shortcuts.
* **Reason:** Selected as the best balance between rich interactivity and the most frequently used daily functions.

### 2. Control Separation Mechanism
* **Decision:** No manual mode switching. Each action has its own unique gesture simultaneously.
* **Alternatives Considered:** Special gesture to switch modes, keyboard modifier combinations, or overlay menu.
* **Reason:** Provides a faster and smoother interaction without needing to remember the current application mode status.

### 3. Visual Feedback
* **Decision:** Display the OpenCV camera feed preview window complete with landmark and status overlays.
* **Alternatives Considered:** Headless background runner (no UI) or semi-transparent HUD overlay.
* **Reason:** The camera preview window is crucial in the early stages to help calibrate the user's finger distances and debug coordinate mappings.

### 4. Cursor Jitter Suppression
* **Decision:** A combination of Exponential Moving Average (EMA) smoothing and a dead-zone threshold.
* **Alternatives Considered:** Raw coordinates, EMA only, or dead-zone only.
* **Reason:** Produces smooth cursor movement while remaining firm and not drifting when the user pinches fingers to click.

### 5. Processing Architecture
* **Decision:** Single-Threaded Event Loop with time Throttling.
* **Alternatives Considered:** Multi-Threaded Queue (producer-consumer) or Modular State Machine.
* **Reason:** Avoids the complexity of thread synchronization and minimizes CPU overhead. Potential lag from Windows API is mitigated by throttling volume and brightness update frequencies (minimum 100ms interval).

---

## 📐 Technical Design Plan (Architecture Design)

### 1. Module Structure & Main Functions
* `HandTracker`: Initializes the MediaPipe Hands model, reads frames, and returns a list of landmarks if detected.
* `GestureEngine`: Calculates normalized landmark distances and recognizes active gestures.
* `SystemController`: Handles Windows volume and brightness changes with throttling protection (minimum 100ms delay between commands).
* `MouseController`: Calculates cursor smoothing coordinates and simulates movements and clicks using the Windows API.
* `App`: Main loop that binds components together and handles clean application exit (`q` key).

### 2. Coordinate Normalization Scheme
The dynamic hand distance is calculated using the formula:
$$\text{Hand Scale} = \sqrt{(x_9 - x_0)^2 + (y_9 - y_0)^2}$$
All gesture distances ($D$) are normalized:
$$D_{\text{normalized}} = \frac{\text{Distance}(Landmark_A, Landmark_B)}{\text{Hand Scale}}$$

---

## 🧪 Verification Plan

### Phase 1: Dry Run (Console Logging)
* Running the program where mouse coordinates and volume/brightness values are only printed to the console (not directly affecting the OS).
* Ensuring detection has no conflicts (e.g., raising volume does not trigger a mouse click).

### Phase 2: Live Test
* Activating real OS control gradually (mouse -> volume -> brightness).
* Testing cursor movement stability under different room lighting conditions.
