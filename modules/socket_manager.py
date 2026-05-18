import json

import socket

import threading

import time

from utils.config import SOCKET_HOST, SOCKET_PORT, SOCKET_TIMEOUT, SOCKET_RECONNECT_WAIT

from modules.event_dispatcher import publish_command

from modules.state_manager import state





class SocketManager:





    def __init__(self):

        self.sock = None

        self.running = False

        self.thread = None

        self._last_sent_ts = 0.0



    def start(self):

        if self.running:

            return

        self.running = True

        self.thread = threading.Thread(target=self._run, name="SocketThread", daemon=True)

        self.thread.start()



    def _run(self):

        state.update(thread_status={**state.thread_status, "SocketThread": "ok"})

        while self.running:

            if not self.sock:

                self._connect()

                time.sleep(0.1)

                continue

            try:

                self._send_latest_command()

                self._receive_commands()

            except OSError:

                self._close()

            time.sleep(0.05)

        self._close()

        state.update(thread_status={**state.thread_status, "SocketThread": "stopped"})



    def _connect(self):

        try:

            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            self.sock.settimeout(SOCKET_TIMEOUT)

            self.sock.connect((SOCKET_HOST, SOCKET_PORT))

            self.sock.setblocking(False)

            state.update(socket_connected=True, last_socket_msg="connected")

            publish_command("socket", "PYTHON_CONNECTED", {"host": SOCKET_HOST, "port": SOCKET_PORT})

            print(f"[Socket] Connected to Unity/C# on {SOCKET_HOST}:{SOCKET_PORT}")

        except OSError:

            self._close()

            state.update(socket_connected=False, last_socket_msg="mock mode")

            time.sleep(SOCKET_RECONNECT_WAIT)



    def _send_latest_command(self):

        command = state.get("last_command")

        if not command or command.get("timestamp") == self._last_sent_ts:

            heartbeat = {

                "source": "python",

                "command": "STATE_UPDATE",

                "payload": self._snapshot_payload(),

                "timestamp": time.time(),

            }

            self._send_packet(heartbeat)

            return

        self._send_packet(command)

        self._last_sent_ts = command.get("timestamp", 0.0)



    def _send_packet(self, packet):

        if not self.sock:

            return

        msg = json.dumps(packet, ensure_ascii=False) + "\n"

        self.sock.sendall(msg.encode("utf-8"))

        state.set("last_socket_msg", packet.get("command", "sent"))



    def _receive_commands(self):

        if not self.sock:

            return

        try:

            data = self.sock.recv(4096)

        except BlockingIOError:

            return

        if not data:

            return

        for line in data.decode("utf-8", errors="ignore").splitlines():

            if not line.strip():

                continue

            try:

                packet = json.loads(line)

            except json.JSONDecodeError:

                continue

            self._handle_unity_command(packet)



    def _handle_unity_command(self, packet):

        command = packet.get("command")

        payload = packet.get("payload") or {}

        if command == "SET_TRACKING_MODE":

            state.set("active_tracking_mode", payload.get("mode", "skeleton"))

        elif command == "SAVE_LAYOUT":

            state.set("layout_state", payload.get("layout", {}))

        state.set("last_socket_msg", f"rx:{command}")



    def _snapshot_payload(self):

        return {

            "gesture": state.get("last_gesture"),

            "shape": state.get("last_shape"),

            "gender": state.get("gender"),

            "emotion": state.get("emotion"),

            "gaze": state.get("gaze_direction"),

            "object": state.get("detected_object"),

            "marker_id": state.get("detected_marker_id"),

            "mode": state.get("mode"),

            "view": state.get("current_view"),

            "user_id": state.get("user_id"),

            "layout": state.get("layout_state"),

        }



    def _close(self):

        if self.sock:

            try:

                self.sock.close()

            except OSError:

                pass

        self.sock = None

        state.set("socket_connected", False)



    def stop(self):

        self.running = False

        self._close()





socket_manager = SocketManager()

