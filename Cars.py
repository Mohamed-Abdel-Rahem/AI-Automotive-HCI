import cv2

import os

import mediapipe as mp

from math import degrees, atan2



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ASSET_DIR = os.path.join(BASE_DIR, "Car phaseII")



def asset_path(filename):

    return os.path.join(ASSET_DIR, filename)



                                

mp_drawing = mp.solutions.drawing_utils

mp_hands = mp.solutions.hands



                                                                              

car_images = {

    "front": [

        cv2.imread(asset_path("front1.jpg")),

        cv2.imread(asset_path("front2.jpg")),

        cv2.imread(asset_path("front3.jpg")),

        cv2.imread(asset_path("front4.jpg"))

    ],

    "back": [

        cv2.imread(asset_path("back 1.jpg")),

        cv2.imread(asset_path("back 2.jpg")),

        cv2.imread(asset_path("back 3.jpg")),

        cv2.imread(asset_path("back 4.jpg"))

    ],

    "left": [

        cv2.imread(asset_path("left 1.jpg")),

        cv2.imread(asset_path("left 2.jpg")),

        cv2.imread(asset_path("left 3.jpg"))

    ],

    "right": [

        cv2.imread(asset_path("right1.jpg")),

        cv2.imread(asset_path("right2.jpg")),

        cv2.imread(asset_path("right3.jpg")),

        cv2.imread(asset_path("right 4.jpg"))

    ],

    "interior": [

        cv2.imread(asset_path("interior 1.jpg")),

        cv2.imread(asset_path("interior 2.jpg")),

        cv2.imread(asset_path("interior 3.jpg")),

        cv2.imread(asset_path("interior 4.jpg")),

        cv2.imread(asset_path("interior 5.jpg")),

        cv2.imread(asset_path("interior 6.jpg")),

        cv2.imread(asset_path("interior 7.jpg")),

        cv2.imread(asset_path("interior 8.jpg")),

        cv2.imread(asset_path("interior 9.jpg")),

        cv2.imread(asset_path("interior 10.jpg")),

        cv2.imread(asset_path("interior 11.jpg")),

        cv2.imread(asset_path("interior 12.jpg")),

        cv2.imread(asset_path("interior 13.jpg")),

        cv2.imread(asset_path("interior 14.jpg"))

    ]

}



                        

for view, images in car_images.items():

    for i, img in enumerate(images):

        if img is None:

            print(f"Warning: Image '{view} {i+1}' could not be loaded.")



                          

advertisement_video = cv2.VideoCapture(asset_path("Honda Car.mp4"))

if not advertisement_video.isOpened():

    print(f"Warning: Advertisement video not found: {asset_path('Honda Car.mp4')}")



def get_angle(p1, p2):



    delta_x = p2.x - p1.x

    delta_y = p2.y - p1.y

    return degrees(atan2(delta_y, delta_x))



def window_exists(name):



    try:

        return cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) >= 1

    except:

        return False



def getHandPoints(videoURL, label):

    cap = cv2.VideoCapture(videoURL)

    with mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5) as hands:

        current_view = "front"                        

        photo_index = 0                                                   

        playing_advertisement = False                                 

        last_ok_gesture_time = 0                                 

        ok_gesture_cooldown = 1.0                                 



        while cap.isOpened():

            ret, frame = cap.read()

            if not ret:

                break



                                                

            frame = cv2.resize(frame, (640, 480))



                          

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            image.flags.writeable = False



                             

            results = hands.process(image)



                                                     

            image.flags.writeable = True

            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)



            if results.multi_hand_landmarks:

                for handLms in results.multi_hand_landmarks:

                    mp_drawing.draw_landmarks(image, handLms, mp_hands.HAND_CONNECTIONS)



                                       

                    landmarks = handLms.landmark



                    try:

                                              

                        wrist = landmarks[0]

                        middle_finger_mcp = landmarks[9]

                        angle = get_angle(wrist, middle_finger_mcp)



                        if angle > 45:                        

                            current_view = "left"

                            photo_index = 0

                        elif angle < -45:                      

                            current_view = "right"

                            photo_index = 0



                                                                          

                        thumb_tip = landmarks[4]

                        index_finger_tip = landmarks[8]

                        ok_distance = ((thumb_tip.x - index_finger_tip.x)**2 +

                                       (thumb_tip.y - index_finger_tip.y)**2)**0.5

                        if ok_distance < 0.03:

                            current_time = cv2.getTickCount() / cv2.getTickFrequency()

                            if current_time - last_ok_gesture_time > ok_gesture_cooldown:

                                print("User is okay to buy this car!")

                                last_ok_gesture_time = current_time



                                                                                

                        if (landmarks[8].y < landmarks[5].y and

                            landmarks[12].y < landmarks[9].y and

                            landmarks[16].y < landmarks[13].y and

                            landmarks[20].y < landmarks[17].y):

                            playing_advertisement = True



                                                                           

                        elif (landmarks[8].y < landmarks[5].y and

                              landmarks[12].y < landmarks[9].y and

                              landmarks[16].y < landmarks[13].y and

                              landmarks[20].y > landmarks[17].y):

                            current_view = "interior"

                            photo_index = 0



                                                                                               

                                                                                               



                    except Exception as e:

                        print(f"Landmark error: {e}")



                                                      

            if playing_advertisement:

                ret_ad, ad_frame = advertisement_video.read()

                if ret_ad:

                    cv2.imshow("Advertisement", ad_frame)

                    if window_exists("Car Viewer"):                              

                        cv2.destroyWindow("Car Viewer")

                else:

                    advertisement_video.set(cv2.CAP_PROP_POS_FRAMES, 0)                 

                    playing_advertisement = False

                    if window_exists("Advertisement"):                            

                        cv2.destroyWindow("Advertisement")

                                               

                    if current_view in car_images and car_images[current_view]:

                        current_image = car_images[current_view][photo_index % len(car_images[current_view])]

                        if current_image is not None:

                            cv2.imshow("Car Viewer", current_image)

                        else:

                            print(f"Warning: Image '{current_view} {photo_index+1}' is missing.")

                    else:

                        print(f"Warning: Invalid view '{current_view}'.")

            else:

                if current_view in car_images and car_images[current_view]:

                    current_image = car_images[current_view][photo_index % len(car_images[current_view])]

                    if current_image is not None:

                        cv2.imshow("Car Viewer", current_image)

                        if window_exists("Advertisement"):                            

                            cv2.destroyWindow("Advertisement")

                    else:

                        print(f"Warning: Image '{current_view} {photo_index+1}' is missing.")

                else:

                    print(f"Warning: Invalid view '{current_view}'.")



                                            

            cv2.imshow(label, image)



                                                                              

            key = cv2.waitKey(10) & 0xFF

            if key == ord('q'):

                break

            elif key == ord('d'):               

                photo_index += 1

            elif key == ord('a'):                   

                photo_index -= 1



        cap.release()

        cv2.destroyAllWindows()



               

getHandPoints(0, "Webcam Test")

