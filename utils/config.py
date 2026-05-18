                                                                               

                                                                            

                                                                  

                                                                               



import os

import sys



                                                                                

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ASSET_DIR  = os.path.join(BASE_DIR, "Car phaseII")                        

ASSETS_DIR = os.path.join(BASE_DIR, "assets")                               

LOGS_DIR   = os.path.join(BASE_DIR, "logs")



                                                                                

CAMERA_INDEX          = 0

CAMERA_WIDTH          = 640

CAMERA_HEIGHT         = 480

CAMERA_RECONNECT_WAIT = 2.0                                             



                                                                                

TARGET_FPS            = 30

FRAME_SKIP_THRESHOLD  = 15                                                       



                                                                                

GESTURE_COOLDOWN      = 0.8                                                         

HOLD_FRAMES           = 45                                                     

HOLD_STILL_THRESHOLD  = 15                                        



                

POSE_DETECTION_CONF   = 0.5

POSE_TRACKING_CONF    = 0.5



                 

HAND_DETECTION_CONF   = 0.5

HAND_TRACKING_CONF    = 0.5



                                                                                

DEEPFACE_INTERVAL     = 30                            

DEEPFACE_ACTIONS      = ["gender", "emotion"]

DEEPFACE_ENFORCE      = False                                                     

FACE_DISTANCE_THRESH  = 0.25                                                 



                                                                                

SOCKET_HOST           = "127.0.0.1"

SOCKET_PORT           = 9000

SOCKET_TIMEOUT        = 2.0

SOCKET_RECONNECT_WAIT = 3.0                                       



                                                                                

MENU_ITEMS = ["Sports Cars", "SUVs", "Electric Cars", "Favorites", "Settings", "Exit"]

MENU_RADIUS          = 160                           

MENU_INNER_RADIUS    = 55                         

MENU_CENTER_X        = 320                                          

MENU_CENTER_Y        = 240                     

MENU_ANIM_SPEED      = 0.12                               

MENU_HIGHLIGHT_COLOR = (0, 220, 255)             

MENU_BASE_COLOR      = (30, 30, 30)

MENU_TEXT_COLOR      = (255, 255, 255)

MENU_ALPHA           = 0.72                        



                                                                                

CAR_DISPLAY_INTERVAL  = 2.0                                              



                                                                                

YOLO_CFG_PATH         = os.path.join(ASSETS_DIR, "yolo", "yolov4-tiny.cfg")

YOLO_WEIGHTS_PATH     = os.path.join(ASSETS_DIR, "yolo", "yolov4-tiny.weights")

YOLO_LABELS_PATH      = os.path.join(ASSETS_DIR, "yolo", "coco.names")

YOLO_CONF_THRESHOLD   = 0.35

YOLO_NMS_THRESHOLD    = 0.40



                                                                                

HUD_FONT              = 0                              

HUD_FONT_SCALE        = 0.55

HUD_THICKNESS         = 1

HUD_COLOR_OK          = (0, 255, 120)

HUD_COLOR_WARN        = (0, 200, 255)

HUD_COLOR_ERR         = (0, 60, 255)

HUD_BG_ALPHA          = 0.45



                                                                                

SHUTDOWN_TIMEOUT      = 5.0                                     



                                                                                

DEBUG_MODE            = True                                    



                                                                               

BLUETOOTH_REAL_SCAN   = True

BLUETOOTH_SCAN_SECONDS = 5.0

BLUETOOTH_ALLOW_MOCK_FALLBACK = True

BLUETOOTH_STATIC_LOGIN = True

BLUETOOTH_STATIC_MAC = "00:11:22:33:44:55"

TUIO_HOST = "0.0.0.0"

TUIO_PORT = 3333

