import math

import os

import time

import cv2

import numpy as np

from modules.state_manager import state

from modules.tuio_receiver import tuio_receiver

from utils.config import BASE_DIR




class CameraTuioMarkerDetector:

    def __init__(self):

        self.template_dir = os.path.join(BASE_DIR, "assets", "tuio_camera_templates")

        self.orb = cv2.ORB_create(1200)

        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING)

        self.templates = {}

        self.last_action_time = 0.0

        self.last_marker = None

        self.reload_templates()



    def reload_templates(self):

        self.templates = {}

        if not os.path.isdir(self.template_dir):

            return

        for marker_id in range(10):

            path = os.path.join(self.template_dir, f"marker_{marker_id}.png")

            image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

            if image is None:

                continue

            keypoints, descriptors = self.orb.detectAndCompute(image, None)

            if descriptors is None or len(keypoints) < 10:

                continue

            self.templates[marker_id] = {

                "image": image,

                "keypoints": keypoints,

                "descriptors": descriptors,

                "size": image.shape[:2],

            }

        state.set("camera_marker_templates", sorted(self.templates.keys()))



    def update(self, frame):

        if not self.templates:

            return frame

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        keypoints, descriptors = self.orb.detectAndCompute(gray, None)

        if descriptors is None or len(keypoints) < 10:

            return frame

        match = self._best_match(keypoints, descriptors)

        if not match:

            return frame

        marker_id, corners, angle, score = match

        state.set("detected_marker_id", marker_id)

        self._draw_detection(frame, marker_id, corners, score)

        self._apply_action(marker_id, angle)

        return frame



    def _best_match(self, frame_keypoints, frame_descriptors):

        best = None

        for marker_id, template in self.templates.items():

            raw_matches = self.matcher.knnMatch(template["descriptors"], frame_descriptors, k=2)

            good = []

            for pair in raw_matches:

                if len(pair) != 2:

                    continue

                first, second = pair

                if first.distance < 0.74 * second.distance:

                    good.append(first)

            if len(good) < 14:

                continue

            src = np.float32([template["keypoints"][m.queryIdx].pt for m in good]).reshape(-1, 1, 2)

            dst = np.float32([frame_keypoints[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)

            homography, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)

            if homography is None or mask is None:

                continue

            inliers = int(mask.ravel().sum())

            if inliers < 12:

                continue

            height, width = template["size"]

            corners = np.float32([[0, 0], [width, 0], [width, height], [0, height]]).reshape(-1, 1, 2)

            projected = cv2.perspectiveTransform(corners, homography)

            area = abs(cv2.contourArea(projected.astype(np.float32)))

            if area < 1200:

                continue

            top_left = projected[0][0]

            top_right = projected[1][0]

            angle = math.atan2(float(top_right[1] - top_left[1]), float(top_right[0] - top_left[0]))

            score = inliers + len(good) * 0.1

            if best is None or score > best[3]:

                best = (marker_id, projected, angle, score)

        return best



    def _apply_action(self, marker_id, angle):

        now = time.time()

        if marker_id == 1:

            tuio_receiver._handle_rotation_marker(1, angle)

            return

        if marker_id == self.last_marker and now - self.last_action_time < 1.2:

            return

        self.last_marker = marker_id

        self.last_action_time = now

        tuio_receiver._execute_symbol(marker_id)



    @staticmethod

    def _draw_detection(frame, marker_id, corners, score):

        pts = corners.astype(np.int32)

        cv2.polylines(frame, [pts], True, (0, 255, 255), 3)

        x = int(pts[0][0][0])

        y = int(pts[0][0][1])

        cv2.putText(frame, f"TUIO marker {marker_id} score {score:.0f}", (x, max(25, y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 255, 255), 2, cv2.LINE_AA)




camera_tuio_marker_detector = CameraTuioMarkerDetector()
