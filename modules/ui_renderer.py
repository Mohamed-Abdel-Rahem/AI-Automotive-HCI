# =============================================================================
# ui_renderer.py — HUD overlay renderer
#
# Draws onto the camera frame (in order):
#   1. Car image thumbnail (top-left, context-driven)
#   2. Pose skeleton landmarks
#   3. Gesture flash banner
#   4. Top bar  (FPS / MODE / SOCKET)
#   5. Bottom bar (GESTURE / CONTEXT / MENU)
#   6. Debug panel (when DEBUG_MODE=True)
# =============================================================================

import cv2
import numpy as np
import time

from utils.config import (
    HUD_COLOR_OK, HUD_COLOR_WARN, HUD_COLOR_ERR,
    DEBUG_MODE, CAMERA_WIDTH, CAMERA_HEIGHT
)
from modules.state_manager import state

# ── Optional MediaPipe drawing import ────────────────────────────────────────
try:
    import mediapipe as mp
    _mp_drawing       = mp.solutions.drawing_utils
    _mp_pose          = mp.solutions.pose
    _POSE_STYLE       = _mp_drawing.DrawingSpec(color=(0, 255, 180), thickness=2, circle_radius=3)
    _CONN_STYLE       = _mp_drawing.DrawingSpec(color=(0, 180, 255), thickness=2)
    _MP_DRAW_OK       = True
except ImportError:
    _MP_DRAW_OK = False

# Gesture flash: show a large banner for this many seconds after detection
_GESTURE_FLASH_DURATION = 1.0


class UIRenderer:
    def __init__(self):
        self._fps_times = []

    # ── Public API ────────────────────────────────────────────────────────────

    def render(self, frame: np.ndarray) -> np.ndarray:
        """Draw all HUD elements onto frame and return it."""
        self._update_fps()
        self._draw_pose_landmarks(frame)
        self._draw_gesture_flash(frame)
        self._draw_top_bar(frame)
        self._draw_bottom_bar(frame)
        if DEBUG_MODE:
            self._draw_debug_panel(frame)
        return frame

    # ── FPS ───────────────────────────────────────────────────────────────────

    def _update_fps(self):
        now = time.time()
        self._fps_times.append(now)
        self._fps_times = [t for t in self._fps_times if now - t < 1.0]
        state.set("fps", len(self._fps_times))

    # ── Pose skeleton ─────────────────────────────────────────────────────────

    def _draw_pose_landmarks(self, frame: np.ndarray):
        if not _MP_DRAW_OK:
            return
        landmarks = state.get("pose_landmarks")
        if landmarks is None:
            return
        _mp_drawing.draw_landmarks(
            frame,
            landmarks,
            _mp_pose.POSE_CONNECTIONS,
            landmark_drawing_spec=_POSE_STYLE,
            connection_drawing_spec=_CONN_STYLE,
        )

    # ── Gesture flash banner ──────────────────────────────────────────────────

    def _draw_gesture_flash(self, frame: np.ndarray):
        gesture   = state.get("last_gesture")
        g_time    = state.get("gesture_time")
        if gesture == "NONE" or gesture is None:
            return
        elapsed = time.time() - g_time
        if elapsed > _GESTURE_FLASH_DURATION:
            return

        # Fade alpha over the flash duration
        alpha = 1.0 - (elapsed / _GESTURE_FLASH_DURATION)
        h, w  = frame.shape[:2]

        # Arrow direction indicator
        arrow_map = {
            "LEFT":  "<-- LEFT",
            "RIGHT": "RIGHT -->",
            "UP":    "UP",
            "DOWN":  "DOWN",
            "HOLD":  "[ HOLD ]",
        }
        text  = arrow_map.get(gesture, gesture)
        font  = cv2.FONT_HERSHEY_DUPLEX
        scale = 1.4
        thick = 2
        (tw, th), _ = cv2.getTextSize(text, font, scale, thick)
        tx = (w - tw) // 2
        ty = h // 2

        # Semi-transparent background pill
        pad = 14
        overlay = frame.copy()
        cv2.rectangle(overlay,
                      (tx - pad, ty - th - pad),
                      (tx + tw + pad, ty + pad),
                      (10, 10, 10), -1)
        cv2.addWeighted(overlay, alpha * 0.7, frame, 1 - alpha * 0.7, 0, frame)

        # Text with outline
        color = (0, 255, 180)
        cv2.putText(frame, text, (tx, ty), font, scale, (0, 0, 0), thick + 2, cv2.LINE_AA)
        cv2.putText(frame, text, (tx, ty), font, scale, color,     thick,     cv2.LINE_AA)

    # ── Top bar ───────────────────────────────────────────────────────────────

    def _draw_top_bar(self, frame: np.ndarray):
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 36), (10, 10, 10), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        fps   = state.fps
        mode  = state.mode
        color = HUD_COLOR_OK if fps >= 20 else HUD_COLOR_WARN

        cv2.putText(frame, f"FPS: {fps:02d}", (8, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1, cv2.LINE_AA)
        cv2.putText(frame, f"MODE: {mode}", (w // 2 - 50, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)

        sock_color = HUD_COLOR_OK if state.socket_connected else HUD_COLOR_ERR
        sock_text  = "SOCKET: ON" if state.socket_connected else "SOCKET: OFF"
        cv2.putText(frame, sock_text, (w - 140, 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, sock_color, 1, cv2.LINE_AA)

    # ── Bottom bar ────────────────────────────────────────────────────────────

    def _draw_bottom_bar(self, frame: np.ndarray):
        h, w = frame.shape[:2]
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h - 40), (w, h), (10, 10, 10), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        gesture = state.last_gesture
        conf    = state.gesture_confidence
        gender  = state.gender
        emotion = state.emotion

        g_color = HUD_COLOR_OK if gesture not in ("NONE", None) else (120, 120, 120)
        cv2.putText(frame, f"GESTURE: {gesture} ({conf:.0%})",
                    (8, h - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, g_color, 1, cv2.LINE_AA)

        ctx_text = f"CONTEXT: {gender} | {emotion}"
        cv2.putText(frame, ctx_text, (w // 2 - 90, h - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 255), 1, cv2.LINE_AA)

        menu_text = "MENU: OPEN" if state.menu_open else "MENU: CLOSED"
        m_color   = HUD_COLOR_WARN if state.menu_open else (120, 120, 120)
        cv2.putText(frame, menu_text, (w - 140, h - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, m_color, 1, cv2.LINE_AA)

    # ── Debug panel ───────────────────────────────────────────────────────────

    def _draw_debug_panel(self, frame: np.ndarray):
        from modules.circular_menu import circular_menu  # local import avoids circular dep
        h, w = frame.shape[:2]
        panel_w, panel_h = 240, 180
        x, y = w - panel_w - 8, 44

        overlay = frame.copy()
        cv2.rectangle(overlay, (x, y), (x + panel_w, y + panel_h), (10, 10, 10), -1)
        cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
        cv2.rectangle(frame, (x, y), (x + panel_w, y + panel_h), (50, 50, 50), 1)

        view      = state.current_view
        idx       = state.photo_index
        menu_item = circular_menu.get_selected_item()

        lines = [
            ("-- DEBUG --",                          (0, 200, 255)),
            (f"FPS:        {state.fps}",             HUD_COLOR_OK),
            (f"Gesture:    {state.last_gesture}",    HUD_COLOR_OK),
            (f"Conf:       {state.gesture_confidence:.0%}", (200, 200, 200)),
            (f"Pose:       {'YES' if state.pose_detected else 'NO'}",
             HUD_COLOR_OK if state.pose_detected else HUD_COLOR_ERR),
            (f"Gender:     {state.gender}",          (200, 200, 200)),
            (f"Emotion:    {state.emotion}",         (200, 200, 200)),
            (f"Distance:   {state.user_distance}",   (200, 200, 200)),
            (f"View:       {view}[{idx}]",           (200, 200, 200)),
            (f"Menu item:  {menu_item}",             (200, 200, 200)),
        ]

        for i, (text, color) in enumerate(lines):
            ty = y + 16 + i * 16
            cv2.putText(frame, text, (x + 6, ty),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.37, color, 1, cv2.LINE_AA)

        # Thread status rows at bottom of panel
        ty = y + panel_h - 6
        for name, status in list(state.thread_status.items()):
            sc = HUD_COLOR_OK if status == "ok" else HUD_COLOR_ERR
            cv2.putText(frame, f"{name[:14]}: {status}", (x + 6, ty),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.30, sc, 1, cv2.LINE_AA)
            ty -= 12


# Global singleton
ui_renderer = UIRenderer()
