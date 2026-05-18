import cv2

from modules.event_dispatcher import publish_command

from modules.state_manager import state

from modules.trajectory_recognizer import TrajectoryBuffer





class LaserTracker:





    def __init__(self):

        self.trajectory = TrajectoryBuffer()



    def update(self, frame):

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        mask1 = cv2.inRange(hsv, (0, 80, 180), (10, 255, 255))

        mask2 = cv2.inRange(hsv, (170, 80, 180), (180, 255, 255))

        mask = cv2.bitwise_or(mask1, mask2)

        mask = cv2.medianBlur(mask, 3)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        point = None

        if contours:

            contour = max(contours, key=cv2.contourArea)

            if cv2.contourArea(contour) >= 4:

                m = cv2.moments(contour)

                if m["m00"]:

                    h, w = frame.shape[:2]

                    point = (m["m10"] / m["m00"] / w, m["m01"] / m["m00"] / h)

        result = self.trajectory.add(point)

        state.set("laser_trajectory", list(self.trajectory.points))

        if result:

            self._publish(result)



    def _publish(self, result):

        shape, score, points = result

        if shape in ("None", "Unknown"):

            return

        state.update(last_shape=shape, laser_trajectory=points)

        publish_command(

            "laser",

            "LASER_TRAJECTORY",

            {"shape": shape, "confidence": score, "points": points[-24:]},

        )





laser_tracker = LaserTracker()

