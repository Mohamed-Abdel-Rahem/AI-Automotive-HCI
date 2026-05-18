import pathlib

import cv2
import numpy as np


def main():
    out_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "markers"
    out_dir.mkdir(parents=True, exist_ok=True)
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    actions = {
        0: "login",
        1: "open_ar_scene",
        2: "open_page",
        3: "start_scenario",
    }
    for marker_id, action in actions.items():
        marker = cv2.aruco.generateImageMarker(dictionary, marker_id, 600)
        canvas = np.full((760, 760), 255, dtype=np.uint8)
        canvas[80:680, 80:680] = marker
        path = out_dir / f"tuio_marker_{marker_id}_{action}.png"
        cv2.imwrite(str(path), canvas)
        print(path)


if __name__ == "__main__":
    main()
