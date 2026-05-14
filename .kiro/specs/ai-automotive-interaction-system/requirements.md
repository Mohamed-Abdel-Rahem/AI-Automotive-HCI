# Requirements Document

## Introduction

This document defines the requirements for transforming three fragmented Python scripts (Cars.py, check.py, Conect.py) into a fully integrated, modular, production-style real-time AI automotive interaction system. The system enables users to browse car images and navigate a circular menu using body gestures captured via webcam, while simultaneously detecting user context (gender) to personalise the experience and relaying gesture events to a remote server over TCP. The refactored system must eliminate all known stability issues — camera conflicts, blocking I/O, hardcoded paths, synchronous DeepFace calls, and missing error recovery — and must sustain 25–30 FPS with no UI freezing.

---

## Glossary

- **System**: The complete ai-automotive-interaction-system application.
- **Camera_Manager**: The module responsible for opening and owning the single shared `cv2.VideoCapture` instance and distributing frames to all consumers.
- **Gesture_Detector**: The module that processes pose landmarks from MediaPipe Pose and classifies them into named gestures using DollarPy, with cooldown enforcement.
- **Context_Detector**: The module that runs DeepFace analysis on a background thread to determine the viewer's gender and emotional state.
- **Circular_Menu**: The OpenCV-rendered radial menu component that displays six category options and responds to gesture navigation.
- **Socket_Manager**: The module that maintains a non-blocking TCP client connection to the gesture server and serialises outgoing messages as JSON.
- **Image_Manager**: The module that loads, validates, caches, and serves car image assets from the filesystem.
- **UI_Renderer**: The module that composites all HUD overlays (FPS counter, gesture state, menu state, context badge) onto the output frame.
- **State_Manager**: The thread-safe singleton that holds the canonical application state shared across all modules.
- **Config**: The `utils/config.py` module that exposes all configurable values (paths, thresholds, ports, timeouts) as named constants.
- **Launcher**: The `main_launcher.py` entry point that initialises all modules, runs the main loop, and coordinates graceful shutdown.
- **Gesture**: A classified body movement — one of LEFT, RIGHT, UP, DOWN, or HOLD.
- **View**: A named category of car images — one of `front`, `back`, `left`, `right`, or `interior`.
- **Menu_State**: The current state of the Circular_Menu — either `CLOSED` or `OPEN`.
- **Context**: The detected viewer attribute used for personalisation — one of `Male`, `Female`, or `Unknown`.
- **Asset**: Any image or video file loaded from the `assets/` directory tree.
- **Cooldown**: A minimum time interval that must elapse between two consecutive recognitions of the same gesture.
- **HUD**: Heads-Up Display — the set of text and graphical overlays rendered on the live camera frame.

---

## Requirements

### Requirement 1: Single Shared Camera Pipeline

**User Story:** As a system operator, I want a single camera instance shared across all modules, so that there are no webcam conflicts, resource contention, or duplicate VideoCapture handles.

#### Acceptance Criteria

1. THE Camera_Manager SHALL open exactly one `cv2.VideoCapture` instance for the duration of the application session.
2. WHEN a module requests the current frame, THE Camera_Manager SHALL return the most recently captured frame without opening an additional capture device.
3. IF the camera device cannot be opened at startup, THEN THE Camera_Manager SHALL log a descriptive error message AND raise a recoverable exception; both actions are required — IF either logging or exception raising fails, THE System SHALL treat the failure as a fatal error and exit with a non-zero status code; WHEN the camera opens successfully, THE Camera_Manager SHALL NOT raise any exception; IF the System can only perform one of the two required actions due to implementation constraints, THEN THE System SHALL treat the failure as a fatal error and exit with a non-zero status code.
4. WHEN the application shuts down, THE Camera_Manager SHALL release the `cv2.VideoCapture` instance and free all associated resources.
5. THE Camera_Manager SHALL capture frames at a target resolution of 640×480 pixels as configured in Config.

---

### Requirement 2: Gesture Detection with Stability Controls

**User Story:** As a user, I want my body gestures to be recognised reliably and without repeated accidental triggers, so that I can navigate the interface with confidence.

#### Acceptance Criteria

1. WHEN MediaPipe Pose detects body landmarks in a frame, THE Gesture_Detector SHALL classify the pose into one of the five gestures: LEFT, RIGHT, UP, DOWN, or HOLD.
2. WHEN a gesture is classified, THE Gesture_Detector SHALL apply a configurable cooldown period (default 0.8 seconds) before the same gesture can be emitted again.
3. WHEN a gesture is classified, THE Gesture_Detector SHALL require a minimum confidence score (default 0.6) before emitting the gesture event.
4. IF no pose landmarks are detected in a frame, THEN THE Gesture_Detector SHALL emit no gesture event, retain the previous gesture state, and retain all active cooldown timers unchanged; THE Gesture_Detector SHALL NOT clear or reset any gesture state or cooldown timers when pose tracking is lost.
5. THE Gesture_Detector SHALL use DollarPy template matching for gesture classification, with templates loaded from Config.
6. WHEN a HOLD gesture is sustained for a configurable duration (default 1.5 seconds), THE Gesture_Detector SHALL emit a single confirmed HOLD event.

---

### Requirement 3: Threaded Context Detection

**User Story:** As a user, I want the system to detect my gender and adapt the displayed content without causing frame drops or UI freezing, so that the experience feels smooth and personalised.

#### Acceptance Criteria

1. THE Context_Detector SHALL run DeepFace analysis on a dedicated background thread, separate from the main rendering loop.
2. WHEN a new frame is available, THE Context_Detector SHALL analyse it for gender at a configurable interval (default every 30 frames) rather than every frame.
3. WHEN DeepFace returns a result, THE Context_Detector SHALL update the shared Context value in State_Manager in a thread-safe manner.
4. IF DeepFace raises an exception during analysis, THEN THE Context_Detector SHALL log the error at WARNING level, retain the previous Context value, and keep the background thread running to continue future analysis attempts.
5. WHILE the Context_Detector background thread is running, THE System SHALL maintain the main loop frame rate without blocking on DeepFace results.
6. WHEN the application shuts down, THE Context_Detector SHALL signal the background thread to stop and join it within a configurable timeout (default 2 seconds).

---

### Requirement 4: Non-Blocking Socket Communication

**User Story:** As a system integrator, I want gesture events sent to the remote server without blocking the UI loop, so that network latency or server unavailability never causes the interface to freeze.

#### Acceptance Criteria

1. THE Socket_Manager SHALL send gesture messages to the configured TCP host and port (default 127.0.0.1:9000) using a non-blocking or asynchronous mechanism.
2. WHEN a gesture event is emitted, THE Socket_Manager SHALL serialise it as a JSON object with the fields `gesture`, `context`, `menu_state`, and `timestamp`; THE Socket_Manager MAY also serialise and send messages when no gesture event has occurred, such as for heartbeat or state-sync purposes; serialisation SHALL succeed regardless of whether an actual gesture event triggered the message.
3. IF the TCP connection is lost, THEN THE Socket_Manager SHALL attempt to reconnect at a configurable interval (default every 3 seconds) without blocking the main loop.
4. IF the TCP server is unavailable at startup, THEN THE Socket_Manager SHALL always log a warning and continue operating in offline mode without crashing, even when offline mode is functioning correctly; THE Socket_Manager SHALL log the warning unconditionally — the warning is not suppressed by successful offline operation.
5. THE Socket_Manager SHALL use a background thread or non-blocking socket to queue and send messages independently of the rendering loop.
6. WHEN the application shuts down, THE Socket_Manager SHALL stop the background thread first, then flush any pending messages on the main thread, close the socket, and confirm all resources are released.

---

### Requirement 5: Dynamic Asset Loading with Fallback

**User Story:** As a developer, I want all image and video assets loaded dynamically from configurable paths with graceful fallback, so that missing files never cause NoneType crashes.

#### Acceptance Criteria

1. THE Image_Manager SHALL resolve all asset paths using the base directory defined in Config, with no hardcoded absolute paths anywhere in the codebase.
2. WHEN the application starts, THE Image_Manager SHALL preload all car images into memory and validate that each file was loaded successfully.
3. IF an image file cannot be loaded, THEN THE Image_Manager SHALL log a warning identifying the missing file and substitute a configurable placeholder image.
4. WHEN a view category is requested, THE Image_Manager SHALL return the list of valid (non-None) images for that category.
5. THE Image_Manager SHALL support the following view categories: `front`, `back`, `left`, `right`, `interior`, `male`, and `female`.
6. WHEN the advertisement video file cannot be opened, THE Image_Manager SHALL log a warning and disable advertisement playback without crashing.

---

### Requirement 6: Circular Menu Navigation

**User Story:** As a user, I want to open a radial menu with a gesture and navigate its options using further gestures, so that I can select car categories and settings hands-free.

#### Acceptance Criteria

1. WHEN the UP gesture is detected and Menu_State is `CLOSED`, THE Circular_Menu SHALL transition Menu_State to `OPEN` and render the radial menu overlay on the current frame.
2. WHEN the DOWN gesture is detected and Menu_State is `OPEN`, THE Circular_Menu SHALL transition Menu_State to `CLOSED` and remove the radial menu overlay.
3. WHILE Menu_State is `OPEN`, THE Circular_Menu SHALL display six options arranged radially: Sports Cars, SUVs, Electric Cars, Favorites, Settings, and Exit.
4. WHEN the LEFT or RIGHT gesture is detected and Menu_State is `OPEN`, THE Circular_Menu SHALL advance the highlighted selection to the previous or next option respectively.
5. WHEN the HOLD gesture is confirmed and Menu_State is `OPEN`, THE Circular_Menu SHALL emit a selection event for the currently highlighted option and transition Menu_State to `CLOSED`.
6. THE Circular_Menu SHALL render selection transitions with a smooth animation over a configurable duration (default 150 milliseconds).
7. WHEN the Exit option is selected, THE System SHALL initiate a graceful shutdown sequence.

---

### Requirement 7: Centralised Thread-Safe State Management

**User Story:** As a developer, I want all application state held in a single thread-safe object, so that modules can read and write shared state without race conditions or inconsistency.

#### Acceptance Criteria

1. THE State_Manager SHALL store the canonical values for: current View, current photo index, Menu_State, current Context, last detected Gesture, and application running flag.
2. WHEN any module reads or writes a state field, THE State_Manager SHALL use a threading lock to ensure the operation is atomic.
3. THE State_Manager SHALL expose typed getter and setter methods for each state field; direct attribute access MAY also coexist alongside the typed methods; THE State_Manager SHALL NOT actively prevent direct attribute access when typed methods are available.
4. WHEN the application running flag is set to False, THE State_Manager SHALL notify all modules that are polling the flag to begin their shutdown sequence.
5. THE State_Manager SHALL be initialised once by the Launcher and passed by reference to all modules that require it.

---

### Requirement 8: HUD Overlay Rendering

**User Story:** As a user, I want to see real-time status information overlaid on the camera feed, so that I can understand the system's current state at a glance.

#### Acceptance Criteria

1. THE UI_Renderer SHALL display the current FPS value in the top-left corner of the output frame on every rendered frame.
2. THE UI_Renderer SHALL display the last recognised Gesture name in the top-right corner of the output frame.
3. THE UI_Renderer SHALL display the current Context (gender) as a badge in the bottom-left corner of the output frame.
4. THE UI_Renderer SHALL display the current Menu_State indicator in the bottom-right corner of the output frame.
5. WHEN Menu_State is `OPEN`, THE UI_Renderer SHALL render the Circular_Menu overlay centred on the output frame.
6. THE UI_Renderer SHALL render all overlays without modifying the underlying camera frame data, operating on a copy of the frame.

---

### Requirement 9: Structured Logging

**User Story:** As a developer, I want all system events written to structured log files, so that I can diagnose issues without relying on print statements.

#### Acceptance Criteria

1. THE System SHALL initialise a Python `logging` logger for each module, writing to a log file under the `logs/` directory as configured in Config; logging SHALL succeed even when the `logs/` directory does not yet exist at the time of the first log call.
2. WHEN a module encounters a recoverable error, THE System SHALL log the error at WARNING level with the module name, error type, and a descriptive message.
3. WHEN a module encounters an unrecoverable error, THE System SHALL log the error at ERROR level with a full stack trace before initiating shutdown.
4. THE System SHALL log gesture events at DEBUG level, including the gesture name, confidence score, and timestamp.
5. THE System SHALL log Context changes at INFO level, including the previous and new Context values.
6. IF the `logs/` directory does not exist at startup, THEN THE System SHALL create it before writing any log entries; THE System SHALL only create the directory at startup and is not required to handle cases where the directory is deleted or becomes inaccessible during runtime.

---

### Requirement 10: Configuration-Driven Behaviour

**User Story:** As a developer, I want all tunable values defined in a single configuration module, so that I can adjust thresholds, paths, and parameters without modifying business logic.

#### Acceptance Criteria

1. THE Config module SHALL define named constants for: camera device index, capture resolution, gesture cooldown duration, gesture confidence threshold, HOLD duration, DeepFace analysis interval, socket host, socket port, socket reconnect interval, asset base directory, log directory, target FPS, and menu animation duration.
2. THE System SHALL read all configurable values exclusively from Config; no magic numbers or hardcoded strings SHALL appear in any other module.
3. WHEN a Config value is changed, THE System SHALL apply the new value on the next application start without requiring code changes in any other module.

---

### Requirement 11: Graceful Startup and Shutdown

**User Story:** As a system operator, I want the application to start up cleanly and shut down completely without leaving orphaned threads or open resources, so that it can be reliably restarted.

#### Acceptance Criteria

1. WHEN the Launcher starts, THE System SHALL initialise all modules in the following order: Config, State_Manager, Camera_Manager, Image_Manager, Gesture_Detector, Context_Detector, Socket_Manager, UI_Renderer, Circular_Menu.
2. IF any module fails to initialise, THEN THE Launcher SHALL log the failure and exit immediately with a non-zero status code without attempting to initialise remaining modules.
3. WHEN the user presses the configured quit key (default `q`) or selects Exit from the Circular_Menu, THE Launcher SHALL set the application running flag to False and begin the shutdown sequence; THE System SHALL handle shutdown attempts gracefully regardless of the current application state.
4. WHEN the shutdown sequence begins, THE System SHALL stop all background threads, release the camera, close the socket, and destroy all OpenCV windows within a configurable timeout (default 5 seconds).
5. WHEN all resources have been released, THE Launcher SHALL exit with status code 0.

---

### Requirement 12: Performance Targets

**User Story:** As a user, I want the system to run at a stable frame rate with no perceptible freezing, so that gesture interaction feels responsive.

#### Acceptance Criteria

1. THE System SHALL sustain a minimum of 25 frames per second during normal operation on the target hardware.
2. WHILE the Context_Detector background thread is performing DeepFace analysis, THE System SHALL not drop below 20 frames per second.
3. THE Camera_Manager SHALL skip frames rather than queue them if the processing pipeline falls behind, to prevent latency accumulation.
4. THE System SHALL not allocate new large memory objects (image arrays, model buffers) inside the main rendering loop; all such allocations SHALL occur during initialisation.
5. WHEN the System has been running for 60 minutes, THE System SHALL not exhibit memory growth exceeding 50 MB above the baseline measured at startup.
