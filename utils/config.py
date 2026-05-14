# =============================================================================
# config.py — Central configuration for the AI Automotive Interaction System
# ALL tunable values live here. No hardcoded values anywhere else.
# =============================================================================

import os
import sys

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR  = os.path.join(BASE_DIR, "Car phaseII")   # legacy asset folder
ASSETS_DIR = os.path.join(BASE_DIR, "assets")        # new structured assets
LOGS_DIR   = os.path.join(BASE_DIR, "logs")

# ── Camera ────────────────────────────────────────────────────────────────────
CAMERA_INDEX          = 0
CAMERA_WIDTH          = 640
CAMERA_HEIGHT         = 480
CAMERA_RECONNECT_WAIT = 2.0   # seconds before retrying after disconnect

# ── FPS ───────────────────────────────────────────────────────────────────────
TARGET_FPS            = 30
FRAME_SKIP_THRESHOLD  = 15    # if FPS drops below this, skip DeepFace that frame

# ── Gesture Detection ─────────────────────────────────────────────────────────
GESTURE_COOLDOWN      = 0.8   # seconds between accepted gestures (reduced from 1.2)
HOLD_FRAMES           = 45    # consecutive frames wrist must be still for HOLD
HOLD_STILL_THRESHOLD  = 15    # pixel radius for "still" detection

# MediaPipe Pose
POSE_DETECTION_CONF   = 0.5
POSE_TRACKING_CONF    = 0.5

# MediaPipe Hands
HAND_DETECTION_CONF   = 0.5
HAND_TRACKING_CONF    = 0.5

# ── DeepFace / Context ────────────────────────────────────────────────────────
DEEPFACE_INTERVAL     = 30    # analyze every N frames
DEEPFACE_ACTIONS      = ["gender", "emotion"]
DEEPFACE_ENFORCE      = False  # enforce_detection=False prevents crash on no face
FACE_DISTANCE_THRESH  = 0.25  # normalized face bbox height; below = far away

# ── Socket ────────────────────────────────────────────────────────────────────
SOCKET_HOST           = "127.0.0.1"
SOCKET_PORT           = 9000
SOCKET_TIMEOUT        = 2.0
SOCKET_RECONNECT_WAIT = 3.0   # seconds between reconnect attempts

# ── Circular Menu ─────────────────────────────────────────────────────────────
MENU_ITEMS = ["Sports Cars", "SUVs", "Electric Cars", "Favorites", "Settings", "Exit"]
MENU_RADIUS          = 160   # outer radius in pixels
MENU_INNER_RADIUS    = 55    # inner (hole) radius
MENU_CENTER_X        = 320   # default center x (updated at runtime)
MENU_CENTER_Y        = 240   # default center y
MENU_ANIM_SPEED      = 0.12  # lerp factor per frame (0-1)
MENU_HIGHLIGHT_COLOR = (0, 220, 255)   # BGR cyan
MENU_BASE_COLOR      = (30, 30, 30)
MENU_TEXT_COLOR      = (255, 255, 255)
MENU_ALPHA           = 0.72  # overlay transparency

# ── Car Image Switching ───────────────────────────────────────────────────────
CAR_DISPLAY_INTERVAL  = 2.0  # seconds between auto-cycling gender images

# ── UI / HUD ──────────────────────────────────────────────────────────────────
HUD_FONT              = 0    # cv2.FONT_HERSHEY_SIMPLEX
HUD_FONT_SCALE        = 0.55
HUD_THICKNESS         = 1
HUD_COLOR_OK          = (0, 255, 120)
HUD_COLOR_WARN        = (0, 200, 255)
HUD_COLOR_ERR         = (0, 60, 255)
HUD_BG_ALPHA          = 0.45

# ── Shutdown ──────────────────────────────────────────────────────────────────
SHUTDOWN_TIMEOUT      = 5.0    # seconds for all threads to stop

# ── Debug Mode ────────────────────────────────────────────────────────────────
DEBUG_MODE            = True   # set False to hide debug overlay
