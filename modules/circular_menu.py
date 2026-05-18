                                                                               

                                                              

 

                                                             

                                                               

                                                                  

                                                                               



import cv2

import numpy as np

import math



from utils.config import (

    MENU_ITEMS, MENU_RADIUS, MENU_INNER_RADIUS,

    MENU_ANIM_SPEED, MENU_HIGHLIGHT_COLOR, MENU_BASE_COLOR,

    MENU_TEXT_COLOR, MENU_ALPHA, CAMERA_WIDTH, CAMERA_HEIGHT

)

from utils.helpers import lerp

from modules.state_manager import state





class CircularMenu:

    def __init__(self):

        self.items        = MENU_ITEMS

        self.n            = len(self.items)

        self.selected     = 0

        self._anim_scale  = 0.0                               

        self._target_scale = 0.0



                                                                                



    def open(self):

        self._target_scale = 1.0

        state.set("menu_open", True)



    def close(self):

        self._target_scale = 0.0

        state.set("menu_open", False)



    def navigate(self, direction: int):



        self.selected = (self.selected + direction) % self.n

        state.set("menu_selected", self.selected)



    def get_selected_item(self) -> str:

        return self.items[self.selected]



    def draw(self, frame: np.ndarray) -> np.ndarray:



                       

        self._anim_scale = lerp(self._anim_scale, self._target_scale,

                                MENU_ANIM_SPEED)



        if self._anim_scale < 0.01:

            return frame                                 



        gaze = state.get("gaze_direction")

        if gaze == "left":

            cx = min(190, CAMERA_WIDTH // 2)

        elif gaze == "right":

            cx = max(CAMERA_WIDTH - 190, CAMERA_WIDTH // 2)

        else:

            cx = CAMERA_WIDTH  // 2

        cy = CAMERA_HEIGHT // 2

        r_outer = int(MENU_RADIUS      * self._anim_scale)

        r_inner = int(MENU_INNER_RADIUS * self._anim_scale)



        overlay = frame.copy()

        self._draw_sectors(overlay, cx, cy, r_outer, r_inner)

        self._draw_labels(overlay, cx, cy, r_outer, r_inner)

        self._draw_center(overlay, cx, cy, r_inner)



                                  

        cv2.addWeighted(overlay, MENU_ALPHA, frame, 1 - MENU_ALPHA, 0, frame)

        return frame



                                                                                



    def _draw_sectors(self, img, cx, cy, r_outer, r_inner):

        angle_step = 360.0 / self.n

        for i in range(self.n):

            start_angle = i * angle_step - 90                    

            end_angle   = start_angle + angle_step



            color = MENU_HIGHLIGHT_COLOR if i == self.selected else MENU_BASE_COLOR



                                                            

            pts = self._sector_polygon(cx, cy, r_inner, r_outer,

                                       start_angle, end_angle)

            cv2.fillPoly(img, [pts], color)

            cv2.polylines(img, [pts], True, (60, 60, 60), 1)



    def _draw_labels(self, img, cx, cy, r_outer, r_inner):

        angle_step = 360.0 / self.n

        font       = cv2.FONT_HERSHEY_SIMPLEX

        for i, label in enumerate(self.items):

            mid_angle = math.radians(i * angle_step - 90 + angle_step / 2)

            r_mid     = (r_inner + r_outer) // 2

            tx = int(cx + r_mid * math.cos(mid_angle))

            ty = int(cy + r_mid * math.sin(mid_angle))



            scale     = 0.38 * self._anim_scale

            thickness = 1

            (tw, th), _ = cv2.getTextSize(label, font, scale, thickness)

            tx -= tw // 2

            ty += th // 2



            color = (0, 0, 0) if i == self.selected else MENU_TEXT_COLOR

            cv2.putText(img, label, (tx, ty), font, scale, color,

                        thickness, cv2.LINE_AA)



    def _draw_center(self, img, cx, cy, r_inner):



        cv2.circle(img, (cx, cy), r_inner, (15, 15, 15), -1)

        cv2.circle(img, (cx, cy), r_inner, (80, 80, 80), 1)

        label = self.items[self.selected]

        font  = cv2.FONT_HERSHEY_SIMPLEX

        scale = 0.4 * self._anim_scale

        (tw, th), _ = cv2.getTextSize(label, font, scale, 1)

        cv2.putText(img, label,

                    (cx - tw // 2, cy + th // 2),

                    font, scale, MENU_HIGHLIGHT_COLOR, 1, cv2.LINE_AA)



    @staticmethod

    def _sector_polygon(cx, cy, r_inner, r_outer,

                        start_deg, end_deg, steps=20) -> np.ndarray:

        pts = []

                   

        for i in range(steps + 1):

            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)

            pts.append([int(cx + r_outer * math.cos(a)),

                        int(cy + r_outer * math.sin(a))])

                             

        for i in range(steps, -1, -1):

            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)

            pts.append([int(cx + r_inner * math.cos(a)),

                        int(cy + r_inner * math.sin(a))])

        return np.array(pts, dtype=np.int32)





                  

circular_menu = CircularMenu()

