# =============================================================================
# camera_manager.py — Single global webcam instance, shared frame provider
#
# Design:
#   A background thread continuously reads frames from ONE VideoCapture.
#   Every other module calls camera_manager.get_frame() — no module ever
#   opens its own VideoCapture.  If the camera disconnects the thread
#   automatically retries.
# =============================================================================

import cv2
import threading
import time
import logging

from utils.config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    CAMERA_RECONNECT_WAIT, LOGS_DIR
)
from utils.helpers import setup_logger
from modules.state_manager import state

import os
_log = setup_logger("camera", os.path.join(LOGS_DIR, "errors.log"))


class CameraManager:
    def __init__(self):
        self._cap      = None
        self._frame    = None
        self._lock     = threading.Lock()
        self._running  = False
        self._thread   = None

    # ── Public API ────────────────────────────────────────────────────────────

    def start(self):
        """Open camera and start background capture thread."""
        # Try to open camera first to validate it's available
        if not self._open_camera():
            error_msg = f"Failed to open camera {CAMERA_INDEX} at startup"
            _log.error(error_msg)
            raise RuntimeError(error_msg)
        
        self._running = True
        self._thread  = threading.Thread(target=self._capture_loop,
                                         name="CameraThread", daemon=True)
        self._thread.start()
        _log.info("CameraManager started.")

    def stop(self):
        self._running = False
        if self._cap and self._cap.isOpened():
            self._cap.release()
        _log.info("CameraManager stopped.")

    def get_frame(self):
        """Return the latest BGR frame, or None if not yet available."""
        with self._lock:
            return self._frame.copy() if self._frame is not None else None

    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _open_camera(self) -> bool:
        """
        Attempt to open the camera device.
        Returns True if successful, False otherwise.
        Logs descriptive error on failure.
        """
        if self._cap and self._cap.isOpened():
            self._cap.release()
        self._cap = cv2.VideoCapture(CAMERA_INDEX)
        if self._cap.isOpened():
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAMERA_WIDTH)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
            _log.info(f"Camera {CAMERA_INDEX} opened successfully at {CAMERA_WIDTH}x{CAMERA_HEIGHT}.")
            return True
        # Log descriptive error message as required by Requirement 1.3
        _log.error(f"Failed to open camera device {CAMERA_INDEX}. "
                   f"Please check: (1) camera is connected, (2) no other application is using it, "
                   f"(3) camera permissions are granted.")
        return False

    def _capture_loop(self):
        state.update(thread_status={**state.thread_status,
                                    "CameraThread": "ok"})
        while self._running:
            # ── (Re)connect ───────────────────────────────────────────────────
            if not self.is_open():
                if not self._open_camera():
                    time.sleep(CAMERA_RECONNECT_WAIT)
                    continue

            ret, frame = self._cap.read()
            if not ret or frame is None:
                _log.warning("Frame read failed — attempting reconnect.")
                self._cap.release()
                time.sleep(CAMERA_RECONNECT_WAIT)
                continue

            frame = cv2.resize(frame, (CAMERA_WIDTH, CAMERA_HEIGHT))
            with self._lock:
                self._frame = frame

            # Update shared state frame counter
            state.set("frame_count", state.frame_count + 1)

        state.update(thread_status={**state.thread_status,
                                    "CameraThread": "stopped"})


# Global singleton
camera_manager = CameraManager()
