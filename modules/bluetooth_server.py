import random
import threading
import time
from modules.state_manager import state

class BluetoothServer:
    def __init__(self):
        self.running = False

    def start(self):
        self.running = True
        threading.Thread(target=self._simulate, daemon=True).start()
        print("[Bluetooth] Mock server started")

    def _simulate(self):
        time.sleep(1)
        user_id = f"USER_{random.randint(1000,9999)}"
        state.set("user_id", user_id)
        print(f"[Bluetooth] Discovered device: {user_id}")

    def stop(self):
        self.running = False

bluetooth_server = BluetoothServer()