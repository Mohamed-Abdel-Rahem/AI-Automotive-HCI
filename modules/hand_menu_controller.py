import cv2

import mediapipe as mp

from modules.circular_menu import circular_menu

from modules.event_dispatcher import publish_command

from modules.state_manager import state





class HandMenuController:





    def __init__(self):

        self.hands = mp.solutions.hands.Hands(

            max_num_hands=1,

            min_detection_confidence=0.55,

            min_tracking_confidence=0.55,

        )

        self._last_pose = None



    def update(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.hands.process(rgb)

        if not results.multi_hand_landmarks:

            return

        lm = results.multi_hand_landmarks[0].landmark

        fingers = self._extended_fingers(lm)

        pose = "open" if fingers >= 4 else "fist" if fingers <= 1 else "select" if self._pinch(lm) else None

        if not pose or pose == self._last_pose:

            return

        self._last_pose = pose

        if pose == "open":

            circular_menu.open()

            publish_command("hand_menu", "OPEN_MENU", {"gesture": "open_palm"})

        elif pose == "fist":

            circular_menu.close()

            publish_command("hand_menu", "CLOSE_MENU", {"gesture": "fist"})

        elif pose == "select" and state.get("menu_open"):

            publish_command("hand_menu", "SELECT_MENU_ITEM", {"item": circular_menu.get_selected_item()})



    @staticmethod

    def _extended_fingers(lm):

        tips = [8, 12, 16, 20]

        pips = [6, 10, 14, 18]

        return sum(1 for tip, pip in zip(tips, pips) if lm[tip].y < lm[pip].y)



    @staticmethod

    def _pinch(lm):

        dx = lm[4].x - lm[8].x

        dy = lm[4].y - lm[8].y

        return (dx * dx + dy * dy) ** 0.5 < 0.045



    def stop(self):

        self.hands.close()





hand_menu_controller = HandMenuController()

