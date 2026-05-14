import socket
import json
import threading
import time
from modules.state_manager import state

class SocketManager:
    def __init__(self):
        self.sock = None
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        connected = False
        for _ in range(3):
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect(('localhost', 9000))
                connected = True
                print("[Socket] Connected to C# server on port 9000")
                break
            except:
                time.sleep(1)
        if not connected:
            print("[Socket] No C# server found, running in mock mode (data not sent)")
            self.sock = None

        while self.running:
            if self.sock:
                data = {
                    'gesture': state.get('last_gesture'),
                    'gender': state.get('gender'),
                    'emotion': state.get('emotion'),
                    'mode': state.get('mode'),
                    'view': state.get('current_view')
                }
                try:
                    msg = json.dumps(data) + '\n'
                    self.sock.sendall(msg.encode())
                except:
                    self.sock = None
            time.sleep(0.2)

    def stop(self):
        self.running = False
        if self.sock:
            self.sock.close()

socket_manager = SocketManager()