import json

import os

from copy import deepcopy

from utils.config import BASE_DIR

from modules.state_manager import state





class ProfileManager:

    def __init__(self, path=None):

        self.path = path or os.path.join(BASE_DIR, "data", "users.json")

        self.data = {"users": [], "content": []}

        self.load()



    def load(self):

        os.makedirs(os.path.dirname(self.path), exist_ok=True)

        if os.path.isfile(self.path):

            with open(self.path, "r", encoding="utf-8") as f:

                self.data = json.load(f)

        return self.data



    def save(self):

        with open(self.path, "w", encoding="utf-8") as f:

            json.dump(self.data, f, indent=2)



    def create_user(self, user):

        if self.get_user(user["id"]):

            raise ValueError(f"User already exists: {user['id']}")

        self.data.setdefault("users", []).append(user)

        self.save()

        return user



    def get_user(self, user_id):

        return next((u for u in self.data.get("users", []) if u.get("id") == user_id), None)



    def find_by_mac(self, mac):

        mac = (mac or "").lower()

        return next((u for u in self.data.get("users", []) if u.get("mac", "").lower() == mac), None)



    def update_user(self, user_id, changes):

        user = self.get_user(user_id)

        if not user:

            raise KeyError(user_id)

        self._deep_update(user, changes)

        self.save()

        return user



    def delete_user(self, user_id):

        before = len(self.data.get("users", []))

        self.data["users"] = [u for u in self.data.get("users", []) if u.get("id") != user_id]

        self.save()

        return len(self.data["users"]) != before



    def content_for_level(self, level):

        return [c for c in self.data.get("content", []) if c.get("level") == level]



    def login(self, user):

        if not user:

            return None

        profile = deepcopy(user)

        state.update(

            user_id=profile.get("id"),

            user_profile=profile,

            layout_state=profile.get("layout", {}),

        )

        last_view = profile.get("state", {}).get("last_view")

        if last_view:

            state.set("current_view", last_view)

        return profile



    @staticmethod

    def _deep_update(target, changes):

        for key, value in changes.items():

            if isinstance(value, dict) and isinstance(target.get(key), dict):

                ProfileManager._deep_update(target[key], value)

            else:

                target[key] = value





profile_manager = ProfileManager()

