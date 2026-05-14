# =============================================================================
# state_manager.py — Thread-safe centralised application state
# All modules read/write state through this single object.
# =============================================================================

import threading
import time
from utils.constants import (
    MODE_IDLE, GESTURE_NONE, GENDER_UNKNOWN,
    EMOTION_UNKNOWN, VIEW_FRONT
)


class AppState:
    """
    Single source of truth for the entire application.
    All fields are protected by one RLock so any thread can safely
    read or write without deadlocking.
    """

    def __init__(self):
        self._lock = threading.RLock()

        # ── Application ───────────────────────────────────────────────────────
        self.running          = True
        self.mode             = MODE_IDLE        # IDLE / ACTIVE / MENU / AD

        # ── Camera ────────────────────────────────────────────────────────────
        self.latest_frame     = None             # numpy array, BGR
        self.frame_count      = 0
        self.fps              = 0.0

        # ── Gesture ───────────────────────────────────────────────────────────
        self.last_gesture     = GESTURE_NONE
        self.gesture_confidence = 0.0
        self.gesture_time     = 0.0              # epoch of last accepted gesture
        self.pose_detected    = False
        self.hold_active      = False
        self.pose_landmarks   = None             # mediapipe NormalizedLandmarkList

        # ── Context / DeepFace ────────────────────────────────────────────────
        self.gender           = GENDER_UNKNOWN
        self.emotion          = EMOTION_UNKNOWN
        self.face_detected    = False
        self.user_distance    = "unknown"        # "near" / "far" / "unknown"
        self.attention        = False

        # ── Car viewer ────────────────────────────────────────────────────────
        self.current_view     = VIEW_FRONT
        self.photo_index      = 0
        self.playing_ad       = False

        # ── Circular menu ─────────────────────────────────────────────────────
        self.menu_open        = False
        self.menu_selected    = 0                # index into MENU_ITEMS
        self.menu_anim_angle  = 0.0              # current animated rotation

        # ── Socket ────────────────────────────────────────────────────────────
        self.socket_connected = False
        self.last_socket_msg  = ""

        # ── Debug ─────────────────────────────────────────────────────────────
        self.thread_status    = {}               # name → "ok" / "error"

    # ── Thread-safe property helpers ─────────────────────────────────────────

    def get(self, attr):
        with self._lock:
            return getattr(self, attr)

    def set(self, attr, value):
        with self._lock:
            setattr(self, attr, value)

    def update(self, **kwargs):
        """Update multiple fields atomically."""
        with self._lock:
            for k, v in kwargs.items():
                setattr(self, k, v)

    def snapshot(self) -> dict:
        """Return a shallow copy of all public fields as a dict."""
        with self._lock:
            return {k: v for k, v in self.__dict__.items()
                    if not k.startswith("_")}


# Global singleton — import this everywhere
state = AppState()
