                                                                               

                                       

 

                                         

                                                     

                              

                           

                                     

                                            

                                         

                                                                               



import cv2

import numpy as np

import time



from utils.config import (

    HUD_COLOR_OK, HUD_COLOR_WARN, HUD_COLOR_ERR,

    DEBUG_MODE, CAMERA_WIDTH, CAMERA_HEIGHT

)

from modules.state_manager import state



                                                                               

try:

    import mediapipe as mp

    _mp_drawing       = mp.solutions.drawing_utils

    _mp_pose          = mp.solutions.pose

    _POSE_STYLE       = _mp_drawing.DrawingSpec(color=(0, 255, 180), thickness=2, circle_radius=3)

    _CONN_STYLE       = _mp_drawing.DrawingSpec(color=(0, 180, 255), thickness=2)

    _MP_DRAW_OK       = True

except ImportError:

    _MP_DRAW_OK = False



                                                                          

_GESTURE_FLASH_DURATION = 1.0





class UIRenderer:

    def __init__(self):

        self._fps_times = []



                                                                                



    def render(self, frame: np.ndarray) -> np.ndarray:



        self._update_fps()

        self._draw_pose_landmarks(frame)

        self._draw_active_trajectory(frame)

        self._draw_gesture_flash(frame)

        self._draw_gaze_controlled_target(frame)

        self._draw_top_bar(frame)

        self._draw_bottom_bar(frame)

        if DEBUG_MODE:

            self._draw_debug_panel(frame)

        return frame



                                                                                



    def _update_fps(self):

        now = time.time()

        self._fps_times.append(now)

        self._fps_times = [t for t in self._fps_times if now - t < 1.0]

        state.set("fps", len(self._fps_times))



                                                                                



    def _draw_pose_landmarks(self, frame: np.ndarray):

        if not _MP_DRAW_OK:

            return

        landmarks = state.get("pose_landmarks")

        if landmarks is None:

            return

        _mp_drawing.draw_landmarks(

            frame,

            landmarks,

            _mp_pose.POSE_CONNECTIONS,

            landmark_drawing_spec=_POSE_STYLE,

            connection_drawing_spec=_CONN_STYLE,

        )


    def _draw_active_trajectory(self, frame: np.ndarray):

        mode = state.get("active_tracking_mode")

        if mode == "object":

            points = state.get("object_trajectory")

            color = (255, 220, 80)

        elif mode == "laser":

            points = state.get("laser_trajectory")

            color = (0, 0, 255)

        else:

            points = state.get("skeleton_trajectory")

            color = (0, 255, 180)

        if not points or len(points) < 2:

            return

        h, w = frame.shape[:2]

        pixel_points = []

        for p in points[-80:]:

            x = int(max(0, min(1, p[0])) * w)

            y = int(max(0, min(1, p[1])) * h)

            pixel_points.append((x, y))

        for a, b in zip(pixel_points[:-1], pixel_points[1:]):

            cv2.line(frame, a, b, color, 3, cv2.LINE_AA)

        cv2.circle(frame, pixel_points[-1], 8, color, -1)

        cv2.putText(frame, "DRAWING TRAJECTORY", (12, 74),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2, cv2.LINE_AA)



                                                                                



    def _draw_gesture_flash(self, frame: np.ndarray):

        gesture   = state.get("last_gesture")

        g_time    = state.get("gesture_time")

        if gesture == "NONE" or gesture is None:

            return

        elapsed = time.time() - g_time

        if elapsed > _GESTURE_FLASH_DURATION:

            return



                                            

        alpha = 1.0 - (elapsed / _GESTURE_FLASH_DURATION)

        h, w  = frame.shape[:2]



                                   

        arrow_map = {

            "LEFT":  "<-- LEFT",

            "RIGHT": "RIGHT -->",

            "UP":    "UP",

            "DOWN":  "DOWN",

            "HOLD":  "[ HOLD ]",

        }

        text  = arrow_map.get(gesture, gesture)

        font  = cv2.FONT_HERSHEY_DUPLEX

        scale = 1.4

        thick = 2

        (tw, th), _ = cv2.getTextSize(text, font, scale, thick)

        tx = (w - tw) // 2

        ty = h // 2



                                          

        pad = 14

        overlay = frame.copy()

        cv2.rectangle(overlay,

                      (tx - pad, ty - th - pad),

                      (tx + tw + pad, ty + pad),

                      (10, 10, 10), -1)

        cv2.addWeighted(overlay, alpha * 0.7, frame, 1 - alpha * 0.7, 0, frame)



                           

        color = (0, 255, 180)

        cv2.putText(frame, text, (tx, ty), font, scale, (0, 0, 0), thick + 2, cv2.LINE_AA)

        cv2.putText(frame, text, (tx, ty), font, scale, color,     thick,     cv2.LINE_AA)



                                                                                



    def _draw_top_bar(self, frame: np.ndarray):

        h, w = frame.shape[:2]

        overlay = frame.copy()

        cv2.rectangle(overlay, (0, 0), (w, 36), (10, 10, 10), -1)

        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)



        fps   = state.fps

        mode  = state.mode

        color = HUD_COLOR_OK if fps >= 20 else HUD_COLOR_WARN



        cv2.putText(frame, f"FPS: {fps:02d}", (8, 24),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1, cv2.LINE_AA)

        cv2.putText(frame, f"MODE: {mode}", (w // 2 - 50, 24),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)



        sock_color = HUD_COLOR_OK if state.socket_connected else HUD_COLOR_ERR

        sock_text  = "SOCKET: ON" if state.socket_connected else "SOCKET: OFF"

        cv2.putText(frame, sock_text, (w - 140, 24),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, sock_color, 1, cv2.LINE_AA)


    def _draw_gaze_controlled_target(self, frame: np.ndarray):

        h, w = frame.shape[:2]

        gaze = state.get("gaze_direction")

        box_w, box_h = 190, 72

        if gaze == "left":

            x = 18

        elif gaze == "right":

            x = w - box_w - 18

        else:

            x = (w - box_w) // 2

        y = h - 126

        color = (0, 220, 255) if gaze in ("left", "right") else (120, 120, 120)

        overlay = frame.copy()

        cv2.rectangle(overlay, (x, y), (x + box_w, y + box_h), (15, 15, 15), -1)

        cv2.addWeighted(overlay, 0.68, frame, 0.32, 0, frame)

        cv2.rectangle(frame, (x, y), (x + box_w, y + box_h), color, 2)

        cv2.circle(frame, (x + 36, y + 36), 22, color, -1)

        cv2.circle(frame, (x + 36, y + 36), 27, (255, 255, 255), 2)

        cv2.putText(frame, "ADAPTIVE", (x + 72, y + 30),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)

        cv2.putText(frame, "OBJECT", (x + 72, y + 52),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (230, 230, 230), 1, cv2.LINE_AA)



                                                                                



    def _draw_bottom_bar(self, frame: np.ndarray):

        h, w = frame.shape[:2]

        overlay = frame.copy()

        cv2.rectangle(overlay, (0, h - 40), (w, h), (10, 10, 10), -1)

        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)



        gesture = state.last_gesture

        conf    = state.gesture_confidence

        gender  = state.gender

        emotion = state.emotion



        g_color = HUD_COLOR_OK if gesture not in ("NONE", None) else (120, 120, 120)

        cv2.putText(frame, f"GESTURE: {gesture} ({conf:.0%})",

                    (8, h - 14),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, g_color, 1, cv2.LINE_AA)



        ctx_text = f"CONTEXT: {gender} | {emotion} | {state.gaze_direction}"

        cv2.putText(frame, ctx_text, (w // 2 - 90, h - 14),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 255), 1, cv2.LINE_AA)



        menu_text = "MENU: OPEN" if state.menu_open else "MENU: CLOSED"

        m_color   = HUD_COLOR_WARN if state.menu_open else (120, 120, 120)

        cv2.putText(frame, menu_text, (w - 140, h - 14),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, m_color, 1, cv2.LINE_AA)



                                                                                



    def _draw_debug_panel(self, frame: np.ndarray):

        from modules.circular_menu import circular_menu                                    

        h, w = frame.shape[:2]

        panel_w, panel_h = 240, 220

        gaze = state.get("gaze_direction")

        if gaze == "left":

            x = 8

        elif gaze == "center":

            x = (w - panel_w) // 2

        else:

            x = w - panel_w - 8

        y = 44



        overlay = frame.copy()

        cv2.rectangle(overlay, (x, y), (x + panel_w, y + panel_h), (10, 10, 10), -1)

        cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

        cv2.rectangle(frame, (x, y), (x + panel_w, y + panel_h), (50, 50, 50), 1)



        view      = state.current_view

        idx       = state.photo_index

        menu_item = circular_menu.get_selected_item()



        lines = [

            ("-- DEBUG --",                          (0, 200, 255)),

            (f"FPS:        {state.fps}",             HUD_COLOR_OK),

            (f"Gesture:    {state.last_gesture}",    HUD_COLOR_OK),

            (f"Conf:       {state.gesture_confidence:.0%}", (200, 200, 200)),

            (f"Pose:       {'YES' if state.pose_detected else 'NO'}",

             HUD_COLOR_OK if state.pose_detected else HUD_COLOR_ERR),

            (f"Gender:     {state.gender}",          (200, 200, 200)),

            (f"Emotion:    {state.emotion}",         (200, 200, 200)),

            (f"Distance:   {state.user_distance}",   (200, 200, 200)),

            (f"Gaze:       {state.gaze_direction}",   (200, 200, 200)),

            (f"Track:      {state.active_tracking_mode}", (200, 200, 200)),

            (f"Shape:      {state.last_shape}",       HUD_COLOR_WARN),

            (f"Marker:     {state.detected_marker_id}", (200, 200, 200)),

            (f"View:       {view}[{idx}]",           (200, 200, 200)),

            (f"Menu item:  {menu_item}",             (200, 200, 200)),

        ]



        for i, (text, color) in enumerate(lines):

            ty = y + 16 + i * 16

            cv2.putText(frame, text, (x + 6, ty),

                        cv2.FONT_HERSHEY_SIMPLEX, 0.37, color, 1, cv2.LINE_AA)



                                               

        ty = y + panel_h - 6

        for name, status in list(state.thread_status.items()):

            sc = HUD_COLOR_OK if status == "ok" else HUD_COLOR_ERR

            cv2.putText(frame, f"{name[:14]}: {status}", (x + 6, ty),

                        cv2.FONT_HERSHEY_SIMPLEX, 0.30, sc, 1, cv2.LINE_AA)

            ty -= 12





                  

ui_renderer = UIRenderer()

