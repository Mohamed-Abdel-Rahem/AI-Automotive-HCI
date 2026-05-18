# AI Automotive Interaction System

A real-time AI-powered automotive recommendation interface using Python, OpenCV, MediaPipe, DollarPy, and DeepFace.

---

## Quick Start

```
python main_launcher.py
```

Or double-click **`run.bat`**

---

## First-Time Setup

If packages are missing, run once:
```
python setup_env.py
```

---

## Architecture

```
main_launcher.py          ← Entry point, main render loop
modules/
  camera_manager.py       ← Single webcam, shared frame provider (background thread)
  gesture_detector.py     ← MediaPipe Pose + DollarPy (background thread)
  context_detector.py     ← DeepFace gender/emotion (background thread)
  socket_manager.py       ← TCP client to C# server (background thread)
  circular_menu.py        ← Animated radial menu (rendered in main loop)
  image_manager.py        ← Safe image loading with fallbacks
  ui_renderer.py          ← HUD overlays (FPS, gesture, context, menu)
  state_manager.py        ← Thread-safe shared application state
utils/
  config.py               ← ALL configurable values
  constants.py            ← Fixed symbolic constants
  helpers.py              ← Shared utility functions
```

---

## Controls

| Key | Action |
|-----|--------|
| `Q` | Quit |
| `M` | Toggle circular menu |
| `D` | Next car image |
| `A` | Previous car image |
| `V` | Cycle view (front/back/left/right/interior) |
| `H` | Simulate HOLD gesture |
| `1` | Skeleton trajectory mode |
| `2` | Object / YOLO trajectory mode |
| `3` | Laser trajectory mode |
| `F` | Enroll current face for current/new user |
| `I` | Identify current face and load profile |

---

## Gestures (via MediaPipe Pose)

| Gesture | Action |
|---------|--------|
| LEFT    | Previous image / menu left |
| RIGHT   | Next image / menu right |
| UP      | Open circular menu |
| DOWN    | Back / close menu |
| HOLD    | Confirm / play advertisement |

---

## Configuration

Edit `utils/config.py` to change:
- Camera index, resolution
- Gesture cooldown, confidence threshold
- DeepFace analysis interval
- Socket host/port
- Menu items, colors, animation speed
- Debug mode on/off

---

## Socket Protocol

JSON messages sent to C# server on port 9000:
```json
{"gesture": "LEFT", "context": "Man", "menu_state": "CLOSED", "emotion": "happy", "mode": "ACTIVE", "timestamp": 1234567890}
```

---

## Logs

All logs written to `logs/`:
- `errors.log` — crashes and warnings
- `gesture.log` — gesture events
- `socket.log` — socket events
- `performance.log` — FPS data

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'cv2'`**
→ Run `python setup_env.py`

**Camera not opening**
→ Check `CAMERA_INDEX` in `utils/config.py` (try 0, 1, 2)

**Low FPS**
→ Set `DEEPFACE_INTERVAL = 60` in config.py to reduce DeepFace frequency

**Socket not connecting**
→ Start the C# server first, or ignore — socket errors never crash the app
