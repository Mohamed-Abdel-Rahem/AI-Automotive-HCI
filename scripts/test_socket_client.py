import json
import socket
import sys
import time


COMMANDS = {
    "circle": ("skeleton", "OPEN_MENU", {"shape": "Circle", "confidence": 1.0}),
    "square": ("skeleton", "CHANGE_CONTENT", {"shape": "Square", "confidence": 1.0}),
    "triangle": ("skeleton", "BACK", {"shape": "Triangle", "confidence": 1.0}),
    "zigzag": ("skeleton", "CONTROL_AR_OBJECT", {"shape": "Zigzag", "confidence": 1.0}),
    "happy": ("context", "ADAPT_INTERFACE", {"emotion": "happy", "level": "beginner"}),
    "login": ("bluetooth", "USER_LOGIN", {"user": {"id": "demo_beginner", "name": "Demo Beginner"}}),
}


def main():
    key = sys.argv[1].lower() if len(sys.argv) > 1 else "circle"
    source, command, payload = COMMANDS.get(key, COMMANDS["circle"])
    packet = {
        "source": source,
        "command": command,
        "payload": payload,
        "timestamp": time.time(),
    }
    with socket.create_connection(("127.0.0.1", 9000), timeout=5) as sock:
        sock.settimeout(1)
        try:
            response = sock.recv(4096).decode("utf-8", errors="ignore").strip()
            if response:
                print("Received from C#:", response)
        except socket.timeout:
            pass
        sock.sendall((json.dumps(packet) + "\n").encode("utf-8"))
        print("Sent to C#:", json.dumps(packet))


if __name__ == "__main__":
    main()
