import tempfile

import sys

from pathlib import Path



sys.path.insert(0, str(Path(__file__).resolve().parents[1]))



from modules.event_dispatcher import publish_command

from modules.profile_manager import ProfileManager

from modules.trajectory_recognizer import OneDollarRecognizer

from modules.state_manager import state





def test_one_dollar_recognizes_circle():

    recognizer = OneDollarRecognizer()

    points = recognizer._circle_template()

    name, score = recognizer.recognize(points)

    assert name == "Circle"

    assert score > 0.8





def test_profile_crud(tmp_path=None):

    if tmp_path is None:

        temp_dir = tempfile.TemporaryDirectory()

        tmp_path = Path(temp_dir.name)

    manager = ProfileManager(str(tmp_path / "users.json"))

    user = {

        "id": "u1",

        "name": "User One",

        "mac": "11:22",

        "level": "beginner",

        "preferences": {},

        "layout": {},

        "state": {},

    }

    manager.create_user(user)

    assert manager.get_user("u1")["name"] == "User One"

    manager.update_user("u1", {"preferences": {"theme": "calm"}})

    assert manager.get_user("u1")["preferences"]["theme"] == "calm"

    assert manager.delete_user("u1") is True





def test_publish_command_updates_state():

    packet = publish_command("test", "OPEN_MENU", {"shape": "Circle"})

    assert state.get("last_command") == packet

    assert state.get("command_history")[-1]["command"] == "OPEN_MENU"





if __name__ == "__main__":

    test_one_dollar_recognizes_circle()

    test_profile_crud()

    test_publish_command_updates_state()

    print("phase iii/iv tests passed")

