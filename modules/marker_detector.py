import cv2

from modules.event_dispatcher import publish_command

from modules.state_manager import state

from utils.constants import VIEW_FRONT, VIEW_INTERIOR, VIEW_BACK





class MarkerDetector:

    def __init__(self):

        self._last_marker = None



    def update(self, frame):

        if not hasattr(cv2, "aruco"):

            return frame

        try:

            aruco = cv2.aruco

            dictionary = (

                aruco.getPredefinedDictionary(aruco.DICT_4X4_50)

                if hasattr(aruco, "getPredefinedDictionary")

                else aruco.Dictionary_get(aruco.DICT_4X4_50)

            )

            params = (

                aruco.DetectorParameters()

                if hasattr(aruco, "DetectorParameters")

                else aruco.DetectorParameters_create()

            )

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            corners, ids, _ = aruco.detectMarkers(gray, dictionary, parameters=params)

        except Exception:

            return frame



        if ids is None:

            state.set("detected_marker_id", None)

            return frame



        cv2.aruco.drawDetectedMarkers(frame, corners, ids)

        marker_id = int(ids.flatten()[0])

        state.set("detected_marker_id", marker_id)

        if marker_id == self._last_marker:

            return frame

        self._last_marker = marker_id



        action_map = {

            0: ("MARKER_LOGIN", {"marker_id": marker_id}),

            1: ("OPEN_AR_SCENE", {"marker_id": marker_id, "scene": "interior"}),

            2: ("OPEN_PAGE", {"marker_id": marker_id, "page": "details"}),

            3: ("START_SCENARIO", {"marker_id": marker_id, "scenario": "test_drive"}),

        }

        if marker_id == 0:

            state.set("current_view", VIEW_FRONT)

        elif marker_id == 1:

            state.set("current_view", VIEW_INTERIOR)

        elif marker_id == 2:

            state.set("current_view", VIEW_BACK)

        command, payload = action_map.get(marker_id, ("MARKER_ACTION", {"marker_id": marker_id}))

        publish_command("marker", command, payload)

        return frame





marker_detector = MarkerDetector()

