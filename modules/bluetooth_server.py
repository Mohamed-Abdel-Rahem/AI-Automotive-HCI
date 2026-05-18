import asyncio

import random

import threading

import time

from modules.state_manager import state

from modules.event_dispatcher import publish_command

from modules.profile_manager import profile_manager

from utils.config import (

    BLUETOOTH_ALLOW_MOCK_FALLBACK,

    BLUETOOTH_REAL_SCAN,

    BLUETOOTH_SCAN_SECONDS,

    BLUETOOTH_STATIC_LOGIN,

    BLUETOOTH_STATIC_MAC,

)



try:

    from bleak import BleakScanner

    _BLEAK_OK = True

except ImportError:

    BleakScanner = None

    _BLEAK_OK = False





class BluetoothServer:

    def __init__(self):

        self.running = False

        self.thread = None



    def start(self):

        if self.running:

            return

        self.running = True

        self.thread = threading.Thread(target=self._run, name="BluetoothThread", daemon=True)

        self.thread.start()

        mode = "real scan" if BLUETOOTH_REAL_SCAN and _BLEAK_OK else "mock fallback"

        print(f"[Bluetooth] Started ({mode})")



    def _run(self):

        state.update(thread_status={**state.thread_status, "BluetoothThread": "ok"})

        if BLUETOOTH_REAL_SCAN and _BLEAK_OK:

            try:

                asyncio.run(self._scan_loop())

            except Exception as exc:

                publish_command("bluetooth", "BLUETOOTH_ERROR", {"error": str(exc)})

                if BLUETOOTH_ALLOW_MOCK_FALLBACK:

                    self._simulate()

        elif BLUETOOTH_ALLOW_MOCK_FALLBACK:

            self._simulate()

        state.update(thread_status={**state.thread_status, "BluetoothThread": "stopped"})



    async def _scan_loop(self):

        while self.running and not state.get("user_id"):

            devices = await BleakScanner.discover(timeout=BLUETOOTH_SCAN_SECONDS)

            for device in devices:

                mac = (device.address or "").upper()

                profile = profile_manager.find_by_mac(mac)

                if profile:

                    self._login(profile, mac, real=True, static=False)

                    return

            publish_command(

                "bluetooth",

                "BLUETOOTH_SCAN_COMPLETE",

                {"devices": [{"name": d.name, "mac": d.address} for d in devices]},

            )

            if BLUETOOTH_STATIC_LOGIN:

                profile = profile_manager.find_by_mac(BLUETOOTH_STATIC_MAC)

                if profile:

                    self._login(profile, BLUETOOTH_STATIC_MAC, real=False, static=True)

                    return

            await asyncio.sleep(1.0)



    def _simulate(self):

        time.sleep(1)

        known_macs = ["00:11:22:33:44:55", "AA:BB:CC:DD:EE:FF"]

        mac = random.choice(known_macs)

        profile = profile_manager.find_by_mac(mac)

        if profile:

            self._login(profile, mac, real=False, static=False)

        else:

            user_id = f"USER_{random.randint(1000,9999)}"

            state.set("user_id", user_id)

            publish_command("bluetooth", "UNKNOWN_DEVICE", {"mac": mac})

            print(f"[Bluetooth] Unknown device: {user_id}")



    @staticmethod

    def _login(profile, mac, real, static=False):

        loaded = profile_manager.login(profile)

        publish_command("bluetooth", "USER_LOGIN", {"user": loaded, "mac": mac, "real_scan": real, "static_login": static})

        mode = "static" if static else "real" if real else "mock"

        print(f"[Bluetooth] Auto login: {loaded['name']} ({mac}) [{mode}]")



    def stop(self):

        self.running = False





bluetooth_server = BluetoothServer()

