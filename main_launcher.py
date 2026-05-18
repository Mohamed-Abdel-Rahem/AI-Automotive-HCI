













import sys

import time

import cv2

import numpy as np

import os



from utils.config import (

    TARGET_FPS, SHUTDOWN_TIMEOUT, LOGS_DIR,

    CAMERA_WIDTH, CAMERA_HEIGHT,

    YOLO_CFG_PATH, YOLO_WEIGHTS_PATH, YOLO_LABELS_PATH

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

from modules.context_detector import context_detector                

from modules.socket_manager import socket_manager

from modules.ui_renderer    import ui_renderer

from modules.circular_menu  import circular_menu

from modules.bluetooth_server import bluetooth_server

from modules.object_tracker import object_tracker

from modules.laser_tracker import laser_tracker

from modules.marker_detector import marker_detector

from modules.camera_tuio_marker_detector import camera_tuio_marker_detector

from modules.tuio_receiver import tuio_receiver

from modules.gaze_tracker import gaze_tracker

from modules.hand_menu_controller import hand_menu_controller

from modules.adaptive_service import adaptive_service

from modules.face_identity import face_identity_service
from modules.event_dispatcher import publish_command



_log = setup_logger("main", os.path.join(LOGS_DIR, "errors.log"))



_VIEW_CYCLE = [VIEW_FRONT, VIEW_BACK, VIEW_LEFT, VIEW_RIGHT, VIEW_INTERIOR]
_last_shape_command_ts = 0.0



                                                                               

                

                                                                               



def _initialize_modules() -> bool:

    try:

        _log.info("=== Starting AI Automotive Interaction System ===")

        camera_manager.start()

        _log.info("✓ Camera_Manager")

        image_manager.load_all()

        _log.info("✓ Image_Manager")

        gesture_detector.start()

        _log.info("✓ Gesture_Detector")

        context_detector.start()          

        _log.info("✓ Context_Detector")

        socket_manager.start()

        _log.info("✓ Socket_Manager")

        bluetooth_server.start()

        tuio_receiver.start()

        _log.info("✓ Bluetooth_Server")

        object_tracker.load_yolo(YOLO_CFG_PATH, YOLO_WEIGHTS_PATH, YOLO_LABELS_PATH)

        _log.info("✓ PhaseIII/IV services")

        _log.info("=== All modules initialized ===")

        return True

    except Exception as e:

        _log.error(f"Initialization failed: {type(e).__name__}: {e}", exc_info=True)

        return False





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



def _execute_shape_action(shape: str):

    if shape == "Circle":

        circular_menu.open()

    elif shape == "Square":

        _cycle_view()

    elif shape == "Triangle":

        if state.get("menu_open"):

            circular_menu.close()

        else:

            _prev_image()

    elif shape == "Zigzag":

        state.set("current_view", VIEW_INTERIOR)

        state.set("photo_index", 0)


def _trigger_shape_action(shape: str, source: str = "manual"):

    command_map = {

        "Circle": "OPEN_MENU",

        "Square": "CHANGE_CONTENT",

        "Triangle": "BACK",

        "Zigzag": "CONTROL_AR_OBJECT",

    }

    state.update(last_shape=shape, gesture_confidence=1.0)

    _execute_shape_action(shape)

    publish_command(source, command_map.get(shape, "TRAJECTORY_ACTION"), {"shape": shape, "confidence": 1.0})

    print(f"[DEMO] {shape} -> {command_map.get(shape)}")


def _handle_shape_command():

    global _last_shape_command_ts

    command = state.get("last_command")

    if not command:

        return

    ts = command.get("timestamp", 0.0)

    if ts == _last_shape_command_ts:

        return

    source = command.get("source")

    payload = command.get("payload") or {}

    shape = payload.get("shape")

    if source not in ("skeleton", "object", "laser") or shape not in ("Circle", "Square", "Triangle", "Zigzag"):

        return

    _last_shape_command_ts = ts

    _execute_shape_action(shape)

    print(f"[ACTION] {source} {shape} executed locally")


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



def _composite_car_image(frame: np.ndarray) -> np.ndarray:

    view = state.get("current_view")

    idx = state.get("photo_index")

    gender = state.get("gender")

    car_img = image_manager.get_car_image(view, idx)

    thumb_w = CAMERA_WIDTH // 4

    thumb_h = CAMERA_HEIGHT // 4

    car_thumb = cv2.resize(car_img, (thumb_w, thumb_h))

    border = 2

    gaze = state.get("gaze_direction")

    if gaze == "right":

        x = CAMERA_WIDTH - thumb_w - 8

    elif gaze == "center":

        x = (CAMERA_WIDTH - thumb_w) // 2

    else:

        x = 8

    y = 44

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


def _face_user_id_from_name(name: str) -> str:

    cleaned = "".join(ch.lower() if ch.isalnum() else "_" for ch in name.strip())

    cleaned = "_".join(part for part in cleaned.split("_") if part)

    return f"face_{cleaned or int(time.time())}"


def _draw_face_prompt(frame: np.ndarray, active: bool, name: str, status: str):

    if not active and not status:

        return frame

    h, w = frame.shape[:2]

    box_w, box_h = 500, 112

    x = max(10, (w - box_w) // 2)

    y = max(10, (h - box_h) // 2)

    overlay = frame.copy()

    cv2.rectangle(overlay, (x, y), (x + box_w, y + box_h), (8, 8, 8), -1)

    cv2.addWeighted(overlay, 0.78, frame, 0.22, 0, frame)

    cv2.rectangle(frame, (x, y), (x + box_w, y + box_h), (0, 220, 255), 2)

    if active:

        cv2.putText(frame, "FACE ENROLLMENT", (x + 18, y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 220, 255), 2, cv2.LINE_AA)

        cv2.putText(frame, f"Name: {name}_", (x + 18, y + 64), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)

        cv2.putText(frame, "Enter = save    Esc = cancel    Backspace = delete", (x + 18, y + 94), cv2.FONT_HERSHEY_SIMPLEX, 0.43, (190, 190, 190), 1, cv2.LINE_AA)

    else:

        cv2.putText(frame, status, (x + 18, y + 62), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)

    return frame





def _shutdown():

    _log.info("=== Graceful shutdown ===")

    t0 = time.time()

    try:

        context_detector.stop()

        gesture_detector.stop()

        socket_manager.stop()

        bluetooth_server.stop()

        tuio_receiver.stop()

        gaze_tracker.stop()

        hand_menu_controller.stop()

        adaptive_service.persist_layout()

        camera_manager.stop()

        cv2.destroyAllWindows()

        _log.info(f"Shutdown in {time.time() - t0:.2f}s")

    except Exception as e:

        _log.error(f"Shutdown error: {e}", exc_info=True)



def main():

    if not _initialize_modules():

        _log.error("Init failed — exiting.")

        sys.exit(1)



    frame_delay = int(1000 / TARGET_FPS)

    _log.info(f"Main loop @ {TARGET_FPS} FPS  |  Q=quit  M=menu  V=view  A/D=image")

    face_enroll_mode = False

    face_enroll_name = ""

    face_status = ""

    face_status_until = 0.0



    try:

        while state.get("running"):

            frame = camera_manager.get_frame()

            if frame is None:

                time.sleep(0.01)

                continue

            raw_frame = frame.copy()



                                               

            gesture_detector.update(frame)

            hand_menu_controller.update(frame)

            gaze_tracker.update(frame)



            tracking_mode = state.get("active_tracking_mode")

            if tracking_mode == "object":

                object_tracker.update(frame)

            elif tracking_mode == "laser":

                laser_tracker.update(frame)



            frame = marker_detector.update(frame)

            frame = camera_tuio_marker_detector.update(frame)

            adaptive_service.update()

            _handle_shape_command()



            _handle_gesture()

            frame = _composite_car_image(frame)

            frame = circular_menu.draw(frame)

            frame = ui_renderer.render(frame)

            if time.time() > face_status_until:

                face_status = ""

            frame = _draw_face_prompt(frame, face_enroll_mode, face_enroll_name, face_status)



            cv2.imshow("AI Automotive Interaction System", frame)

            key = cv2.waitKey(frame_delay) & 0xFF

            if face_enroll_mode:

                if key in (13, 10):

                    name = face_enroll_name.strip()

                    if name:

                        user_id = _face_user_id_from_name(name)

                        print(f"[FACE] Saving face for {name}...")

                        record = face_identity_service.register_from_frame(raw_frame, user_id, name=name)

                        if record:

                            face_status = f"Saved face: {name}"

                        else:

                            face_status = "Face save failed. Improve light and try again."

                        face_status_until = time.time() + 3.0

                    face_enroll_mode = False

                    face_enroll_name = ""

                    continue

                if key == 27:

                    face_enroll_mode = False

                    face_enroll_name = ""

                    face_status = "Face enrollment cancelled"

                    face_status_until = time.time() + 2.0

                    continue

                if key in (8, 127):

                    face_enroll_name = face_enroll_name[:-1]

                    continue

                if 32 <= key <= 126 and len(face_enroll_name) < 28:

                    face_enroll_name += chr(key)

                    continue

                continue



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

            elif key == ord('1'):

                state.set("active_tracking_mode", "skeleton")

            elif key == ord('2'):

                state.set("active_tracking_mode", "object")

            elif key == ord('3'):

                state.set("active_tracking_mode", "laser")

            elif key == ord('c'):

                _trigger_shape_action("Circle")

            elif key == ord('r'):

                _trigger_shape_action("Square")

            elif key == ord('t'):

                _trigger_shape_action("Triangle")

            elif key == ord('z'):

                _trigger_shape_action("Zigzag")

            elif key == ord('f'):

                face_enroll_mode = True

                face_enroll_name = ""

                face_status = ""

            elif key == ord('i'):

                print("[FACE] Identifying current face...")

                record = face_identity_service.identify_from_frame(raw_frame)

                if record:

                    profile = state.get("user_profile") or {}

                    name = profile.get("name") or record.get("user_id")

                    face_status = f"Recognized: {name}"

                else:

                    face_status = "Face not recognized. Press F to enroll."

                face_status_until = time.time() + 3.0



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

