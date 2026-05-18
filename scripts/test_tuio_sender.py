import argparse

import socket

import struct

import time



def _osc_string(value):

    data = value.encode("utf-8") + b"\0"

    data += b"\0" * ((4 - len(data) % 4) % 4)

    return data



def _message(symbol_id, session_id=1001, angle=0.0):

    data = _osc_string("/tuio/2Dobj")

    data += _osc_string(",siiffffffff")

    data += _osc_string("set")

    data += struct.pack(">ii", session_id, symbol_id)

    data += struct.pack(">ffffffff", 0.5, 0.5, angle, 0.0, 0.0, 0.0, 0.0, 0.0)

    return data



def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--id", type=int, default=0)

    parser.add_argument("--angle", type=float, default=0.0)

    parser.add_argument("--rotate-demo", action="store_true")

    parser.add_argument("--host", default="127.0.0.1")

    parser.add_argument("--port", type=int, default=3333)

    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    if args.rotate_demo:

        for angle in [0.0, 0.45, 0.9, 1.35]:

            sock.sendto(_message(args.id, angle=angle), (args.host, args.port))

            time.sleep(0.25)

        print(f"Sent TUIO rotation demo id={args.id} to {args.host}:{args.port}")

        return

    for _ in range(5):

        sock.sendto(_message(args.id, angle=args.angle), (args.host, args.port))

        time.sleep(0.15)

    print(f"Sent TUIO marker id={args.id} to {args.host}:{args.port}")



if __name__ == "__main__":

    main()
