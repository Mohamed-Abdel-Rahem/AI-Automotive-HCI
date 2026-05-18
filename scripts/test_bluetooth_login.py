import argparse
import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from modules.profile_manager import profile_manager
from utils.config import BLUETOOTH_STATIC_MAC


async def real_scan():
    from bleak import BleakScanner
    devices = await BleakScanner.discover(timeout=5.0)
    print("Nearby Bluetooth devices:")
    for device in devices:
        name = device.name or "Unknown"
        mac = (device.address or "").upper()
        profile = profile_manager.find_by_mac(mac)
        marker = "MATCH" if profile else "NO_MATCH"
        print(f"{marker} | {name} | {mac}")
        if profile:
            print(f"LOGIN: {profile['name']} level={profile.get('level')} preferences={profile.get('preferences')}")
            return
    print("No known MAC found in data/users.json")


def static_login():
    profile = profile_manager.find_by_mac(BLUETOOTH_STATIC_MAC)
    print(f"Real Bluetooth MAC: {BLUETOOTH_STATIC_MAC}")
    if profile:
        print(f"LOGIN: {profile['name']}")
        print(f"LEVEL: {profile.get('level')}")
        print(f"PREFERENCES: {profile.get('preferences')}")
        print(f"LAYOUT: {profile.get('layout')}")
    else:
        print("Static MAC is not registered in data/users.json")


def mock_scan(mac):
    mac = mac.upper()
    profile = profile_manager.find_by_mac(mac)
    print(f"Mock detected device MAC: {mac}")
    if profile:
        print(f"LOGIN: {profile['name']}")
        print(f"LEVEL: {profile.get('level')}")
        print(f"PREFERENCES: {profile.get('preferences')}")
        print(f"LAYOUT: {profile.get('layout')}")
    else:
        print("No user found for this MAC in data/users.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--static", action="store_true")
    parser.add_argument("--mac", default="00:11:22:33:44:55")
    args = parser.parse_args()
    if args.static:
        static_login()
    elif args.real:
        asyncio.run(real_scan())
    else:
        mock_scan(args.mac)


if __name__ == "__main__":
    main()
