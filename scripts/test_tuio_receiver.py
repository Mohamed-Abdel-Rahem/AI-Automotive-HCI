import pathlib

import sys

import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from modules.state_manager import state

from modules.tuio_receiver import tuio_receiver



def main():

    state.set("running", True)

    tuio_receiver._execute_symbol(0)

    time.sleep(0.25)

    command = state.get("last_command")

    print(f"id=0 detected={state.get('detected_marker_id')} command={command.get('command') if command else None} menu_open={state.get('menu_open')}")

    for angle in [0.0, 0.45, 0.9, 1.35]:

        tuio_receiver._handle_rotation_marker(1, angle)

        time.sleep(0.25)

        command = state.get("last_command")

        print(f"id=1 angle={angle} selected={state.get('menu_selected')} command={command.get('command') if command else None}")

    tuio_receiver._execute_symbol(2)

    time.sleep(0.25)

    command = state.get("last_command")

    print(f"id=2 detected={state.get('detected_marker_id')} command={command.get('command') if command else None} selected={state.get('selected_menu_item')}")

    time.sleep(0.2)



if __name__ == "__main__":

    main()
