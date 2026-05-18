import cv2

import mediapipe as mp

from modules.event_dispatcher import publish_command

from modules.state_manager import state





class GazeTracker:

    def __init__(self):

        self.face_mesh = mp.solutions.face_mesh.FaceMesh(

            refine_landmarks=True,

            max_num_faces=1,

            min_detection_confidence=0.5,

            min_tracking_confidence=0.5,

        )

        self._last_direction = "center"



    def update(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.face_mesh.process(rgb)

        if not results.multi_face_landmarks:

            state.set("gaze_direction", "center")

            return

        lm = results.multi_face_landmarks[0].landmark

        left_eye_outer = lm[33]

        right_eye_outer = lm[263]

        nose = lm[1]

        eye_mid_x = (left_eye_outer.x + right_eye_outer.x) / 2

        dx = nose.x - eye_mid_x

        iris_direction = self._iris_direction(lm)

        if nose.x < 0.43:

            direction = "left"

        elif nose.x > 0.57:

            direction = "right"

        elif iris_direction in ("left", "right"):

            direction = iris_direction

        elif dx < -0.018:

            direction = "left"

        elif dx > 0.018:

            direction = "right"

        elif nose.y < 0.35:

            direction = "up"

        elif nose.y > 0.72:

            direction = "down"

        else:

            direction = "center"

        state.set("gaze_direction", direction)

        if direction != self._last_direction:

            self._last_direction = direction

            publish_command("gaze", "GAZE_LAYOUT", {"direction": direction})



    def stop(self):

        self.face_mesh.close()

    def _iris_direction(self, lm):

        if len(lm) < 478:

            return "center"

        left_iris_x = sum(lm[i].x for i in range(468, 473)) / 5

        right_iris_x = sum(lm[i].x for i in range(473, 478)) / 5

        left_min, left_max = lm[33].x, lm[133].x

        right_min, right_max = lm[362].x, lm[263].x

        left_ratio = (left_iris_x - min(left_min, left_max)) / (abs(left_max - left_min) or 1)

        right_ratio = (right_iris_x - min(right_min, right_max)) / (abs(right_max - right_min) or 1)

        ratio = (left_ratio + right_ratio) / 2

        if ratio < 0.42:

            return "left"

        if ratio > 0.58:

            return "right"

        return "center"





gaze_tracker = GazeTracker()

