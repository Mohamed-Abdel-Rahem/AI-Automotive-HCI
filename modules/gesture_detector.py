import cv2
import mediapipe as mp
from modules.state_manager import state
from utils.constants import GESTURE_LEFT, GESTURE_RIGHT, GESTURE_NONE, GESTURE_UP, GESTURE_DOWN, GESTURE_HOLD

class GestureDetector:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
        self.running = False
        self.frame_count = 0

    def start(self):
        self.running = True
        print("[Gesture] Detector started")

    def update(self, frame):
        if not self.running:
            return
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)
        self.frame_count += 1
        if results.pose_landmarks:
            if self.frame_count % 30 == 0:
                print("[Gesture] Pose landmarks detected!")
            # أخذ النقاط
            wrist = results.pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            shoulder = results.pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            wrist_left = results.pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_WRIST]
            shoulder_left = results.pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            
            # تحديد الإيماءات
            if wrist.x > shoulder.x + 0.12:
                if state.get("last_gesture") != GESTURE_RIGHT:
                    state.set("last_gesture", GESTURE_RIGHT)
                    print("[Gesture] RIGHT detected")
            elif wrist_left.x < shoulder_left.x - 0.12:
                if state.get("last_gesture") != GESTURE_LEFT:
                    state.set("last_gesture", GESTURE_LEFT)
                    print("[Gesture] LEFT detected")
            elif wrist.y < shoulder.y - 0.25:
                if state.get("last_gesture") != GESTURE_UP:
                    state.set("last_gesture", GESTURE_UP)
                    print("[Gesture] UP detected")
            elif wrist.y >0.85:
                if state.get("last_gesture") != GESTURE_DOWN:
                    state.set("last_gesture", GESTURE_DOWN)
                    print("[Gesture] DOWN detected")
            else:
                if state.get("last_gesture") not in (GESTURE_NONE, GESTURE_HOLD):
                    state.set("last_gesture", GESTURE_NONE)
        else:
            # كل 60 إطار اطبع أن no pose
            if self.frame_count % 60 == 0:
                print("[Gesture] No pose detected. Check lighting & distance.")
            if state.get("last_gesture") != GESTURE_NONE:
                state.set("last_gesture", GESTURE_NONE)

    def stop(self):
        self.running = False
        self.pose.close()

gesture_detector = GestureDetector()