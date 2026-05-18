import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from modules.adaptive_service import adaptive_service
from modules.profile_manager import profile_manager
from modules.state_manager import state


def run_case(user_id, emotion, gaze):
    user = profile_manager.get_user(user_id)
    profile_manager.login(user)
    state.update(emotion=emotion, gaze_direction=gaze)
    adaptive_service._last_signature = None
    adaptive_service.update()
    command = state.get("last_command")
    print("=" * 50)
    print(f"USER: {user['name']}")
    print(f"LEVEL: {user['level']}")
    print(f"EMOTION: {emotion}")
    print(f"GAZE: {gaze}")
    print(f"LAYOUT: {state.get('layout_state')}")
    print(f"CONTENT: {command['payload']['content']}")
    print(f"COMMAND: {command['command']}")


def main():
    run_case("demo_beginner", "neutral", "left")
    run_case("demo_advanced", "happy", "right")
    run_case("demo_beginner", "angry", "center")


if __name__ == "__main__":
    main()
