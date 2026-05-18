import cv2

import numpy as np

from modules.event_dispatcher import publish_command

from modules.state_manager import state

from modules.trajectory_recognizer import TrajectoryBuffer

from utils.config import YOLO_CONF_THRESHOLD, YOLO_NMS_THRESHOLD





class ObjectTracker:













    def __init__(self):

        self.trajectory = TrajectoryBuffer()

        self.net = None

        self.labels = []

        self.output_layers = []



    def load_yolo(self, cfg_path=None, weights_path=None, labels_path=None):

        if not cfg_path or not weights_path:

            return False

        try:

            self.net = cv2.dnn.readNetFromDarknet(cfg_path, weights_path)

            if labels_path:

                with open(labels_path, "r", encoding="utf-8") as f:

                    self.labels = [line.strip() for line in f if line.strip()]

            layer_names = self.net.getLayerNames()

            self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers().flatten()]

            state.set("yolo_tracking", True)

            return True

        except Exception:

            self.net = None

            state.set("yolo_tracking", False)

            return False



    def update(self, frame):

        point, label = self._track_yolo(frame) if self.net else (None, None)

        if point is None:

            point, label = self._track_fallback(frame)

        result = self.trajectory.add(point)

        state.update(

            object_trajectory=list(self.trajectory.points),

            detected_object=label,

        )

        if result:

            self._publish(result)



    def _track_yolo(self, frame):

        h, w = frame.shape[:2]

        blob = cv2.dnn.blobFromImage(frame, 1 / 255.0, (416, 416), swapRB=True, crop=False)

        self.net.setInput(blob)

        outputs = self.net.forward(self.output_layers)



        boxes, confidences, class_ids = [], [], []

        for output in outputs:

            for detection in output:

                scores = detection[5:]

                class_id = int(np.argmax(scores))

                confidence = float(scores[class_id])

                if confidence < YOLO_CONF_THRESHOLD:

                    continue

                cx, cy, bw, bh = detection[:4] * np.array([w, h, w, h])

                x = int(cx - bw / 2)

                y = int(cy - bh / 2)

                boxes.append([x, y, int(bw), int(bh)])

                confidences.append(confidence)

                class_ids.append(class_id)



        indices = cv2.dnn.NMSBoxes(boxes, confidences, YOLO_CONF_THRESHOLD, YOLO_NMS_THRESHOLD)

        if len(indices) == 0:

            return None, None



        best = max(indices.flatten(), key=lambda i: confidences[i])

        x, y, bw, bh = boxes[best]

        cx = max(0, min(w, x + bw / 2)) / w

        cy = max(0, min(h, y + bh / 2)) / h

        label = self.labels[class_ids[best]] if class_ids[best] < len(self.labels) else f"class_{class_ids[best]}"

        return (cx, cy), label



    def _track_fallback(self, frame):

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        _, mask = cv2.threshold(gray, 215, 255, cv2.THRESH_BINARY)

        mask = cv2.medianBlur(mask, 5)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:

            return None, None

        contour = max(contours, key=cv2.contourArea)

        if cv2.contourArea(contour) < 80:

            return None, None

        m = cv2.moments(contour)

        if not m["m00"]:

            return None, None

        h, w = frame.shape[:2]

        return (m["m10"] / m["m00"] / w, m["m01"] / m["m00"] / h), "bright_object"



    def _publish(self, result):

        shape, score, points = result

        if shape in ("None", "Unknown"):

            return

        state.update(last_shape=shape, object_trajectory=points)

        publish_command(

            "object",

            "OBJECT_TRAJECTORY",

            {"shape": shape, "confidence": score, "points": points[-24:]},

        )





object_tracker = ObjectTracker()

