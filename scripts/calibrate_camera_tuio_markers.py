import os

import pathlib

import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from utils.config import BASE_DIR, CAMERA_INDEX




def _center_crop(frame):

    height, width = frame.shape[:2]

    size = int(min(height, width) * 0.66)

    x1 = width // 2 - size // 2

    y1 = height // 2 - size // 2

    x2 = x1 + size

    y2 = y1 + size

    return frame[y1:y2, x1:x2], (x1, y1, x2, y2)



def _save_template(frame, marker_id, output_dir):

    crop, _ = _center_crop(frame)

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    gray = cv2.resize(gray, (520, 520))

    path = os.path.join(output_dir, f"marker_{marker_id}.png")

    cv2.imwrite(path, gray)

    return path



def main():

    output_dir = os.path.join(BASE_DIR, "assets", "tuio_camera_templates")

    os.makedirs(output_dir, exist_ok=True)

    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():

        print("Camera did not open")

        return

    saved = set()

    status = "Show marker on phone inside yellow box, then press 0/1/2/3/4"

    while True:

        ok, frame = cap.read()

        if not ok:

            continue

        _, box = _center_crop(frame)

        x1, y1, x2, y2 = box

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 3)

        cv2.putText(frame, status, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 255, 255), 2, cv2.LINE_AA)

        cv2.putText(frame, "0=open menu  1=rotate menu  2=select  3=close  4=AR/content", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA)

        cv2.putText(frame, f"Saved: {sorted(saved)}   Q=quit", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (120, 255, 120), 2, cv2.LINE_AA)

        cv2.imshow("Calibrate TUIO Camera Markers", frame)

        key = cv2.waitKey(30) & 0xFF

        if key in (ord("q"), ord("Q"), 27):

            break

        if key in [ord(str(i)) for i in range(5)]:

            marker_id = int(chr(key))

            path = _save_template(frame, marker_id, output_dir)

            saved.add(marker_id)

            status = f"Saved marker {marker_id}: {path}"

            print(status)

    cap.release()

    cv2.destroyAllWindows()



if __name__ == "__main__":

    main()
