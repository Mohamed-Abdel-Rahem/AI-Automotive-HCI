import json
import socket


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 9000))
    server.listen(1)
    print("Socket test server listening on port 9000")
    print("Run Python client or main_launcher, then press C/R/T/Z")
    while True:
        client, address = server.accept()
        print("Python connected:", address)
        with client:
            client.sendall(b'{"command":"SET_TRACKING_MODE","payload":{"mode":"skeleton"}}\n')
            buffer = b""
            while True:
                data = client.recv(4096)
                if not data:
                    break
                buffer += data
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    if not line.strip():
                        continue
                    text = line.decode("utf-8", errors="ignore")
                    print("Received from Python:")
                    print(text)
                    try:
                        packet = json.loads(text)
                    except json.JSONDecodeError:
                        print("Invalid JSON")
                        continue
                    command = packet.get("command")
                    source = packet.get("source")
                    print(f"Action response: source={source}, command={command}")


if __name__ == "__main__":
    main()
