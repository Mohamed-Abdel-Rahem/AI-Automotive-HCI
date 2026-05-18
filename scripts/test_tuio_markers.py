import pathlib

import cv2


def main():
    marker_dir = pathlib.Path(__file__).resolve().parents[1] / "assets" / "markers"
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    params = cv2.aruco.DetectorParameters()
    actions = {
        0: "MARKER_LOGIN",
        1: "OPEN_AR_SCENE",
        2: "OPEN_PAGE",
        3: "START_SCENARIO",
    }
    for path in sorted(marker_dir.glob("tuio_marker_*.png")):
        image = cv2.imread(str(path))
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = cv2.aruco.detectMarkers(gray, dictionary, parameters=params)
        if ids is None:
            print(f"FAIL | {path.name} | no marker detected")
            continue
        marker_id = int(ids.flatten()[0])
        action = actions.get(marker_id, "MARKER_ACTION")
        print(f"OK | {path.name} | id={marker_id} | action={action}")


if __name__ == "__main__":
    main()
