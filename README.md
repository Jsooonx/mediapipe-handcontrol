# MediaPipe Hand Control for Windows

> [!NOTE]
> **DETAILS**
> ### **MediaPipe Hand Control**
> An intuitive, touchless computer vision controller for Windows using MediaPipe Hands and OpenCV to adjust system volume, screen brightness, and perform app switching using real-time hand gestures.
> 
> * ✓ **Built with Python, OpenCV, and MediaPipe Hands** for rotation-invariant, high-precision gesture classification.
> * ✓ **Integrated PyCaw and Screen-Brightness-Control** for seamless, native Windows volume and brightness modulation.
> * ✓ **Features dynamic anchor joystick controls** for Alt+Tab app switching alongside stability locks and rollback protection.
> 
> `Python` `MediaPipe` `OpenCV` `PyCaw` `Windows API`

---

## Features

* **Volume Control (Peace Sign Gesture)**
  * **Trigger:** Show a Peace Sign (Index & Middle fingers UP, Ring & Pinky DOWN).
  * **Control:** Adjust volume by pinching your thumb and index fingers closer or further apart.
  * **Windows HUD Integration:** Native Windows volume OSD (On-Screen Display) pops up automatically to show your current level.

* **Brightness Control (Open Palm Gesture)**
  * **Trigger:** Open your hand fully (all 4 fingers UP).
  * **Control:** Adjust screen brightness by pinching/bringing your thumb and pinky fingers closer together.

* **Alt+Tab App Switcher (Thumbs Up Gesture)**
  * **Trigger:** Show a Thumbs Up gesture (Thumb extended UP, all other fingers closed).
  * **Relative Joystick Control:** The system centers a dynamic slider around your wrist position. Slide your hand to the **Right** to cycle forward (`Tab`) or to the **Left** to cycle backward (`Shift + Tab`).
  * **Visual HUD:** Displays a horizontal slider track and interactive boxes (**L**eft, **C**enter, **R**ight) that light up dynamically (Green for ready, Red for triggered) on the visualizer panel.
  * **Confirm/Select:** Simply open your hand or lower it to release the Alt key and select the active window.

* **Stability & Locking (Hysteresis & Static Lock)**
  * **State Locking:** Once you enter Volume or Brightness mode, the system locks into that mode. You can pinch all the way down to 0% without the mode accidentally switching to other gestures due to finger curling. Exits only when you make a fist or remove your hand.
  * **Stability Lock (Static Lock):** Pausing your hand position for ~250ms locks the value. The visualization lines turn **green** and display `[LOCKED]`. 
  * **Rollback Protection:** When withdrawing your hand, the values will not drop to zero. The system automatically restores and locks the level to your last stable position.

---

## How It Works (Technical Details)

1. **Rotation-Invariant Finger Checking:**
   Instead of checking simple vertical coordinates (`tip_y < base_y`), the project evaluates finger extensions by comparing the Euclidean distance from the wrist (landmark 0) to the fingertip versus the wrist to the PIP joint:
   $$\text{Extended} = \text{Distance}(\text{wrist}, \text{tip}) > \text{Distance}(\text{wrist}, \text{PIP}) \times 1.12$$
   This ensures gesture classification remains completely stable even if your hand is tilted or rotated in 3D space.

2. **Relative Anchor Joystick:**
   When triggering the Alt+Tab switcher, your initial hand position is marked as `anchor_x` (the center). You do not need to stand or raise your hand in the middle of the camera's view; the control boundaries align automatically to wherever your hand is.

3. **Single-Threaded Performance Throttling:**
   Updates to OS parameters (volume/brightness) are throttled with a 100ms interval to reduce CPU load and prevent COM API bottlenecks, ensuring your laptop runs smoothly.

---

## Prerequisites

* **Operating System:** Windows 10 or Windows 11.
* **Camera:** A built-in laptop webcam or external USB webcam (minimum 720p @ 30 FPS recommended).
* **Python:** Python 3.8 to 3.11 (MediaPipe officially supports up to Python 3.11 on Windows).

---

## Installation & Setup

1. **Clone or Copy the Codebase**
   Make sure you have the following file structure in your project folder:
   ```
   mediapipe-handcontrol/
   ├── hand_tracker.py      # MediaPipe wrapper for hand landmarks
   ├── system_controller.py  # Native Windows OS volume & brightness controller
   ├── main.py               # Main application and state machine loop
   ├── requirements.txt      # Project dependencies
   └── README.md             # This documentation
   ```

2. **Create a Python Virtual Environment**
   Open PowerShell in the project directory and run:
   ```powershell
   python -m venv venv
   ```

3. **Activate the Virtual Environment**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. **Install Dependencies**
   Install the required libraries listed in `requirements.txt`:
   ```powershell
   pip install -r requirements.txt
   ```
   *Note: Dependencies include `mediapipe`, `opencv-python`, `pycaw`, `screen-brightness-control`, `pyautogui`, and `comtypes`.*

---

## Usage

1. **Dry-Run Mode (Safe Testing)**
   To test the hand detection, skeleton overlays, slider boxes, and stability locking without affecting your computer volume/brightness settings, run:
   ```powershell
   python main.py --dry-run
   ```
   *An OpenCV visualizer window will pop up. Raise your hand in front of the camera and test the gestures.*

2. **Live Mode (Full OS Control)**
   To start controlling your laptop natively:
   ```powershell
   python main.py
   ```

3. **Exiting the Application**
   Focus on the OpenCV camera window and press **`q`** on your keyboard to close the video capture stream and terminate the program cleanly.

---

## Gestures Cheatsheet

| Gesture | Mode | Control Method | Exit/Lock Action |
|---|---|---|---|
| **Peace Sign** (Index + Middle Up) | **VOLUME** | Pinch/Spread **Thumb & Index** | Open Palm, Fist, or lower hand |
| **Open Palm** (All 4 fingers Up) | **BRIGHTNESS** | Pinch/Spread **Thumb & Pinky** | Fist or lower hand |
| **Thumbs Up** (Thumb Up, 4 fingers closed) | **ALT_TAB** | Move hand **Left/Right** to swipe | Open Palm or lower hand |
| **Fist** (All fingers closed) | **EXIT MODE** | N/A | Instantly exits and restores last stable value |

---

## License

This project is open-source. Feel free to modify, extend, and customize it to suit your needs! Made by [Jsooonx](https://github.com/Jsooonx)
