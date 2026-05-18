from modules.event_dispatcher import publish_command

from modules.profile_manager import profile_manager

from modules.state_manager import state





class AdaptiveService:

    def __init__(self):

        self._last_signature = None



    def update(self):

        profile = state.get("user_profile") or {}

        level = profile.get("level", "beginner")

        emotion = state.get("emotion")

        gaze = state.get("gaze_direction")

        signature = (state.get("user_id"), level, emotion, gaze)

        if signature == self._last_signature:

            return

        self._last_signature = signature



        layout = dict(profile.get("layout", {}))

        if gaze in ("left", "right"):

            layout["ui_side"] = gaze

        if emotion in ("sad", "angry", "confused"):

            layout["complexity"] = "reduced"

        elif level == "advanced":

            layout["complexity"] = "advanced"

        else:

            layout["complexity"] = "simple"



        state.set("layout_state", layout)

        content = profile_manager.content_for_level(level)

        publish_command(

            "context",

            "ADAPT_INTERFACE",

            {

                "user_id": state.get("user_id"),

                "level": level,

                "emotion": emotion,

                "gaze": gaze,

                "layout": layout,

                "content": content[:3],

            },

        )



    def persist_layout(self):

        user_id = state.get("user_id")

        if user_id:

            profile_manager.update_user(user_id, {"layout": state.get("layout_state") or {}})





adaptive_service = AdaptiveService()

