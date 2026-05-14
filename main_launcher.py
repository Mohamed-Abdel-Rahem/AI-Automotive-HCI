"""
main_launcher.py — AI Automotive Interaction System Entry Point
Run:  python main_launcher.py
Quit: press 'q'
Controls: Q, M, D/A, V
"""

import sys
import time
import cv2
import numpy as np
import os

from utils.config import (
    TARGET_FPS, SHUTDOWN_TIMEOUT, LOGS_DIR,
    CAMERA_WIDTH, CAMERA_HEIGHT
)
from utils.constants import (
    GESTURE_NONE, GESTURE_LEFT, GESTURE_RIGHT,
    GESTURE_UP, GESTURE_DOWN, GESTURE_HOLD,
    VIEW_FRONT, VIEW_BACK, VIEW_LEFT, VIEW_RIGHT, VIEW_INTERIOR,
    GENDER_MALE, GENDER_FEMALE, GENDER_UNKNOWN
)
from utils.helpers import setup_logger

from modules.state_manager  import state
from modules.camera_manager import camera_manager
from modules.image_manager  import image_manager
from modules.gesture_detector import gesture_detector
from modules.context_detector import context_detector   # ✅ تم تفعيله
from modules.socket_manager import socket_manager
from modules.ui_renderer    import ui_renderer
from modules.circular_menu  import circular_menu
from modules.bluetooth_server import bluetooth_server

_log = setup_logger("main", os.path.join(LOGS_DIR, "errors.log"))

_VIEW_CYCLE = [VIEW_FRONT, VIEW_BACK, VIEW_LEFT, VIEW_RIGHT, VIEW_INTERIOR]

# =============================================================================
# Initialisation
# =============================================================================

def _initialize_modules() -> bool:
    try:
        _log.info("=== Starting AI Automotive Interaction System ===")
        camera_manager.start()
        _log.info("✓ Camera_Manager")
        image_manager.load_all()
        _log.info("✓ Image_Manager")
        gesture_detector.start()
        _log.info("✓ Gesture_Detector")
        context_detector.start()           # ✅ تم التفعيل
        _log.info("✓ Context_Detector")
        socket_manager.start()
        _log.info("✓ Socket_Manager")
        bluetooth_server.start()
        _log.info("✓ Bluetooth_Server")
        _log.info("=== All modules initialized ===")
        return True
    except Exception as e:
        _log.error(f"Initialization failed: {type(e).__name__}: {e}", exc_info=True)
        return False

# =============================================================================
# Gesture handling (نفس السابق لكن مع طباعة إضافية)
# =============================================================================

def _handle_gesture():
    gesture = state.get("last_gesture")
    if gesture == GESTURE_NONE:
        return
    print(f"[MAIN] Gesture detected: {gesture}")
    state.set("last_gesture", GESTURE_NONE)
    menu_open = state.get("menu_open")

    if gesture == GESTURE_UP:
        if not menu_open:
            circular_menu.open()
            _log.info("Menu opened via gesture")
    elif gesture == GESTURE_DOWN:
        if menu_open:
            circular_menu.close()
            _log.info("Menu closed via gesture")
    elif gesture == GESTURE_LEFT:
        if menu_open:
            circular_menu.navigate(-1)
            _log.info(f"Menu ← : {circular_menu.get_selected_item()}")
        else:
            _prev_image()
            _log.info("Previous image")
    elif gesture == GESTURE_RIGHT:
        if menu_open:
            circular_menu.navigate(1)
            _log.info(f"Menu → : {circular_menu.get_selected_item()}")
        else:
            _next_image()
            _log.info("Next image")
    elif gesture == GESTURE_HOLD:
        if menu_open:
            item = circular_menu.get_selected_item()
            _log.info(f"Menu HOLD selected: {item}")
            if item == "Exit":
                state.set("running", False)
            circular_menu.close()
        else:
            _log.info("HOLD outside menu — no action")

def _next_image():
    view = state.get("current_view")
    idx = state.get("photo_index")
    total = image_manager.view_length(view)
    new = (idx + 1) % total if total else 0
    state.set("photo_index", new)

def _prev_image():
    view = state.get("current_view")
    idx = state.get("photo_index")
    total = image_manager.view_length(view)
    new = (idx - 1) % total if total else 0
    state.set("photo_index", new)

def _cycle_view():
    current = state.get("current_view")
    i = _VIEW_CYCLE.index(current) if current in _VIEW_CYCLE else 0
    nxt = _VIEW_CYCLE[(i + 1) % len(_VIEW_CYCLE)]
    state.set("current_view", nxt)
    state.set("photo_index", 0)

# =============================================================================
# Car image compositing (بدون تغيير)
# =============================================================================

def _composite_car_image(frame: np.ndarray) -> np.ndarray:
    view = state.get("current_view")
    idx = state.get("photo_index")
    gender = state.get("gender")
    car_img = image_manager.get_car_image(view, idx)
    thumb_w = CAMERA_WIDTH // 4
    thumb_h = CAMERA_HEIGHT // 4
    car_thumb = cv2.resize(car_img, (thumb_w, thumb_h))
    border = 2
    x, y = 8, 44
    overlay = frame.copy()
    cv2.rectangle(overlay, (x - border, y - border), (x + thumb_w + border, y + thumb_h + border + 16), (10, 10, 10), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
    frame[y:y + thumb_h, x:x + thumb_w] = car_thumb
    label = f"{view.upper()} [{idx + 1}/{image_manager.view_length(view)}]"
    cv2.putText(frame, label, (x, y + thumb_h + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (200, 200, 200), 1, cv2.LINE_AA)
    if gender in (GENDER_MALE, GENDER_FEMALE):
        badge_color = (255, 180, 80) if gender == GENDER_MALE else (200, 100, 255)
        cv2.putText(frame, gender, (x, y + thumb_h + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.35, badge_color, 1, cv2.LINE_AA)
    return frame

# =============================================================================
# Shutdown
# =============================================================================

def _shutdown():
    _log.info("=== Graceful shutdown ===")
    t0 = time.time()
    try:
        context_detector.stop()
        gesture_detector.stop()
        socket_manager.stop()
        bluetooth_server.stop()
        camera_manager.stop()
        cv2.destroyAllWindows()
        _log.info(f"Shutdown in {time.time() - t0:.2f}s")
    except Exception as e:
        _log.error(f"Shutdown error: {e}", exc_info=True)

# =============================================================================
# Main loop
# =============================================================================

def main():
    if not _initialize_modules():
        _log.error("Init failed — exiting.")
        sys.exit(1)

    frame_delay = int(1000 / TARGET_FPS)
    _log.info(f"Main loop @ {TARGET_FPS} FPS  |  Q=quit  M=menu  V=view  A/D=image")

    try:
        while state.get("running"):
            frame = camera_manager.get_frame()
            if frame is None:
                time.sleep(0.01)
                continue

            # تحديث الإيماءات
            gesture_detector.update(frame)

            # كشف ArUco markers (TUIO)
            try:
                aruco_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
                aruco_params = cv2.aruco.DetectorParameters_create()
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                corners, ids, _ = cv2.aruco.detectMarkers(gray, aruco_dict, parameters=aruco_params)
                if ids is not None:
                    cv2.aruco.drawDetectedMarkers(frame, corners, ids)
                    for marker_id in ids.flatten():
                        print(f"[TUIO] Marker {marker_id} detected")
                        if marker_id == 0:
                            state.set("current_view", VIEW_FRONT)
                        elif marker_id == 1:
                            state.set("current_view", VIEW_INTERIOR)
            except:
                pass

            _handle_gesture()
            frame = _composite_car_image(frame)
            frame = circular_menu.draw(frame)
            frame = ui_renderer.render(frame)

            cv2.imshow("AI Automotive Interaction System", frame)
            key = cv2.waitKey(frame_delay) & 0xFF

            if key == ord('q'):
                state.set("running", False)
            elif key == ord('m'):
                if state.get("menu_open"):
                    circular_menu.close()
                else:
                    circular_menu.open()
            elif key == ord('v'):
                _cycle_view()
            elif key in (ord('d'), 83):
                _next_image()
            elif key in (ord('a'), 81):
                _prev_image()

            if not state.get("running"):
                break

    except KeyboardInterrupt:
        _log.info("KeyboardInterrupt")
        state.set("running", False)
    except Exception as e:
        _log.error(f"Main loop error: {type(e).__name__}: {e}", exc_info=True)
        state.set("running", False)
    finally:
        _shutdown()
        _log.info("Exit 0")
        sys.exit(0)

if __name__ == "__main__":
    main()