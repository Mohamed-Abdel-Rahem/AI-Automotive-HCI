import pathlib

import sys

import time

import cv2

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from modules.circular_menu import circular_menu

from modules.state_manager import state

from modules.tuio_receiver import tuio_receiver



def _draw_text(frame, selected_item, angle):

    lines = [

        "TUIO Marker Menu Visual Test",

        "Press 0 = Marker 0 Open Menu",

        "Press 1 = Marker 1 Rotate Right / Next Item",

        "Press 2 = Marker 2 Select Current Item",

        "Press 3 = Marker 3 Close Menu",

        "Press Q = Quit",

        f"Menu open: {state.get('menu_open')}",

        f"Selected item: {selected_item}",

        f"Last marker: {state.get('detected_marker_id')}",

        f"Last command: {(state.get('last_command') or {}).get('command')}",

        f"Rotation angle: {angle:.2f}",

    ]

    y = 30

    for idx, line in enumerate(lines):

        color = (0, 220, 255) if idx == 0 else (240, 240, 240)

        cv2.putText(frame, line, (25, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, color, 2, cv2.LINE_AA)

        y += 30



def main():

    state.set("running", True)

    state.set("menu_open", False)

    state.set("menu_selected", 0)

    angle = 0.0

    try:

        while True:

            frame = np.zeros((480, 640, 3), dtype=np.uint8)

            frame[:] = (28, 28, 28)

            selected_item = circular_menu.get_selected_item()

            _draw_text(frame, selected_item, angle)

            frame = circular_menu.draw(frame)

            cv2.imshow("TUIO Marker Menu Test", frame)

            key = cv2.waitKey(30) & 0xFF

            if key in (ord("q"), ord("Q"), 27):

                break

            if key == ord("0"):

                tuio_receiver._execute_symbol(0)

            elif key == ord("1"):

                angle += 0.45

                tuio_receiver._handle_rotation_marker(1, angle)

            elif key == ord("2"):

                tuio_receiver._execute_symbol(2)

            elif key == ord("3"):

                tuio_receiver._execute_symbol(3)

            time.sleep(0.01)

    finally:

        cv2.destroyAllWindows()



if __name__ == "__main__":

    main()
