                                                                               

                                                           

 

                                                                        

                                                                           

                                                   

                                                                               



import threading

import time

import logging

import os

import cv2



from utils.config import (

    DEEPFACE_INTERVAL, DEEPFACE_ACTIONS, DEEPFACE_ENFORCE,

    FACE_DISTANCE_THRESH, LOGS_DIR

)

from utils.constants import (

    GENDER_UNKNOWN, EMOTION_UNKNOWN, MODE_IDLE, MODE_ACTIVE

)

from utils.helpers import setup_logger

from modules.state_manager import state

from modules.camera_manager import camera_manager



_log = setup_logger("context", os.path.join(LOGS_DIR, "errors.log"))



                                                                                

try:

    from deepface import DeepFace

    _DEEPFACE_OK = True

    _log.info("DeepFace loaded OK.")

except ImportError:

    _DEEPFACE_OK = False

    _log.warning("DeepFace not installed — context detection disabled.")





class ContextDetector:

    def __init__(self):

        self._running     = False

        self._thread      = None

        self._frame_count = 0

        self._analyzing   = False



                                                                                



    def start(self):

        if not _DEEPFACE_OK:

            _log.warning("ContextDetector inactive (DeepFace unavailable).")

            return

        self._running = True

        self._thread  = threading.Thread(target=self._loop,

                                         name="ContextThread", daemon=True)

        self._thread.start()

        _log.info("ContextDetector started.")



    def stop(self):

        self._running = False

        _log.info("ContextDetector stopped.")



                                                                                



    def _loop(self):

        state.update(thread_status={**state.thread_status,

                                    "ContextThread": "ok"})

        

        print(f"[CONTEXT DEBUG] Thread loop started, running={self._running}")

        print(f"[CONTEXT DEBUG] DEEPFACE_INTERVAL={DEEPFACE_INTERVAL} frames")

        

        while self._running:

            frame = camera_manager.get_frame()

            if frame is None:

                time.sleep(0.05)

                continue



            self._frame_count += 1

            

            if self._frame_count % 100 == 0:

                print(f"[CONTEXT DEBUG] Frame count: {self._frame_count}, analyzing={self._analyzing}")

            

            if self._frame_count >= DEEPFACE_INTERVAL and not self._analyzing:

                print(f"[CONTEXT DEBUG] *** Starting DeepFace analysis (frame {self._frame_count}) ***")

                self._frame_count = 0

                self._analyzing   = True

                t = threading.Thread(target=self._analyze,

                                     args=(frame.copy(),), daemon=True)

                t.start()



            time.sleep(0.01)



        state.update(thread_status={**state.thread_status,

                                    "ContextThread": "stopped"})



    def _analyze(self, frame):

        print(f"[CONTEXT DEBUG] _analyze() called, frame shape: {frame.shape}")

        try:

            print(f"[CONTEXT DEBUG] Calling DeepFace.analyze()...")

            results = DeepFace.analyze(

                frame,

                actions=DEEPFACE_ACTIONS,

                enforce_detection=DEEPFACE_ENFORCE,

                silent=True

            )

            print(f"[CONTEXT DEBUG] DeepFace.analyze() returned: {type(results)}")

            

            if isinstance(results, list):

                print(f"[CONTEXT DEBUG] Results is list, length={len(results)}")

                results = results[0]



            print(f"[CONTEXT DEBUG] Results keys: {results.keys()}")

            

            gender  = results.get("dominant_gender", GENDER_UNKNOWN)

            emotion = results.get("dominant_emotion", EMOTION_UNKNOWN)

            

            print(f"[CONTEXT DEBUG] Extracted: gender={gender}, emotion={emotion}")



            region = results.get("region", {})

            face_h = region.get("h", 0)

            img_h  = frame.shape[0]

            norm_h = face_h / img_h if img_h > 0 else 0

            distance  = "near" if norm_h > FACE_DISTANCE_THRESH else "far"

            attention = norm_h > FACE_DISTANCE_THRESH

            

            print(f"[CONTEXT DEBUG] face_h={face_h}, img_h={img_h}, norm_h={norm_h:.3f}, distance={distance}")



            state.update(

                gender=gender,

                emotion=emotion,

                face_detected=True,

                user_distance=distance,

                attention=attention,

                mode=MODE_ACTIVE

            )

            print(f"[CONTEXT DEBUG] State updated successfully")

            _log.info(f"Context: gender={gender} emotion={emotion} dist={distance}")



        except Exception as e:

            print(f"[CONTEXT DEBUG] *** EXCEPTION in DeepFace: {type(e).__name__}: {e}")

            state.update(

                face_detected=False,

                user_distance="unknown",

                attention=False,

                mode=MODE_IDLE

            )

            _log.debug(f"DeepFace analysis: {e}")

        finally:

            print(f"[CONTEXT DEBUG] _analyze() finished, analyzing={self._analyzing}")

            self._analyzing = False





                  

context_detector = ContextDetector()

