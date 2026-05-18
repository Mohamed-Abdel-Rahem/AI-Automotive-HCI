import pathlib

import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from modules.camera_tuio_marker_detector import camera_tuio_marker_detector

from modules.circular_menu import circular_menu

from modules.state_manager import state

from utils.config import CAMERA_INDEX




def _draw_help(frame):

    lines = [

        "Camera TUIO Marker Test",

        "Use PDF markers on phone after calibration",

        "0=open menu  1=rotate menu  2=select  3=close  4=AR/content",

        f"Detected marker: {state.get('detected_marker_id')}",

        f"Last command: {(state.get('last_command') or {}).get('command')}",

        f"Menu open: {state.get('menu_open')}  Selected: {circular_menu.get_selected_item()}",

        "Q=quit",

    ]

    y = 28

    for i, line in enumerate(lines):

        color = (0, 255, 255) if i == 0 else (255, 255, 255)

        cv2.putText(frame, line, (18, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2, cv2.LINE_AA)

        y += 26



def main():

    camera_tuio_marker_detector.reload_templates()

    templates = state.get("camera_marker_templates")

    print(f"Loaded templates: {templates}")

    if not templates:

        print("No camera templates found. Run scripts/calibrate_camera_tuio_markers.py first.")

    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():

        print("Camera did not open")

        return

    while True:

        ok, frame = cap.read()

        if not ok:

            continue

        frame = camera_tuio_marker_detector.update(frame)

        frame = circular_menu.draw(frame)

        _draw_help(frame)

        cv2.imshow("Camera TUIO Marker Test", frame)

        key = cv2.waitKey(30) & 0xFF

        if key in (ord("q"), ord("Q"), 27):

            break

    cap.release()

    cv2.destroyAllWindows()



if __name__ == "__main__":

    main()
