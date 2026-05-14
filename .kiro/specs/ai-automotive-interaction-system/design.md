# Design Document — AI Automotive Interaction System

## Overview

This document describes the technical design for refactoring three fragmented Python scripts
(`Cars.py`, `check.py`, `Conect.py`) into a single, modular, production-quality real-time AI
automotive interaction system. The refactored system eliminates all known stability issues —
camera conflicts, blocking I/O, hardcoded paths, synchronous DeepFace calls, and missing error
recovery — while sustaining 25–30 FPS with no UI freezing.

### Problem Statement

The three legacy scripts each open their own `cv2.VideoCapture(0)`, causing hardware conflicts
on any machine with a single webcam. `check.py` calls `DeepFace.analyze()` synchronously on
every frame, freezing the UI for 200–800 ms per call. `Conect.py` opens a blocking TCP socket
on the main thread. None of the scripts share state, log structured errors, or recover from
failures.

### Solution Summary

A single `main_launcher.py` entry point owns the application lifecycle. All modules are
singletons that share one `cv2.VideoCapture` instance (via `CameraManager`) and one
thread-safe state object (`AppState`). Background threads handle DeepFace analysis and TCP
socket I/O independently of the 30 FPS rendering loop. All configurable values live in
`utils/config.py`; all symbolic constants live in `utils/constants.py`.

### Key Design Decisions

| Decision | Rationale |
|---|---|
| Single `VideoCapture` in `CameraManager` | Eliminates hardware conflicts; all consumers call `get_frame()` |
| `AppState` singleton with `RLock` | One source of truth; prevents race conditions across 4+ threads |
| DeepFace on sub-thread, every 30 frames | Keeps main loop at 30 FPS; DeepFace takes 200–800 ms |
| Socket on background thread with `queue.Queue` | Network latency never blocks rendering |
| DollarPy templates preserved from `Conect.py` | Reuses calibrated gesture data; no re-training needed |
| Asset filenames preserved exactly | `"back 1.jpg"`, `"right 4.jpg"` etc. match actual files on disk |
| Fallback image instead of `None` | Eliminates all `NoneType` crashes in rendering code |
| `lerp`-based menu animation | Smooth open/close without a separate animation thread |

---

## Architecture

### Module Dependency Graph

```
main_launcher.py
├── utils/config.py          (no deps — pure constants)
├── utils/constants.py       (no deps — pure constants)
├── utils/helpers.py         (depends on cv2, logging, numpy)
├── modules/state_manager.py (depends on constants)
├── modules/camera_manager.py   ──► state_manager, config, helpers
├── modules/gesture_detector.py ──► camera_manager, state_manager, config, constants, helpers
├── modules/context_detector.py ──► camera_manager, state_manager, config, constants, helpers
├── modules/socket_manager.py   ──► state_manager, config, helpers
├── modules/image_manager.py    ──► config, constants, helpers
├── modules/circular_menu.py    ──► state_manager, config, helpers
└── modules/ui_renderer.py      ──► state_manager, config, helpers
```

### Threading Model

```
┌─────────────────────────────────────────────────────────────────────┐
│  Main Thread (main_launcher.py)                                     │
│  • Runs the 30 FPS rendering loop                                   │
│  • Reads state (never blocks on I/O)                                │
│  • Calls circular_menu.draw() and ui_renderer.render()              │
│  • Handles keyboard input via cv2.waitKey(1)                        │
└──────────────────────┬──────────────────────────────────────────────┘
                       │ reads
                       ▼
┌─────────────────────────────────────────────────────────────────────┐
│  AppState (state_manager.py)  — RLock-protected singleton           │
└──────┬──────────────┬──────────────┬──────────────┬────────────────┘
       │ writes       │ writes       │ writes       │ writes
       ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ CameraThread │ │GestureThread │ │ContextThread │ │SocketThread  │
│              │ │              │ │              │ │              │
│ Reads from   │ │ Reads frames │ │ Reads frames │ │ Reads from   │
│ VideoCapture │ │ from Camera  │ │ from Camera  │ │ queue.Queue  │
│ Writes       │ │ Manager.     │ │ Manager.     │ │ Sends JSON   │
│ latest_frame │ │ Runs Pose +  │ │ Runs DeepFace│ │ over TCP to  │
│ to AppState  │ │ DollarPy.    │ │ every 30 fr. │ │ 127.0.0.1:   │
│              │ │ Writes       │ │ Writes       │ │ 9000         │
│              │ │ last_gesture │ │ gender,      │ │              │
│              │ │ to AppState  │ │ emotion to   │ │              │
│              │ │              │ │ AppState     │ │              │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
```

**Thread synchronisation rules:**
- All reads/writes to `AppState` fields go through `AppState.get()`, `AppState.set()`, or
  `AppState.update()`, each of which acquires the `RLock`.
- `CameraManager._frame` has its own `threading.Lock` separate from `AppState` to avoid
  contention on the hot path.
- `SocketManager._queue` is a `queue.Queue(maxsize=50)` — thread-safe by design; `put_nowait`
  drops messages silently when full rather than blocking.
- No module holds two locks simultaneously, preventing deadlock.

### Data Flow

```
Webcam
  │
  ▼
CameraManager._capture_loop()
  │  writes BGR frame to self._frame (Lock)
  │  increments state.frame_count
  │
  ├──► GestureDetector._loop()
  │      reads frame via camera_manager.get_frame()
  │      converts to RGB → MediaPipe Pose
  │      accumulates DollarPy Points (landmarks 16,18,20,22)
  │      every 71 frames → recognizer.recognize()
  │      if score >= 0.6 and cooldown elapsed → state.last_gesture
  │
  ├──► ContextDetector._loop()
  │      reads frame every 30 frames
  │      spawns sub-thread → DeepFace.analyze()
  │      writes state.gender, state.emotion
  │
  └──► Main Thread
         reads frame via camera_manager.get_frame()
         calls _handle_gesture() → reads state.last_gesture
         calls circular_menu.draw(frame)
         calls ui_renderer.render(frame)
         calls cv2.imshow()
         calls socket_manager.send_message() → queue.put_nowait()
                                                    │
                                                    ▼
                                             SocketThread
                                             drains queue
                                             sends JSON over TCP
```

### Project Directory Structure

```
project/
├── main_launcher.py          # Entry point, main loop, shutdown
├── modules/
│   ├── __init__.py
│   ├── camera_manager.py     # Single VideoCapture, frame distribution
│   ├── gesture_detector.py   # MediaPipe Pose + DollarPy + HOLD detection
│   ├── context_detector.py   # Threaded DeepFace gender/emotion
│   ├── circular_menu.py      # Animated radial menu (OpenCV)
│   ├── socket_manager.py     # Non-blocking TCP client, JSON messages
│   ├── image_manager.py      # Asset loading, fallback, caching
│   ├── ui_renderer.py        # HUD overlays (FPS, gesture, context, menu)
│   └── state_manager.py      # Thread-safe AppState singleton
├── assets/
│   ├── male/                 # (future) structured male context images
│   ├── female/               # (future) structured female context images
│   ├── icons/                # (future) menu icons
│   └── backgrounds/          # (future) UI backgrounds
├── Car phaseII/              # Legacy assets (preserved filenames)
│   ├── front1.jpg … front4.jpg
│   ├── back 1.jpg … back 4.jpg
│   ├── left 1.jpg … left 3.jpg
│   ├── right1.jpg … right3.jpg, right 4.jpg
│   ├── interior 1.jpg … interior 14.jpg
│   ├── man1.jpg, man2.png
│   ├── girl1.jpg, girl2.jpg
│   └── Honda Car.mp4
├── logs/
│   ├── errors.log
│   ├── performance.log
│   ├── socket.log
│   └── gesture.log
├── utils/
│   ├── __init__.py
│   ├── config.py             # All tunable constants
│   ├── constants.py          # Fixed symbolic names
│   └── helpers.py            # Shared utility functions
└── README.md
```

---

## Components and Interfaces

### `utils/config.py` — Configuration Constants

All tunable values. No other module may contain magic numbers or hardcoded strings.

```python
# Paths
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR  = os.path.join(BASE_DIR, "Car phaseII")   # legacy assets
ASSETS_DIR = os.path.join(BASE_DIR, "assets")        # new structured assets
LOGS_DIR   = os.path.join(BASE_DIR, "logs")

# Camera
CAMERA_INDEX          = 0
CAMERA_WIDTH          = 640
CAMERA_HEIGHT         = 480
CAMERA_RECONNECT_WAIT = 2.0    # seconds

# FPS
TARGET_FPS            = 30
FRAME_SKIP_THRESHOLD  = 15     # FPS floor before skipping DeepFace

# Gesture Detection
GESTURE_COOLDOWN      = 1.2    # seconds between accepted gestures (req: 0.8s default)
GESTURE_WINDOW_FRAMES = 71     # frames before DollarPy recognition (from Conect.py)
GESTURE_TRIM_RATIO    = 0.2    # keep last 20% of points after recognition
GESTURE_MIN_SCORE     = 0.6    # minimum DollarPy confidence
HOLD_FRAMES           = 45     # consecutive frames wrist must be still
HOLD_STILL_THRESHOLD  = 15     # pixel radius for "still"
POSE_DETECTION_CONF   = 0.5
POSE_TRACKING_CONF    = 0.5

# DeepFace / Context
DEEPFACE_INTERVAL     = 30     # analyse every N frames
DEEPFACE_ACTIONS      = ["gender", "emotion"]
DEEPFACE_ENFORCE      = False  # enforce_detection=False prevents crash on no face
FACE_DISTANCE_THRESH  = 0.25   # normalised face bbox height

# Socket
SOCKET_HOST           = "127.0.0.1"   # from Conect.py GESTURE_SERVER_HOST
SOCKET_PORT           = 9000          # from Conect.py GESTURE_SERVER_PORT
SOCKET_TIMEOUT        = 2.0
SOCKET_RECONNECT_WAIT = 3.0    # seconds between reconnect attempts

# Circular Menu
MENU_ITEMS = ["Sports Cars", "SUVs", "Electric Cars", "Favorites", "Settings", "Exit"]
MENU_RADIUS          = 160
MENU_INNER_RADIUS    = 55
MENU_ANIM_SPEED      = 0.12    # lerp factor per frame (~150 ms at 30 FPS)
MENU_HIGHLIGHT_COLOR = (0, 220, 255)
MENU_BASE_COLOR      = (30, 30, 30)
MENU_TEXT_COLOR      = (255, 255, 255)
MENU_ALPHA           = 0.72

# UI / HUD
HUD_FONT_SCALE        = 0.55
HUD_THICKNESS         = 1
HUD_COLOR_OK          = (0, 255, 120)
HUD_COLOR_WARN        = (0, 200, 255)
HUD_COLOR_ERR         = (0, 60, 255)
HUD_BG_ALPHA          = 0.45

# Shutdown
SHUTDOWN_TIMEOUT      = 5.0    # seconds for all threads to stop

# Debug
DEBUG_MODE            = True   # shows FPS, gesture, confidence, landmarks, context, threads
CAR_DISPLAY_INTERVAL  = 2.0    # seconds between auto-cycling gender images
```

### `utils/constants.py` — Symbolic Constants

```python
# Application modes
MODE_IDLE, MODE_ACTIVE, MODE_MENU, MODE_AD = "IDLE","ACTIVE","MENU","ADVERTISEMENT"

# Gestures
GESTURE_LEFT, GESTURE_RIGHT = "LEFT", "RIGHT"
GESTURE_UP, GESTURE_DOWN    = "UP", "DOWN"
GESTURE_HOLD, GESTURE_NONE  = "HOLD", "NONE"

# Context
GENDER_MALE, GENDER_FEMALE, GENDER_UNKNOWN = "Man", "Woman", "Unknown"
EMOTION_HAPPY, EMOTION_SAD, EMOTION_ANGRY  = "happy", "sad", "angry"
EMOTION_NEUTRAL, EMOTION_UNKNOWN           = "neutral", "unknown"

# Views
VIEW_FRONT, VIEW_BACK, VIEW_LEFT = "front", "back", "left"
VIEW_RIGHT, VIEW_INTERIOR        = "right", "interior"

# Socket message keys
KEY_GESTURE, KEY_CONTEXT   = "gesture", "context"
KEY_MENU_STATE, KEY_TIMESTAMP = "menu_state", "timestamp"
KEY_EMOTION, KEY_MODE      = "emotion", "mode"

# Log file names
LOG_ERRORS, LOG_PERFORMANCE = "errors.log", "performance.log"
LOG_SOCKET, LOG_GESTURE     = "socket.log", "gesture.log"
```

### `modules/state_manager.py` — `AppState`

```python
class AppState:
    # Application
    running: bool = True
    mode: str = MODE_IDLE

    # Camera
    latest_frame: np.ndarray | None = None
    frame_count: int = 0
    fps: float = 0.0

    # Gesture
    last_gesture: str = GESTURE_NONE
    gesture_confidence: float = 0.0
    gesture_time: float = 0.0
    pose_detected: bool = False
    hold_active: bool = False

    # Context / DeepFace
    gender: str = GENDER_UNKNOWN
    emotion: str = EMOTION_UNKNOWN
    face_detected: bool = False
    user_distance: str = "unknown"   # "near" | "far" | "unknown"
    attention: bool = False

    # Car viewer
    current_view: str = VIEW_FRONT
    photo_index: int = 0
    playing_ad: bool = False

    # Circular menu
    menu_open: bool = False
    menu_selected: int = 0
    menu_anim_angle: float = 0.0

    # Socket
    socket_connected: bool = False
    last_socket_msg: str = ""

    # Debug
    thread_status: dict[str, str] = {}   # name → "ok" | "error" | "stopped"

    # Thread-safe API
    def get(self, attr: str) -> Any: ...
    def set(self, attr: str, value: Any) -> None: ...
    def update(self, **kwargs) -> None: ...
    def snapshot(self) -> dict: ...
```

### `modules/camera_manager.py` — `CameraManager`

```python
class CameraManager:
    def start(self) -> None
        """Open camera and start background capture thread."""

    def stop(self) -> None
        """Stop thread and release VideoCapture."""

    def get_frame(self) -> np.ndarray | None
        """Return latest BGR frame (copy), or None if not yet available."""

    def is_open(self) -> bool
        """True if VideoCapture is currently open."""

    # Internal
    def _open_camera(self) -> bool
    def _capture_loop(self) -> None   # runs in CameraThread
```

### `modules/gesture_detector.py` — `GestureDetector`

```python
class GestureDetector:
    def start(self) -> None
        """Initialise MediaPipe Pose and start GestureThread."""

    def stop(self) -> None
        """Signal thread to stop."""

    # Internal
    def _loop(self) -> None           # runs in GestureThread
    def _process_frame(self, frame: np.ndarray) -> None
    def _run_dollarpy(self) -> None
    def _heuristic_detect(self, x, y, w, h) -> None
    def _check_hold(self) -> bool
    def _trigger(self, name: str, score: float) -> None
```

**DollarPy template names preserved from `Conect.py`:**
`Down`, `Down_1`, `Down_2`, `Next`, `Next_1`, `Next_2`, `pause`, `pause_1`, `pause_2`,
`Prev`, `Prev_1`, `Prev_2`, `UP`, `UP_1`, `UP_2`

**Landmark indices used (from `Conect.py`):**
- `16` = right wrist, `18` = left wrist, `20` = right ankle, `22` = left ankle
- Stroke IDs: `{20: 1, 22: 2, 16: 3, 18: 4}`

**Gesture recognition window:** every 71 frames (from `Conect.py`'s `framecnt % 71 == 0`)

**HOLD detection:** right wrist (landmark 16) must stay within `HOLD_STILL_THRESHOLD` pixels
of its centroid for `HOLD_FRAMES` consecutive frames.

### `modules/context_detector.py` — `ContextDetector`

```python
class ContextDetector:
    def start(self) -> None
        """Start ContextThread (no-op if DeepFace unavailable)."""

    def stop(self) -> None
        """Signal thread to stop; join within SHUTDOWN_TIMEOUT."""

    # Internal
    def _loop(self) -> None           # runs in ContextThread
    def _analyze(self, frame: np.ndarray) -> None  # runs in sub-thread
```

**Analysis interval:** every `DEEPFACE_INTERVAL` (30) frames.
**Actions:** `["gender", "emotion"]` — maps to `state.gender` and `state.emotion`.
**Gender mapping:** DeepFace returns `"Man"` / `"Woman"` — matches `GENDER_MALE` / `GENDER_FEMALE`.

### `modules/socket_manager.py` — `SocketManager`

```python
class SocketManager:
    def start(self) -> None
        """Start SocketThread."""

    def stop(self) -> None
        """Signal thread to stop; flush queue; close socket."""

    def send_message(self, gesture: str = "", context: str = "",
                     menu_state: str = "", emotion: str = "",
                     mode: str = "") -> None
        """Queue a JSON message. Never blocks. Drops if queue full."""

    # Internal
    def _loop(self) -> None           # runs in SocketThread
    def _connect(self) -> None
    def _send_raw(self, msg: str) -> None
    def _close(self) -> None
    def _is_connected(self) -> bool
```

### `modules/image_manager.py` — `ImageManager`

```python
class ImageManager:
    car_views: dict[str, list[np.ndarray]]     # view → list of images
    gender_images: dict[str, list[np.ndarray]] # gender → list of images
    ad_video_path: str

    def load_all(self) -> None
        """Preload all assets at startup."""

    def get_car_image(self, view: str, index: int) -> np.ndarray
        """Always returns a valid image (fallback if missing)."""

    def get_gender_image(self, gender: str, index: int) -> np.ndarray
        """Always returns a valid image (fallback if missing)."""

    def view_length(self, view: str) -> int
    def gender_length(self, gender: str) -> int
```

**Asset filenames (exact, from `Car phaseII/`):**

| View | Files |
|---|---|
| front | `front1.jpg`, `front2.jpg`, `front3.jpg`, `front4.jpg` |
| back | `back 1.jpg`, `back 2.jpg`, `back 3.jpg`, `back 4.jpg` |
| left | `left 1.jpg`, `left 2.jpg`, `left 3.jpg` |
| right | `right1.jpg`, `right2.jpg`, `right3.jpg`, `right 4.jpg` |
| interior | `interior 1.jpg` … `interior 14.jpg` |
| male | `man1.jpg`, `man2.png` |
| female | `girl1.jpg`, `girl2.jpg` |
| ad video | `Honda Car.mp4` |

### `modules/circular_menu.py` — `CircularMenu`

```python
class CircularMenu:
    items: list[str]    # from MENU_ITEMS
    selected: int       # current highlighted index

    def open(self) -> None
    def close(self) -> None
    def navigate(self, direction: int) -> None   # +1 or -1
    def get_selected_item(self) -> str
    def draw(self, frame: np.ndarray) -> np.ndarray
        """Animate and draw menu. Returns modified frame."""
```

### `modules/ui_renderer.py` — `UIRenderer`

```python
class UIRenderer:
    def render(self, frame: np.ndarray) -> np.ndarray
        """Draw all HUD elements. Returns modified frame."""

    # Internal
    def _update_fps(self) -> None
    def _draw_top_bar(self, frame: np.ndarray) -> None
    def _draw_bottom_bar(self, frame: np.ndarray) -> None
    def _draw_debug_panel(self, frame: np.ndarray) -> None
```

**HUD layout:**

```
┌─────────────────────────────────────────────────────────────────┐
│ FPS: 30        MODE: ACTIVE              SOCKET: ON             │  ← top bar
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                    [camera feed]                                │
│                                                                 │
│                  [circular menu]                                │
│               (when menu_open=True)                             │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│ GESTURE: LEFT (85%)   CONTEXT: Man|happy      MENU: CLOSED      │  ← bottom bar
└─────────────────────────────────────────────────────────────────┘
```

Debug panel (top-right, when `DEBUG_MODE=True`):
```
DEBUG
FPS:        30
Gesture:    LEFT
Conf:       85%
Pose:       YES
Gender:     Man
Emotion:    happy
Distance:   near
Menu item:  0
CameraThread: ok
GestureThread: ok
ContextThread: ok
SocketThread: ok
```

---

## Data Models

### Socket Message Schema

Every message sent over TCP is a newline-terminated JSON object:

```json
{
  "gesture":    "LEFT",
  "context":    "Man",
  "menu_state": "CLOSED",
  "emotion":    "happy",
  "mode":       "ACTIVE",
  "timestamp":  1718000000123
}
```

| Field | Type | Values | Source |
|---|---|---|---|
| `gesture` | string | `LEFT`, `RIGHT`, `UP`, `DOWN`, `HOLD`, `NONE` | `state.last_gesture` |
| `context` | string | `Man`, `Woman`, `Unknown` | `state.gender` |
| `menu_state` | string | `OPEN`, `CLOSED` | derived from `state.menu_open` |
| `emotion` | string | `happy`, `sad`, `angry`, `neutral`, `unknown` | `state.emotion` |
| `mode` | string | `IDLE`, `ACTIVE`, `MENU`, `ADVERTISEMENT` | `state.mode` |
| `timestamp` | integer | Unix epoch milliseconds | `int(time.time() * 1000)` |

### Circular Menu State Machine

```
                    ┌─────────────────────────────────────────┐
                    │                                         │
                    ▼                                         │
              ┌──────────┐   UP gesture              ┌──────────────┐
              │  CLOSED  │ ─────────────────────────► │    OPEN      │
              └──────────┘                            └──────────────┘
                    ▲                                    │  │  │  │
                    │                                    │  │  │  │
                    │  DOWN gesture                      │  │  │  │
                    │  or HOLD (Exit selected)           │  │  │  │
                    └────────────────────────────────────┘  │  │  │
                                                            │  │  │
                    LEFT gesture ◄──────────────────────────┘  │  │
                    (selected = (selected - 1) % 6)            │  │
                                                               │  │
                    RIGHT gesture ◄─────────────────────────────┘  │
                    (selected = (selected + 1) % 6)                │
                                                                   │
                    HOLD gesture ◄──────────────────────────────────┘
                    (emit selection event → transition to CLOSED)
```

**Menu options (indices 0–5):**
```
0: Sports Cars   (maps to VIEW_FRONT)
1: SUVs          (maps to VIEW_BACK)
2: Electric Cars (maps to VIEW_LEFT)
3: Favorites     (maps to VIEW_RIGHT)
4: Settings      (maps to VIEW_INTERIOR)
5: Exit          (sets state.running = False)
```

**Animation:** `_anim_scale` is lerped from 0.0 (closed) to 1.0 (open) at `MENU_ANIM_SPEED`
(0.12) per frame. At 30 FPS this produces a ~150 ms open/close transition.

### AppState Field Reference

| Field | Type | Default | Written by | Read by |
|---|---|---|---|---|
| `running` | bool | True | Launcher, menu | All threads (poll) |
| `mode` | str | IDLE | Launcher, context | UI, socket |
| `latest_frame` | ndarray | None | CameraThread | (internal) |
| `frame_count` | int | 0 | CameraThread | ContextDetector |
| `fps` | float | 0.0 | UIRenderer | HUD |
| `last_gesture` | str | NONE | GestureThread | Launcher, socket |
| `gesture_confidence` | float | 0.0 | GestureThread | HUD |
| `gesture_time` | float | 0.0 | GestureThread | GestureDetector (cooldown) |
| `pose_detected` | bool | False | GestureThread | HUD debug |
| `hold_active` | bool | False | GestureThread | HUD debug |
| `gender` | str | Unknown | ContextThread | Launcher, socket, HUD |
| `emotion` | str | unknown | ContextThread | Socket, HUD |
| `face_detected` | bool | False | ContextThread | HUD debug |
| `user_distance` | str | unknown | ContextThread | HUD debug |
| `attention` | bool | False | ContextThread | (future) |
| `current_view` | str | front | Launcher | ImageManager, HUD |
| `photo_index` | int | 0 | Launcher | ImageManager |
| `playing_ad` | bool | False | Launcher | Launcher render |
| `menu_open` | bool | False | CircularMenu | Launcher, HUD, socket |
| `menu_selected` | int | 0 | CircularMenu | CircularMenu |
| `menu_anim_angle` | float | 0.0 | CircularMenu | CircularMenu |
| `socket_connected` | bool | False | SocketThread | HUD |
| `last_socket_msg` | str | "" | SocketThread | HUD debug |
| `thread_status` | dict | {} | Each thread | HUD debug |

---

## Implementation Phases

### Phase 1 — Camera Manager + Main Launcher + Shared Frame Pipeline

**Goal:** Eliminate all three `cv2.VideoCapture(0)` conflicts.

**Tasks:**
1. Implement `CameraManager` with background capture thread.
2. Implement `AppState` singleton with `RLock`.
3. Implement `main_launcher.py` skeleton: init → loop → shutdown.
4. Verify single `VideoCapture` instance via `is_open()` check.
5. Implement `make_fallback_image()` in `helpers.py`.

**Acceptance:** `main_launcher.py` runs, shows camera feed at 30 FPS, no camera conflicts.

### Phase 2 — Gesture Detection Stabilisation

**Goal:** Port `Conect.py`'s DollarPy gesture recognition with cooldown and confidence filtering.

**Tasks:**
1. Copy all DollarPy templates from `Conect.py` into `gesture_detector.py`.
2. Implement `GestureDetector._loop()` reading from `CameraManager`.
3. Implement 71-frame window, `GESTURE_TRIM_RATIO` rolling buffer.
4. Implement `_check_hold()` with `HOLD_FRAMES` / `HOLD_STILL_THRESHOLD`.
5. Implement `_trigger()` with cooldown enforcement.
6. Implement heuristic fallback for when DollarPy is unavailable.

**Acceptance:** Gestures LEFT/RIGHT/UP/DOWN/HOLD recognised reliably; no repeated triggers within cooldown window.

### Phase 3 — DeepFace Integration + Context Awareness

**Goal:** Port `check.py`'s gender detection without blocking the UI.

**Tasks:**
1. Implement `ContextDetector._loop()` with `DEEPFACE_INTERVAL` frame counter.
2. Spawn sub-thread for each `DeepFace.analyze()` call.
3. Map DeepFace `"Man"`/`"Woman"` to `GENDER_MALE`/`GENDER_FEMALE`.
4. Implement graceful degradation when DeepFace is unavailable.
5. Wire `state.gender` to `ImageManager.get_gender_image()` in main loop.

**Acceptance:** Gender-based images shown; FPS does not drop below 20 during analysis.

### Phase 4 — Socket Manager Refactor

**Goal:** Port `Conect.py`'s TCP client to non-blocking, JSON, with reconnect.

**Tasks:**
1. Implement `SocketManager` with `queue.Queue(maxsize=50)`.
2. Implement `_connect()` with `SOCKET_RECONNECT_WAIT` retry.
3. Implement `send_message()` serialising to JSON schema above.
4. Implement `stop()` with queue flush before close.
5. Update `state.socket_connected` for HUD display.

**Acceptance:** Gestures sent as JSON to `127.0.0.1:9000`; reconnects automatically; no UI freeze.

### Phase 5 — Circular Menu + UI Rendering + Animations

**Goal:** Implement the radial menu and HUD overlays.

**Tasks:**
1. Implement `CircularMenu.draw()` with sector polygon rendering.
2. Implement `lerp`-based `_anim_scale` animation.
3. Wire UP/DOWN/LEFT/RIGHT/HOLD gestures to menu state machine.
4. Implement `UIRenderer` top bar, bottom bar, debug panel.
5. Implement `_on_menu_select()` view mapping in `main_launcher.py`.

**Acceptance:** Menu opens/closes smoothly; navigation works; Exit triggers shutdown.

### Phase 6 — Centralised State Management + Logging + Config

**Goal:** Ensure all modules use `AppState` and `config.py`; structured logging in place.

**Tasks:**
1. Audit all modules for magic numbers → move to `config.py`.
2. Verify all modules use `setup_logger()` writing to `logs/`.
3. Implement `logs/` auto-creation in `setup_logger()`.
4. Add `thread_status` updates in all thread loops.
5. Implement `DEBUG_MODE` toggle in `UIRenderer`.

**Acceptance:** No magic numbers outside `config.py`; all log files created; debug panel shows thread status.

### Phase 7 — Performance Optimisation

**Goal:** Sustain 25–30 FPS; no memory growth.

**Tasks:**
1. Profile main loop; identify allocations inside loop.
2. Pre-allocate fallback image and display buffer at startup.
3. Implement `FRAME_SKIP_THRESHOLD` to skip DeepFace when FPS is low.
4. Implement frame-skip in `CameraManager` (overwrite `_frame`, never queue).
5. Add FPS measurement to `UIRenderer._update_fps()`.

**Acceptance:** 30 FPS sustained; memory stable over 60-minute run.

### Phase 8 — Final Integration Testing

**Goal:** End-to-end validation of all requirements.

**Tasks:**
1. Run full system with all modules active.
2. Verify shutdown sequence completes within `SHUTDOWN_TIMEOUT` (5 s).
3. Verify all log files are created and populated.
4. Verify socket reconnect after server restart.
5. Run property-based tests (see Testing Strategy).

**Acceptance:** All 12 requirements pass; no orphaned threads after shutdown.

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

The following properties were derived from the acceptance criteria prework analysis. Properties covering infrastructure wiring, UI aesthetics, performance benchmarks, and architectural separation of concerns are excluded from PBT (they are covered by integration tests and smoke tests instead).

**Property reflection:** Properties 1 and 2 (single VideoCapture + no extra opens on get_frame) are combined into one comprehensive invariant. Properties 8.1–8.4 (HUD rendering of FPS, gesture, context, menu state) are combined into one rendering completeness property. Properties 9.4 and 9.5 (gesture log content, context log content) are combined into one log content property.

---

### Property 1: Single VideoCapture Invariant

*For any* sequence of `camera_manager.start()`, `camera_manager.get_frame()` (called N times), and `camera_manager.stop()` operations, the total number of `cv2.VideoCapture` instances opened SHALL never exceed 1.

**Validates: Requirements 1.1, 1.2**

---

### Property 2: Frame Resolution Invariant

*For any* frame returned by `camera_manager.get_frame()` when the camera is open, the frame's shape SHALL equal `(CAMERA_HEIGHT, CAMERA_WIDTH, 3)` — i.e., `(480, 640, 3)`.

**Validates: Requirements 1.5**

---

### Property 3: Gesture Output Domain

*For any* MediaPipe Pose landmark data passed to `GestureDetector._process_frame()`, the resulting value written to `state.last_gesture` SHALL always be one of `{LEFT, RIGHT, UP, DOWN, HOLD, NONE}` — never any other string or None.

**Validates: Requirements 2.1**

---

### Property 4: Gesture Cooldown Enforcement

*For any* sequence of gesture recognition events of the same gesture type, the time elapsed between any two consecutive accepted emissions of that gesture SHALL be greater than or equal to `GESTURE_COOLDOWN` seconds.

**Validates: Requirements 2.2**

---

### Property 5: Gesture Confidence Threshold

*For any* DollarPy recognition result with a score strictly less than `GESTURE_MIN_SCORE` (0.6), no gesture event SHALL be written to `state.last_gesture` (it SHALL remain unchanged).

**Validates: Requirements 2.3**

---

### Property 6: No-Landmark State Preservation

*For any* application state `S` and any frame containing no detectable pose landmarks, after `GestureDetector._process_frame()` processes that frame, `state.last_gesture`, `state.gesture_time`, and all cooldown timers SHALL be identical to their values in `S`.

**Validates: Requirements 2.4**

---

### Property 7: HOLD Emission Uniqueness

*For any* sequence of wrist position samples where the wrist remains within `HOLD_STILL_THRESHOLD` pixels of its centroid for at least `HOLD_FRAMES` consecutive frames, exactly one `HOLD` gesture event SHALL be emitted — not zero, not more than one.

**Validates: Requirements 2.6**

---

### Property 8: DeepFace Rate Limiting

*For any* N frames processed by `ContextDetector._loop()`, the number of `DeepFace.analyze()` calls SHALL be at most `ceil(N / DEEPFACE_INTERVAL)`.

**Validates: Requirements 3.2**

---

### Property 9: DeepFace Exception Resilience

*For any* exception type raised by `DeepFace.analyze()` (including `ValueError`, `AttributeError`, `RuntimeError`, and arbitrary `Exception` subclasses), the value of `state.gender` SHALL remain unchanged from its value before the failed analysis, and the `ContextThread` SHALL continue running.

**Validates: Requirements 3.4**

---

### Property 10: Socket Message Non-Blocking

*For any* call to `socket_manager.send_message()` regardless of socket connection state (connected, disconnected, or never connected), the call SHALL return in less than 1 millisecond (i.e., it SHALL never block on network I/O).

**Validates: Requirements 4.1**

---

### Property 11: Socket JSON Schema Completeness

*For any* combination of `gesture`, `context`, `menu_state`, `emotion`, and `mode` string values passed to `socket_manager.send_message()`, the serialised JSON string placed in the queue SHALL contain all six required keys: `gesture`, `context`, `menu_state`, `emotion`, `mode`, and `timestamp`.

**Validates: Requirements 4.2**

---

### Property 12: Socket Offline Resilience

*For any* scenario where the TCP server at `SOCKET_HOST:SOCKET_PORT` is unavailable (connection refused, timeout, or reset), `state.running` SHALL remain `True` and the main application loop SHALL continue executing without raising an unhandled exception.

**Validates: Requirements 4.4**

---

### Property 13: Asset Path Resolution

*For any* asset filename in the image catalog (`front1.jpg`, `back 1.jpg`, `interior 1.jpg`, etc.), the path resolved by `ImageManager` SHALL start with `config.ASSET_DIR` and SHALL not contain any hardcoded absolute path components.

**Validates: Requirements 5.1**

---

### Property 14: Fallback Image Guarantee

*For any* view name (including invalid/unknown view names) and any integer index (including negative indices and indices far beyond the list length), `image_manager.get_car_image(view, index)` SHALL return a non-None `numpy.ndarray` with shape `(H, W, 3)` where H > 0 and W > 0.

**Validates: Requirements 5.3, 5.4**

---

### Property 15: Menu Navigation Modular Arithmetic

*For any* starting selection index `i` in `[0, 5]` and any sequence of `navigate(+1)` and `navigate(-1)` calls of total length N, the final value of `circular_menu.selected` SHALL equal `(i + sum_of_directions) % 6`, where `sum_of_directions` is the algebraic sum of all direction arguments.

**Validates: Requirements 6.4**

---

### Property 16: Menu Open/Close Round Trip

*For any* initial state where `state.menu_open == False`, calling `circular_menu.open()` followed by `circular_menu.close()` SHALL result in `state.menu_open == False` — restoring the original closed state.

**Validates: Requirements 6.1, 6.2**

---

### Property 17: State Concurrent Write Safety

*For any* set of N concurrent threads each calling `state.set(field, value_i)` with distinct values, the final value of `state.get(field)` SHALL be exactly one of the `value_i` values — never a partially-written or corrupted value.

**Validates: Requirements 7.2**

---

### Property 18: HUD Rendering Completeness

*For any* combination of `state.fps`, `state.last_gesture`, `state.gender`, and `state.menu_open` values, calling `ui_renderer.render(frame)` SHALL produce a frame whose pixel data differs from the input frame (i.e., overlays are actually drawn), and the original input frame SHALL be unmodified (render operates on a copy).

**Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.6**

---

### Property 19: Log Content Completeness

*For any* gesture event with name `G`, confidence `C`, and timestamp `T`, the entry written to `gesture.log` SHALL contain all three values as substrings. *For any* context change from gender `G_old` to gender `G_new`, the entry written to the log SHALL contain both `G_old` and `G_new` as substrings.

**Validates: Requirements 9.4, 9.5**

---

### Property 20: Log Directory Auto-Creation

*For any* filesystem state where the `logs/` directory does not exist, calling `setup_logger(name, log_file)` SHALL create the `logs/` directory before writing any log entries, and the function SHALL not raise an exception.

**Validates: Requirements 9.6**

---

### Property 21: Quit Trigger Universality

*For any* quit trigger — whether the `q` key press or the `Exit` menu item selection — `state.running` SHALL be set to `False` within one main loop iteration.

**Validates: Requirements 11.3**

---

### Property 22: Frame Skip (Latest-Frame Invariant)

*For any* scenario where the main loop processes frames slower than the camera capture rate, the frame returned by `camera_manager.get_frame()` SHALL always be the most recently captured frame — never a frame from a queue of older frames.

**Validates: Requirements 12.3**

---

## Error Handling

### Per-Module Error Handling Strategy

| Module | Error Type | Handling |
|---|---|---|
| `CameraManager` | Camera open failure | Log ERROR; raise `RuntimeError`; Launcher exits |
| `CameraManager` | Frame read failure | Log WARNING; release and reconnect after `CAMERA_RECONNECT_WAIT` |
| `GestureDetector` | MediaPipe unavailable | Log WARNING; module inactive (no crash) |
| `GestureDetector` | DollarPy unavailable | Log WARNING; fall back to heuristic detection |
| `GestureDetector` | Frame processing error | Log ERROR; continue loop |
| `ContextDetector` | DeepFace unavailable | Log WARNING; module inactive (no crash) |
| `ContextDetector` | DeepFace exception | Log WARNING; retain previous `state.gender`; continue |
| `SocketManager` | Connection refused | Log DEBUG; retry after `SOCKET_RECONNECT_WAIT` |
| `SocketManager` | Send failure | Log ERROR; close socket; reconnect on next iteration |
| `SocketManager` | Queue full | Log WARNING; drop message silently |
| `ImageManager` | Missing image file | Log WARNING; substitute `_FALLBACK` image |
| `ImageManager` | Ad video not found | Log WARNING; set `ad_video_path = ""`; disable ad mode |
| `CircularMenu` | Invalid selection index | Clamp to `[0, n-1]` via modulo |
| `UIRenderer` | Frame rendering error | Log ERROR; return unmodified frame |
| `main_launcher` | Module init failure | Log ERROR; exit with code 1 |
| `main_launcher` | Unhandled exception in loop | Log EXCEPTION with traceback; call `_shutdown()` |

### Shutdown Sequence

```
1. state.set("running", False)
2. gesture_detector.stop()    # signals GestureThread; joins with timeout
3. context_detector.stop()    # signals ContextThread; joins with timeout
4. socket_manager.stop()      # signals SocketThread; flushes queue; closes socket
5. camera_manager.stop()      # signals CameraThread; releases VideoCapture
6. _ad_cap.release()          # if ad video was open
7. cv2.destroyAllWindows()
8. sys.exit(0)
```

Total timeout budget: `SHUTDOWN_TIMEOUT` (5 seconds) across all threads.

---

## Testing Strategy

### Dual Testing Approach

Both unit tests and property-based tests are required. Unit tests verify specific examples and
integration points; property tests verify universal correctness across randomised inputs.

### Property-Based Testing Library

**Library:** `hypothesis` (Python)
**Minimum iterations per property:** 100 (Hypothesis default `max_examples=100`)
**Tag format:** `# Feature: ai-automotive-interaction-system, Property N: <property_text>`

### Unit Tests

Unit tests cover:
- Module initialisation (all required fields/methods exist)
- Specific lifecycle events (start → stop, open → close)
- Error conditions with known inputs (camera failure, DeepFace exception)
- Integration points between modules (gesture → state → socket message)
- Asset loading with all 7 view categories present

### Property-Based Tests

Each correctness property above maps to one `@given`-decorated Hypothesis test.

**Example test structure:**

```python
from hypothesis import given, settings
import hypothesis.strategies as st

# Feature: ai-automotive-interaction-system, Property 11: Socket JSON Schema Completeness
@given(
    gesture   = st.sampled_from(["LEFT", "RIGHT", "UP", "DOWN", "HOLD", "NONE"]),
    context   = st.sampled_from(["Man", "Woman", "Unknown"]),
    menu_state= st.sampled_from(["OPEN", "CLOSED"]),
    emotion   = st.text(min_size=0, max_size=20),
    mode      = st.sampled_from(["IDLE", "ACTIVE", "MENU", "ADVERTISEMENT"]),
)
@settings(max_examples=100)
def test_socket_json_schema_completeness(gesture, context, menu_state, emotion, mode):
    mgr = SocketManager()
    mgr.send_message(gesture=gesture, context=context,
                     menu_state=menu_state, emotion=emotion, mode=mode)
    raw = mgr._queue.get_nowait()
    msg = json.loads(raw)
    assert "gesture"    in msg
    assert "context"    in msg
    assert "menu_state" in msg
    assert "emotion"    in msg
    assert "mode"       in msg
    assert "timestamp"  in msg
```

**Example test for Property 14 (Fallback Image Guarantee):**

```python
# Feature: ai-automotive-interaction-system, Property 14: Fallback Image Guarantee
@given(
    view  = st.text(min_size=0, max_size=30),
    index = st.integers(min_value=-1000, max_value=1000),
)
@settings(max_examples=100)
def test_fallback_image_guarantee(view, index):
    mgr = ImageManager()
    mgr.load_all()
    img = mgr.get_car_image(view, index)
    assert img is not None
    assert len(img.shape) == 3
    assert img.shape[0] > 0
    assert img.shape[1] > 0
    assert img.shape[2] == 3
```

**Example test for Property 15 (Menu Navigation Modular Arithmetic):**

```python
# Feature: ai-automotive-interaction-system, Property 15: Menu Navigation Modular Arithmetic
@given(
    start      = st.integers(min_value=0, max_value=5),
    directions = st.lists(st.sampled_from([-1, +1]), min_size=1, max_size=50),
)
@settings(max_examples=100)
def test_menu_navigation_modular_arithmetic(start, directions):
    menu = CircularMenu()
    menu.selected = start
    for d in directions:
        menu.navigate(d)
    expected = (start + sum(directions)) % 6
    assert menu.selected == expected
```

### Integration Tests

Integration tests (not property-based) cover:
- FPS >= 25 during normal operation (Requirement 12.1)
- FPS >= 20 during DeepFace analysis (Requirement 12.2)
- Socket reconnect after server restart (Requirement 4.3)
- Full shutdown within 5 seconds (Requirement 11.4)
- Memory stability over extended run (Requirement 12.5)

### Smoke Tests

Smoke tests (single execution) cover:
- DollarPy recognizer initialised with all 15 templates (Requirement 2.5)
- All 9 modules initialise without error (Requirement 11.1)
- `logs/` directory created at startup (Requirement 9.6)
- All 7 view categories present after `load_all()` (Requirement 5.5)
- `state` singleton is the same object across all module imports (Requirement 7.5)
