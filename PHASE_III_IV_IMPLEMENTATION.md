# Phase III/IV Implementation Map

This project now has concrete modules for the required Phase III and Phase IV features.

## Tracking + 1 Dollar Recognition

- Skeleton trajectory: `modules/gesture_detector.py`
- Object trajectory: `modules/object_tracker.py`
- Laser trajectory: `modules/laser_tracker.py`
- Shared recognizer: `modules/trajectory_recognizer.py`

Supported continuous shapes:

- Circle
- Square
- Triangle
- Zigzag

Runtime mode keys:

- `1`: Skeleton trajectory mode
- `2`: Object trajectory mode
- `3`: Laser trajectory mode

## Gesture Menu

- Existing circular menu: `modules/circular_menu.py`
- Open palm / fist / pinch controller: `modules/hand_menu_controller.py`
- Commands emitted: `OPEN_MENU`, `CLOSE_MENU`, `SELECT_MENU_ITEM`

## TUIO / Marker Recognition

- Marker detector: `modules/marker_detector.py`
- Reads ArUco marker IDs with OpenCV.
- Marker actions:
  - `0`: login marker
  - `1`: open AR/interior scene
  - `2`: open details page
  - `3`: start scenario

## Python to Unity Socket

- Python client: `modules/socket_manager.py`
- Unity TCP server: `unity/UnityCommandServer.cs`
- Unity action router: `unity/GestureActionRouter.cs`

Python sends JSON lines:

```json
{"source":"skeleton","command":"OPEN_MENU","payload":{"shape":"Circle","confidence":0.91},"timestamp":123}
```

Unity can send JSON lines back:

```json
{"command":"SET_TRACKING_MODE","payload":{"mode":"laser"}}
```

## Bluetooth Login + CRUD

- Mock Bluetooth login: `modules/bluetooth_server.py`
- CRUD/profile store: `modules/profile_manager.py`
- Data file: `data/users.json`

Profiles store:

- name
- MAC address
- level
- preferences
- layout
- state

## Context Awareness

- Emotion/gender: `modules/context_detector.py`
- Gaze layout: `modules/gaze_tracker.py`
- Adaptive service: `modules/adaptive_service.py`

Context changes publish `ADAPT_INTERFACE` commands for Unity.

## AR Object Integration

Unity receives:

- `OPEN_AR_SCENE`
- `CONTROL_AR_OBJECT`
- `OBJECT_TRAJECTORY`
- `LASER_TRAJECTORY`
- `SKELETON_TRAJECTORY`

Attach `GestureActionRouter.cs` to a Unity GameObject and assign `arRoot`.

To build a ready demo scene in Unity:

1. Copy the `unity/` folder scripts into `Assets/`.
2. In Unity, run `Phase IV > Build Demo Scene`.
3. Open `Assets/PhaseIVDemoScene.unity`.
4. Press Play before starting Python.

## YOLO Object Tracking

`modules/object_tracker.py` uses real YOLO through OpenCV DNN when model files exist.
Download them with:

```powershell
venv311\Scripts\python.exe scripts\download_yolo_assets.py
```

Expected paths:

- `assets/yolo/yolov4-tiny.cfg`
- `assets/yolo/yolov4-tiny.weights`
- `assets/yolo/coco.names`

If no model is provided, it uses bright-object tracking so trajectory capture still works.

## Face Identification Scenario

- Face profile database API: `modules/face_identity.py`
- Stores embeddings in `data/faces.json`
- Supports register and match APIs for automatic profile loading.
- Press `F` in the running app to enroll the current face.
- Press `I` to identify the current face and load the saved profile.

## Dataset

Run:

```powershell
venv311\Scripts\python.exe scripts\generate_phase_dataset.py
```

This generates 30 videos:

- 10 gesture trajectories
- 10 object trajectories
- 10 laser trajectories

Each video is 6 to 10 seconds and saved in `dataset/phase_iv_videos/`.
