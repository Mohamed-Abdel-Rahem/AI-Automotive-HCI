import json

import os

from utils.config import BASE_DIR

from modules.event_dispatcher import publish_command

from modules.profile_manager import profile_manager

from modules.state_manager import state



try:

    from deepface import DeepFace

    _DEEPFACE_OK = True

except ImportError:

    DeepFace = None

    _DEEPFACE_OK = False





class FaceIdentityService:













    def __init__(self, path=None):

        self.path = path or os.path.join(BASE_DIR, "data", "faces.json")

        self.faces = []

        self.load()



    def load(self):

        if os.path.isfile(self.path):

            with open(self.path, "r", encoding="utf-8") as f:

                self.faces = json.load(f).get("faces", [])

        return self.faces



    def save(self):

        os.makedirs(os.path.dirname(self.path), exist_ok=True)

        with open(self.path, "w", encoding="utf-8") as f:

            json.dump({"faces": self.faces}, f, indent=2)



    def register_face(self, user_id, embedding, preferences=None):

        embedding = [float(x) for x in embedding]

        record = {

            "user_id": user_id,

            "embedding": embedding,

            "preferences": preferences or {},

        }

        self.faces = [f for f in self.faces if f.get("user_id") != user_id]

        self.faces.append(record)

        self.save()

        publish_command("face", "FACE_REGISTERED", {"user_id": user_id})

        return record



    def register_from_frame(self, frame, user_id, name=None, preferences=None):

        embedding = self.embedding_from_frame(frame)

        if embedding is None:

            publish_command("face", "FACE_REGISTER_FAILED", {"user_id": user_id})

            return None

        if not profile_manager.get_user(user_id):

            profile_manager.create_user({

                "id": user_id,

                "name": name or user_id,

                "mac": "",

                "level": "beginner",

                "preferences": preferences or {"theme": "calm", "content": "simple"},

                "layout": {"menu_scale": 1.0, "ui_side": "center"},

                "state": {"last_view": state.get("current_view")},

            })

        return self.register_face(user_id, embedding, preferences=preferences)



    def identify_from_frame(self, frame):

        embedding = self.embedding_from_frame(frame)

        if embedding is None:

            return None

        return self.match_embedding(embedding)



    @staticmethod

    def embedding_from_frame(frame):

        if not _DEEPFACE_OK:

            return None

        try:

            reps = DeepFace.represent(

                frame,

                model_name="Facenet",

                enforce_detection=False,

            )

            if isinstance(reps, list) and reps:

                return reps[0].get("embedding")

            if isinstance(reps, dict):

                return reps.get("embedding")

        except Exception:

            return None

        return None



    def match_embedding(self, embedding, threshold=0.45):

        best = None

        best_dist = float("inf")

        for record in self.faces:

            dist = self._cosine_distance(embedding, record.get("embedding", []))

            if dist < best_dist:

                best, best_dist = record, dist

        if best and best_dist <= threshold:

            user = profile_manager.get_user(best["user_id"])

            profile_manager.login(user)

            state.set("face_user_id", best["user_id"])

            state.set("user_profile", user or {})

            publish_command("face", "FACE_LOGIN", {"user_id": best["user_id"], "name": (user or {}).get("name"), "distance": best_dist})

            return best

        return None



    @staticmethod

    def _cosine_distance(a, b):

        if not a or not b or len(a) != len(b):

            return float("inf")

        dot = sum(x * y for x, y in zip(a, b))

        na = sum(x * x for x in a) ** 0.5

        nb = sum(y * y for y in b) ** 0.5

        if not na or not nb:

            return float("inf")

        return 1.0 - dot / (na * nb)





face_identity_service = FaceIdentityService()

