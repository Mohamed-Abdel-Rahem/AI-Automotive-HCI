                                                                               

                                                              

                                                          

                                                                               



import threading

import time

from utils.constants import (

    MODE_IDLE, GESTURE_NONE, GENDER_UNKNOWN,

    EMOTION_UNKNOWN, VIEW_FRONT

)





class AppState:













    def __init__(self):

        self._lock = threading.RLock()



                                                                                

        self.running          = True

        self.mode             = MODE_IDLE                                   



                                                                                

        self.latest_frame     = None                               

        self.frame_count      = 0

        self.fps              = 0.0



                                                                                

        self.last_gesture     = GESTURE_NONE

        self.gesture_confidence = 0.0

        self.gesture_time     = 0.0                                              

        self.pose_detected    = False

        self.hold_active      = False

        self.pose_landmarks   = None                                               

        self.skeleton_trajectory = []                                      

        self.object_trajectory = []                                        

        self.laser_trajectory = []                                         

        self.active_tracking_mode = "skeleton"                              

        self.last_shape       = "None"                                                

        self.last_command     = None                                              

        self.command_history  = []                                       



                                                                                

        self.gender           = GENDER_UNKNOWN

        self.emotion          = EMOTION_UNKNOWN

        self.face_detected    = False

        self.user_distance    = "unknown"                                    

        self.attention        = False

        self.gaze_direction   = "center"

        self.face_user_id     = None



                                                                                

        self.current_view     = VIEW_FRONT

        self.photo_index      = 0

        self.playing_ad       = False



                                                                                

        self.menu_open        = False

        self.menu_selected    = 0                                       

        self.selected_menu_item = ""

        self.menu_anim_angle  = 0.0                                         



                                                                                

        self.socket_connected = False

        self.last_socket_msg  = ""



                                                                                

        self.thread_status    = {}                                      

        self.user_id          = None

        self.user_profile     = {}

        self.layout_state     = {}

        self.detected_marker_id = None

        self.detected_object  = None

        self.yolo_tracking    = False



                                                                               



    def get(self, attr):

        with self._lock:

            return getattr(self, attr)



    def set(self, attr, value):

        with self._lock:

            setattr(self, attr, value)



    def update(self, **kwargs):



        with self._lock:

            for k, v in kwargs.items():

                setattr(self, k, v)



    def snapshot(self) -> dict:



        with self._lock:

            return {k: v for k, v in self.__dict__.items()

                    if not k.startswith("_")}





                                           

state = AppState()

