# Implementation Plan: AI Automotive Interaction System

## Overview

Refactor three fragmented Python scripts (`Cars.py`, `check.py`, `Conect.py`) into a single,
modular, production-quality real-time AI automotive interaction system. The implementation
follows the eight phases defined in the design document, building incrementally from the shared
camera pipeline through gesture detection, context detection, socket communication, UI
rendering, state management, performance optimisation, and final integration testing.

All code is Python. The testing framework is `pytest` with `hypothesis` for property-based
tests.

---

## Tasks

- [ ] 1. Set up project structure, configuration, and shared utilities
  - Create the directory layout: `modules/`, `utils/`, `logs/` (auto-created at runtime), and
    `tests/` with `__init__.py` files.
  - Write `utils/config.py` with all named constants (camera, FPS, gesture, DeepFace, socket,
    menu, HUD, shutdown, debug) — no magic numbers anywhere else.
  - Write `utils/constants.py` with all symbolic string constants (gestures, views, genders,
    emotions, modes, socket keys, log file names).
  - Write `utils/helpers.py` with `make_fallback_image()`, `setup_logger()` (auto-creates
    `logs/` directory before the first log write so logging always succeeds even if the
    directory is missing; only creates the directory at startup — runtime deletion is not
    handled), and any shared utility functions.
  - _Requirements: 9.1, 9.6, 10.1, 10.2, 11.1_

- [ ] 2. Implement `AppState` (State Manager)
  - [ ] 2.1 Implement `modules/state_manager.py` — `AppState` class
    - Define all state fields with correct types and defaults as specified in the design's
      AppState Field Reference table.
    - Implement `get()`, `set()`, `update()`, and `snapshot()` methods, each acquiring the
      `threading.RLock` before accessing fields.
    - Expose typed getter/setter methods AND allow direct attribute access to coexist — do NOT
      actively prevent direct attribute access.
    - Ensure `set("running", False)` is visible to all polling threads on the next poll cycle.
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

  - [ ]* 2.2 Write property test for concurrent write safety
    - **Property 17: State Concurrent Write Safety**
    - **Validates: Requirements 7.2**
    - Spawn N threads each calling `state.set(field, value_i)` concurrently; assert final
      value is exactly one of the written values (no corruption).

- [ ] 3. Implement `CameraManager` and main launcher skeleton
  - [ ] 3.1 Implement `modules/camera_manager.py` — `CameraManager` class
    - Open exactly one `cv2.VideoCapture` instance in `start()`; set width/height from Config.
    - Run `_capture_loop()` in a background `CameraThread`; overwrite `self._frame` (never
      queue) so `get_frame()` always returns the latest frame.
    - Implement `get_frame()` returning a copy of the latest frame under a `threading.Lock`.
    - Implement `stop()` signalling the thread and releasing `VideoCapture`.
    - When camera opening fails: log a descriptive error AND raise `RuntimeError` — both
      actions are mandatory. If either action cannot be performed, treat it as a fatal error
      and exit with a non-zero status code. Do NOT raise any exception when the camera opens
      successfully.
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 12.3_

  - [ ] 3.2 Implement `main_launcher.py` skeleton
    - Initialise modules in the required order: Config → State_Manager → Camera_Manager →
      Image_Manager → Gesture_Detector → Context_Detector → Socket_Manager → UI_Renderer →
      Circular_Menu.
    - IF any module fails to initialise, log the failure and exit immediately with a non-zero
      status code — do NOT attempt to initialise any remaining modules.
    - Run the main 30 FPS rendering loop: read frame → handle gesture → draw menu → render HUD
      → `cv2.imshow()` → `cv2.waitKey(1)`.
    - Handle `q` key press and Exit menu selection by setting `state.running = False`; handle
      shutdown attempts gracefully regardless of the current application state.
    - Implement `_shutdown()` stopping all modules in reverse order within `SHUTDOWN_TIMEOUT`.
    - Exit with code 0 on clean shutdown; exit with code 1 on any module init failure.
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

  - [ ]* 2.3 Write property test for single VideoCapture invariant
    - **Property 1: Single VideoCapture Invariant**
    - **Validates: Requirements 1.1, 1.2**
    - For any sequence of `start()`, N × `get_frame()`, `stop()` calls, assert total
      `cv2.VideoCapture` instances opened never exceeds 1.

  - [ ]* 2.4 Write property test for frame resolution invariant
    - **Property 2: Frame Resolution Invariant**
    - **Validates: Requirements 1.5**
    - For any frame returned by `get_frame()` when camera is open, assert shape equals
      `(CAMERA_HEIGHT, CAMERA_WIDTH, 3)` i.e. `(480, 640, 3)`.

- [ ] 4. Checkpoint — Camera pipeline working
  - Ensure `main_launcher.py` runs, shows camera feed at ~30 FPS, and exits cleanly on `q`.
    Ask the user if questions arise.

- [ ] 5. Implement `ImageManager`
  - [ ] 5.1 Implement `modules/image_manager.py` — `ImageManager` class
    - Resolve all asset paths using `config.ASSET_DIR` and `config.ASSETS_DIR`; no hardcoded
      absolute paths.
    - Implement `load_all()` preloading all car images for views `front`, `back`, `left`,
      `right`, `interior`, `male`, `female`; validate each file; substitute
      `make_fallback_image()` for any missing file and log a WARNING.
    - Implement `get_car_image(view, index)` and `get_gender_image(gender, index)` always
      returning a valid non-None `ndarray`; use modulo indexing and fallback for invalid
      inputs.
    - Implement `view_length()` and `gender_length()`.
    - Log a WARNING and disable ad playback if `Honda Car.mp4` cannot be opened.
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

  - [ ]* 5.2 Write property test for asset path resolution
    - **Property 13: Asset Path Resolution**
    - **Validates: Requirements 5.1**
    - For any filename in the image catalog, assert the resolved path starts with
      `config.ASSET_DIR` and contains no hardcoded absolute path components.

  - [ ]* 5.3 Write property test for fallback image guarantee
    - **Property 14: Fallback Image Guarantee**
    - **Validates: Requirements 5.3, 5.4**
    - For any view name (including invalid/unknown) and any integer index (including negative
      and out-of-range), assert `get_car_image(view, index)` returns a non-None `ndarray`
      with shape `(H, W, 3)` where H > 0 and W > 0.

- [ ] 6. Implement `GestureDetector`
  - [ ] 6.1 Implement `modules/gesture_detector.py` — `GestureDetector` class
    - Initialise MediaPipe Pose with `POSE_DETECTION_CONF` and `POSE_TRACKING_CONF`.
    - Copy all 15 DollarPy templates from `Conect.py` (`Down`, `Down_1`, `Down_2`, `Next`,
      `Next_1`, `Next_2`, `pause`, `pause_1`, `pause_2`, `Prev`, `Prev_1`, `Prev_2`, `UP`,
      `UP_1`, `UP_2`) into `_loop()`.
    - Use landmark indices 16, 18, 20, 22 with stroke IDs `{20:1, 22:2, 16:3, 18:4}`.
    - Accumulate points over a 71-frame window; call `recognizer.recognize()` every 71 frames;
      apply `GESTURE_TRIM_RATIO` rolling buffer trim after recognition.
    - Implement `_trigger()` enforcing `GESTURE_COOLDOWN` and `GESTURE_MIN_SCORE`; write to
      `state.last_gesture` only when both conditions pass.
    - Implement `_check_hold()`: right wrist (landmark 16) within `HOLD_STILL_THRESHOLD`
      pixels of centroid for `HOLD_FRAMES` consecutive frames → emit exactly one HOLD event.
    - Implement heuristic fallback when DollarPy is unavailable; log WARNING.
    - If no pose landmarks detected, retain previous gesture state and ALL active cooldown
      timers unchanged — do NOT clear or reset any gesture state or cooldown timers when pose
      tracking is lost.
    - Log gesture events at DEBUG level with name, confidence, and timestamp.
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 9.4_

  - [ ]* 6.2 Write property test for gesture output domain
    - **Property 3: Gesture Output Domain**
    - **Validates: Requirements 2.1**
    - For any MediaPipe landmark data, assert `state.last_gesture` is always one of
      `{LEFT, RIGHT, UP, DOWN, HOLD, NONE}` — never any other string or None.

  - [ ]* 6.3 Write property test for gesture cooldown enforcement
    - **Property 4: Gesture Cooldown Enforcement**
    - **Validates: Requirements 2.2**
    - For any sequence of recognition events of the same gesture type, assert time elapsed
      between any two consecutive accepted emissions ≥ `GESTURE_COOLDOWN` seconds.

  - [ ]* 6.4 Write property test for gesture confidence threshold
    - **Property 5: Gesture Confidence Threshold**
    - **Validates: Requirements 2.3**
    - For any DollarPy score strictly less than `GESTURE_MIN_SCORE`, assert `state.last_gesture`
      remains unchanged.

  - [ ]* 6.5 Write property test for no-landmark state preservation
    - **Property 6: No-Landmark State Preservation**
    - **Validates: Requirements 2.4**
    - For any state S and any frame with no detectable pose landmarks, assert
      `state.last_gesture`, `state.gesture_time`, and all cooldown timers are identical to
      their values in S after `_process_frame()`.

  - [ ]* 6.6 Write property test for HOLD emission uniqueness
    - **Property 7: HOLD Emission Uniqueness**
    - **Validates: Requirements 2.6**
    - For any wrist position sequence where the wrist stays within `HOLD_STILL_THRESHOLD`
      pixels for ≥ `HOLD_FRAMES` consecutive frames, assert exactly one HOLD event is emitted.

- [ ] 7. Checkpoint — Gesture detection working
  - Ensure gestures LEFT/RIGHT/UP/DOWN/HOLD are recognised reliably with no repeated triggers
    within the cooldown window. Ask the user if questions arise.

- [ ] 8. Implement `ContextDetector`
  - [ ] 8.1 Implement `modules/context_detector.py` — `ContextDetector` class
    - Run `_loop()` on a dedicated `ContextThread`; read frames from `CameraManager`.
    - Analyse every `DEEPFACE_INTERVAL` (30) frames by spawning a sub-thread for each
      `DeepFace.analyze()` call with `actions=DEEPFACE_ACTIONS` and
      `enforce_detection=DEEPFACE_ENFORCE`.
    - Map DeepFace `"Man"`/`"Woman"` to `GENDER_MALE`/`GENDER_FEMALE`; write to
      `state.gender` and `state.emotion` via `state.set()`.
    - On any DeepFace exception: log WARNING with module name, error type, and message; retain
      previous `state.gender`; keep `ContextThread` running to continue future analysis
      attempts — the thread must NOT stop on exception.
    - Implement `stop()` signalling the thread and joining within `SHUTDOWN_TIMEOUT`.
    - Implement graceful degradation when DeepFace is unavailable (log WARNING; module
      inactive; no crash).
    - Log context changes at INFO level with previous and new gender values.
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 9.5_

  - [ ]* 8.2 Write property test for DeepFace rate limiting
    - **Property 8: DeepFace Rate Limiting**
    - **Validates: Requirements 3.2**
    - For any N frames processed by `_loop()`, assert the number of `DeepFace.analyze()`
      calls is at most `ceil(N / DEEPFACE_INTERVAL)`.

  - [ ]* 8.3 Write property test for DeepFace exception resilience
    - **Property 9: DeepFace Exception Resilience**
    - **Validates: Requirements 3.4**
    - For any exception type raised by `DeepFace.analyze()` (ValueError, AttributeError,
      RuntimeError, arbitrary Exception subclasses), assert `state.gender` remains unchanged
      and `ContextThread` continues running.

- [ ] 9. Implement `SocketManager`
  - [ ] 9.1 Implement `modules/socket_manager.py` — `SocketManager` class
    - Use `queue.Queue(maxsize=50)` for outgoing messages; `send_message()` calls
      `put_nowait()` — never blocks; drops silently when queue is full.
    - Implement `send_message()` serialising all six fields (`gesture`, `context`,
      `menu_state`, `emotion`, `mode`, `timestamp`) as a newline-terminated JSON object and
      placing it in the queue. Serialisation MUST succeed regardless of whether an actual
      gesture event triggered the call — messages may be sent for heartbeat or state-sync.
    - Run `_loop()` on a `SocketThread`; drain the queue and send over TCP to
      `SOCKET_HOST:SOCKET_PORT`.
    - Implement `_connect()` with `SOCKET_RECONNECT_WAIT` retry; update
      `state.socket_connected`; log WARNING unconditionally when server is unavailable at
      startup — the warning is NOT suppressed even when offline mode operates correctly.
    - Implement `stop()`: signal thread to stop FIRST, then flush any pending queue messages
      on the main thread, then close the socket and confirm all resources are released.
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

  - [ ]* 9.2 Write property test for socket message non-blocking
    - **Property 10: Socket Message Non-Blocking**
    - **Validates: Requirements 4.1**
    - For any call to `send_message()` regardless of socket state (connected, disconnected,
      never connected), assert the call returns in less than 1 millisecond.

  - [ ]* 9.3 Write property test for socket JSON schema completeness
    - **Property 11: Socket JSON Schema Completeness**
    - **Validates: Requirements 4.2**
    - For any combination of gesture, context, menu_state, emotion, and mode string values,
      assert the JSON placed in the queue contains all six required keys: `gesture`, `context`,
      `menu_state`, `emotion`, `mode`, `timestamp`.

  - [ ]* 9.4 Write property test for socket offline resilience
    - **Property 12: Socket Offline Resilience**
    - **Validates: Requirements 4.4**
    - For any scenario where the TCP server is unavailable, assert `state.running` remains
      `True` and the main loop continues without raising an unhandled exception.

- [ ] 10. Checkpoint — Background threads working
  - Ensure gesture events are sent as JSON to `127.0.0.1:9000`, socket reconnects
    automatically, and FPS does not drop below 20 during DeepFace analysis. Ask the user if
    questions arise.

- [ ] 11. Implement `CircularMenu`
  - [ ] 11.1 Implement `modules/circular_menu.py` — `CircularMenu` class
    - Render six radial sectors using `MENU_ITEMS` from Config; use `cv2.fillPoly` for sector
      polygons with `MENU_ALPHA` blending.
    - Implement `open()` / `close()` transitioning `state.menu_open` and resetting
      `_anim_scale`.
    - Implement `navigate(direction)` advancing `selected` by `(selected + direction) % 6`.
    - Implement `draw(frame)` lerping `_anim_scale` toward 1.0 (open) or 0.0 (closed) at
      `MENU_ANIM_SPEED` per frame (~150 ms at 30 FPS); return modified frame.
    - Implement `get_selected_item()` returning the current item string.
    - Wire menu state machine: UP → open, DOWN → close, LEFT/RIGHT → navigate, HOLD →
      selection event + close.
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_

  - [ ]* 11.2 Write property test for menu navigation modular arithmetic
    - **Property 15: Menu Navigation Modular Arithmetic**
    - **Validates: Requirements 6.4**
    - For any starting index `i` in [0,5] and any sequence of `navigate(+1)` / `navigate(-1)`
      calls, assert final `selected == (i + sum_of_directions) % 6`.

  - [ ]* 11.3 Write property test for menu open/close round trip
    - **Property 16: Menu Open/Close Round Trip**
    - **Validates: Requirements 6.1, 6.2**
    - For any initial state where `state.menu_open == False`, calling `open()` then `close()`
      SHALL result in `state.menu_open == False`.

- [ ] 12. Implement `UIRenderer`
  - [ ] 12.1 Implement `modules/ui_renderer.py` — `UIRenderer` class
    - Implement `render(frame)` operating on a copy of the input frame (never modifying the
      original).
    - Implement `_draw_top_bar()`: FPS (top-left), MODE (centre), SOCKET status (top-right).
    - Implement `_draw_bottom_bar()`: GESTURE + confidence (bottom-left), CONTEXT gender|emotion
      (bottom-centre), MENU state (bottom-right).
    - Implement `_draw_debug_panel()` (top-right overlay, shown when `DEBUG_MODE=True`):
      FPS, Gesture, Conf, Pose, Gender, Emotion, Distance, Menu item, thread statuses.
    - Implement `_update_fps()` computing rolling FPS from frame timestamps.
    - Use HUD constants from Config (`HUD_FONT_SCALE`, `HUD_THICKNESS`, `HUD_COLOR_*`,
      `HUD_BG_ALPHA`).
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6_

  - [ ]* 12.2 Write property test for HUD rendering completeness
    - **Property 18: HUD Rendering Completeness**
    - **Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.6**
    - For any combination of `state.fps`, `state.last_gesture`, `state.gender`, and
      `state.menu_open`, assert `render(frame)` produces a frame whose pixel data differs from
      the input frame, and the original input frame is unmodified.

- [ ] 13. Implement structured logging across all modules
  - [ ] 13.1 Wire `setup_logger()` into every module
    - Call `setup_logger(module_name, log_file)` in each module's `__init__`; use log file
      names from `constants.py` (`LOG_ERRORS`, `LOG_PERFORMANCE`, `LOG_SOCKET`,
      `LOG_GESTURE`).
    - Ensure `setup_logger()` creates the `logs/` directory if it does not exist before
      writing any log entry.
    - Log gesture events at DEBUG level (name, confidence, timestamp) in `GestureDetector`.
    - Log context changes at INFO level (previous and new gender) in `ContextDetector`.
    - Log recoverable errors at WARNING level with module name, error type, and message.
    - Log unrecoverable errors at ERROR level with full stack trace before shutdown.
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_

  - [ ]* 13.2 Write property test for log directory auto-creation
    - **Property 20: Log Directory Auto-Creation**
    - **Validates: Requirements 9.6**
    - For any filesystem state where `logs/` does not exist, assert `setup_logger()` creates
      the directory before writing any log entries and does not raise an exception.

  - [ ]* 13.3 Write property test for log content completeness
    - **Property 19: Log Content Completeness**
    - **Validates: Requirements 9.4, 9.5**
    - For any gesture event (name G, confidence C, timestamp T), assert the `gesture.log`
      entry contains G, C, and T as substrings. For any context change from G_old to G_new,
      assert the log entry contains both G_old and G_new.

- [ ] 14. Checkpoint — Full pipeline integrated
  - Ensure all modules initialise in the correct order, the HUD displays FPS/gesture/context/
    menu state, and the circular menu opens/closes/navigates correctly. Ask the user if
    questions arise.

- [ ] 15. Wire gesture → menu → image view in `main_launcher.py`
  - [ ] 15.1 Implement `_handle_gesture()` and `_on_menu_select()` in `main_launcher.py`
    - Map UP → `circular_menu.open()`, DOWN → `circular_menu.close()`.
    - Map LEFT/RIGHT (when menu open) → `circular_menu.navigate(±1)`.
    - Map HOLD (when menu open) → `circular_menu.get_selected_item()` → `_on_menu_select()`.
    - Implement `_on_menu_select()` mapping menu indices 0–5 to views:
      `{0: VIEW_FRONT, 1: VIEW_BACK, 2: VIEW_LEFT, 3: VIEW_RIGHT, 4: VIEW_INTERIOR, 5: Exit}`.
    - On Exit selection: set `state.running = False`.
    - Wire `state.gender` to `image_manager.get_gender_image()` for context-personalised
      display.
    - Call `socket_manager.send_message()` on every main loop iteration with current state.
    - _Requirements: 6.1, 6.2, 6.4, 6.5, 6.7, 3.5, 4.1_

  - [ ]* 15.2 Write property test for quit trigger universality
    - **Property 21: Quit Trigger Universality**
    - **Validates: Requirements 11.3**
    - For any quit trigger (q key press or Exit menu selection), assert `state.running` is set
      to `False` within one main loop iteration.

- [ ] 16. Performance optimisation
  - [ ] 16.1 Eliminate in-loop allocations and implement frame-skip
    - Pre-allocate the fallback image and display buffer at startup in `main_launcher.py`;
      remove any `np.zeros` / `np.copy` calls inside the main rendering loop that are not
      strictly necessary.
    - Implement `FRAME_SKIP_THRESHOLD` in `ContextDetector`: skip `DeepFace.analyze()` when
      `state.fps < FRAME_SKIP_THRESHOLD`.
    - Verify `CameraManager._capture_loop()` overwrites `self._frame` (never queues) so
      `get_frame()` always returns the latest frame.
    - Implement `_update_fps()` in `UIRenderer` using a rolling window of frame timestamps;
      write result to `state.fps`.
    - _Requirements: 12.1, 12.2, 12.3, 12.4_

  - [ ]* 16.2 Write property test for frame skip (latest-frame invariant)
    - **Property 22: Frame Skip (Latest-Frame Invariant)**
    - **Validates: Requirements 12.3**
    - For any scenario where the main loop processes frames slower than the camera capture
      rate, assert `get_frame()` always returns the most recently captured frame — never a
      frame from a queue of older frames.

- [ ] 17. Audit configuration compliance
  - [ ] 17.1 Audit all modules for magic numbers and hardcoded strings
    - Search every `.py` file for numeric literals and string literals that should be Config
      constants; move any found to `utils/config.py` or `utils/constants.py`.
    - Verify all modules import from `utils.config` and `utils.constants` exclusively for
      tunable values.
    - Add `thread_status` updates (`"ok"` / `"error"` / `"stopped"`) in all thread loop
      bodies so the debug panel reflects live thread health.
    - _Requirements: 10.1, 10.2, 10.3, 7.1_

- [ ] 18. Write unit and smoke tests
  - [ ]* 18.1 Write unit tests for module initialisation and lifecycle
    - Test that all 9 modules initialise without error (smoke test — Requirement 11.1).
    - Test `CameraManager` start → stop lifecycle.
    - Test `SocketManager` start → send_message → stop lifecycle.
    - Test `ImageManager.load_all()` with all 7 view categories present (Requirement 5.5).
    - Test `AppState` singleton is the same object across all module imports (Requirement 7.5).
    - Test DollarPy recognizer initialised with all 15 templates (Requirement 2.5).
    - _Requirements: 11.1, 5.5, 7.5, 2.5_

  - [ ]* 18.2 Write unit tests for error conditions
    - Test camera open failure: assert both `RuntimeError` is raised AND error is logged; if
      either action fails, assert the system exits with non-zero status (Requirement 1.3).
    - Test DeepFace exception: assert `state.gender` unchanged and `ContextThread` continues
      running — does not stop (Requirement 3.4).
    - Test missing image file: assert fallback substituted and WARNING logged (Requirement 5.3).
    - Test socket server unavailable: assert WARNING is always logged AND `state.running`
      remains `True` (Requirements 4.4).
    - _Requirements: 1.3, 3.4, 5.3, 4.4_

- [ ] 19. Final checkpoint — All tests pass
  - Ensure all unit tests and property-based tests pass. Verify shutdown completes within
    `SHUTDOWN_TIMEOUT` (5 s), all log files are created and populated, and socket reconnects
    after server restart. Ask the user if questions arise.

---

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP.
- Each task references specific requirements for traceability.
- Checkpoints (tasks 4, 7, 10, 14, 19) ensure incremental validation at each phase boundary.
- Property tests use `hypothesis` with `@given` and `@settings(max_examples=100)`.
- Unit tests use `pytest`; run with `pytest tests/` (add `-v` for verbose output).
- The design's 22 correctness properties map directly to the `*`-marked property test sub-tasks.
- Asset filenames contain spaces (e.g., `"back 1.jpg"`, `"interior 1.jpg"`) — preserve exactly.
- The `logs/` directory is created at runtime by `setup_logger()`; do not pre-create it.
- DollarPy templates must be copied verbatim from `Conect.py` — do not retrain or rename them.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["2.1", "3.1", "3.2"] },
    { "id": 1, "tasks": ["2.2", "2.3", "2.4", "5.1"] },
    { "id": 2, "tasks": ["5.2", "5.3", "6.1", "8.1", "9.1"] },
    { "id": 3, "tasks": ["6.2", "6.3", "6.4", "6.5", "6.6", "8.2", "8.3", "9.2", "9.3", "9.4", "11.1"] },
    { "id": 4, "tasks": ["11.2", "11.3", "12.1", "13.1"] },
    { "id": 5, "tasks": ["12.2", "13.2", "13.3", "15.1"] },
    { "id": 6, "tasks": ["15.2", "16.1"] },
    { "id": 7, "tasks": ["16.2", "17.1"] },
    { "id": 8, "tasks": ["18.1", "18.2"] }
  ]
}
```
