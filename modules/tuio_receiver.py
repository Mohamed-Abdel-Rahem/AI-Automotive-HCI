import socket

import struct

import threading

from modules.circular_menu import circular_menu

from modules.event_dispatcher import publish_command

from modules.state_manager import state

from utils.config import TUIO_HOST, TUIO_PORT

from utils.constants import VIEW_BACK, VIEW_FRONT, VIEW_INTERIOR




def _pad4(index):

    return (index + 3) & ~3



def _read_string(data, index):

    end = data.index(b"\0", index)

    value = data[index:end].decode("utf-8", errors="ignore")

    return value, _pad4(end + 1)



def _read_args(data, index, tags):

    args = []

    for tag in tags:

        if tag == "s":

            value, index = _read_string(data, index)

            args.append(value)

        elif tag == "i":

            args.append(struct.unpack_from(">i", data, index)[0])

            index += 4

        elif tag == "f":

            args.append(struct.unpack_from(">f", data, index)[0])

            index += 4

    return args



def _iter_osc_messages(data):

    if data.startswith(b"#bundle"):

        index = 16

        while index + 4 <= len(data):

            size = struct.unpack_from(">i", data, index)[0]

            index += 4

            if size <= 0 or index + size > len(data):

                break

            yield from _iter_osc_messages(data[index:index + size])

            index += size

        return

    try:

        address, index = _read_string(data, 0)

        tags, index = _read_string(data, index)

        if tags.startswith(","):

            tags = tags[1:]

        yield address, _read_args(data, index, tags)

    except Exception:

        return



class TuioReceiver:

    def __init__(self):

        self.running = False

        self.thread = None

        self.sock = None

        self._last_symbol = None

        self._rotation_angles = {}

        self._rotation_step = 0.35



    def start(self):

        if self.running:

            return

        self.running = True

        self.thread = threading.Thread(target=self._run, name="TuioReceiverThread", daemon=True)

        self.thread.start()

        print(f"[TUIO] Listening on UDP {TUIO_HOST}:{TUIO_PORT}")



    def _run(self):

        state.update(thread_status={**state.thread_status, "TuioReceiverThread": "ok"})

        try:

            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            self.sock.bind((TUIO_HOST, TUIO_PORT))

            self.sock.settimeout(0.5)

            while self.running:

                try:

                    data, _ = self.sock.recvfrom(4096)

                except socket.timeout:

                    continue

                self._handle_packet(data)

        except Exception as exc:

            publish_command("tuio", "TUIO_ERROR", {"error": str(exc)})

            state.update(thread_status={**state.thread_status, "TuioReceiverThread": "error"})

        finally:

            if self.sock:

                self.sock.close()

            state.update(thread_status={**state.thread_status, "TuioReceiverThread": "stopped"})



    def _handle_packet(self, data):

        for address, args in _iter_osc_messages(data):

            if address != "/tuio/2Dobj" or len(args) < 3:

                continue

            if args[0] != "set":

                continue

            symbol_id = int(args[2])

            angle = float(args[5]) if len(args) > 5 else 0.0

            state.set("detected_marker_id", symbol_id)

            if symbol_id == 1:

                self._handle_rotation_marker(symbol_id, angle)

                continue

            if symbol_id != self._last_symbol:

                self._last_symbol = symbol_id

                self._execute_symbol(symbol_id)



    def _handle_rotation_marker(self, symbol_id, angle):

        if not state.get("menu_open"):

            circular_menu.open()

            publish_command("tuio", "OPEN_MENU", {"marker_id": symbol_id, "type": "tuio_rotation"})

            print("[TUIO] Marker 1: OPEN_MENU")

        previous = self._rotation_angles.get(symbol_id)

        if previous is None:

            self._rotation_angles[symbol_id] = angle

            return

        delta = self._angle_delta(previous, angle)

        if abs(delta) < self._rotation_step:

            return

        direction = 1 if delta > 0 else -1

        steps = max(1, int(abs(delta) / self._rotation_step))

        for _ in range(steps):

            circular_menu.navigate(direction)

        self._rotation_angles[symbol_id] = angle

        item = circular_menu.get_selected_item()

        publish_command("tuio", "MENU_NEXT_ITEM" if direction > 0 else "MENU_PREVIOUS_ITEM", {"marker_id": symbol_id, "selected_item": item, "selected_index": state.get("menu_selected"), "angle": angle})

        print(f"[TUIO] Marker 1 rotation: {item}")



    @staticmethod

    def _angle_delta(previous, current):

        delta = current - previous

        while delta > 3.14159265:

            delta -= 6.2831853

        while delta < -3.14159265:

            delta += 6.2831853

        return delta



    @staticmethod

    def _execute_symbol(symbol_id):

        action_map = {

            0: ("OPEN_MENU", {"marker_id": symbol_id, "type": "tuio_fiducial"}),

            2: ("MENU_SELECT", {"marker_id": symbol_id, "type": "tuio_fiducial"}),

            3: ("CLOSE_MENU", {"marker_id": symbol_id, "type": "tuio_fiducial"}),

            4: ("OPEN_AR_SCENE", {"marker_id": symbol_id, "scene": "interior", "type": "tuio_fiducial"}),

            5: ("OPEN_PAGE", {"marker_id": symbol_id, "page": "details", "type": "tuio_fiducial"}),

        }

        if symbol_id == 0:

            circular_menu.open()

        elif symbol_id == 2:

            item = circular_menu.get_selected_item()

            state.set("selected_menu_item", item)

            publish_command("tuio", "MENU_SELECT", {"marker_id": symbol_id, "selected_item": item, "selected_index": state.get("menu_selected"), "type": "tuio_fiducial"})

            print(f"[TUIO] Marker 2 select: {item}")

            if item == "Exit":

                state.set("running", False)

            else:

                circular_menu.close()

            return

        elif symbol_id == 3:

            circular_menu.close()

        elif symbol_id == 4:

            state.set("current_view", VIEW_INTERIOR)

        elif symbol_id == 5:

            state.set("current_view", VIEW_BACK)

        command, payload = action_map.get(symbol_id, ("MARKER_ACTION", {"marker_id": symbol_id, "type": "tuio_fiducial"}))

        publish_command("tuio", command, payload)

        print(f"[TUIO] Marker {symbol_id}: {command}")



    def stop(self):

        self.running = False

        if self.sock:

            try:

                self.sock.close()

            except Exception:

                pass




tuio_receiver = TuioReceiver()
