#!/usr/bin/env python3
"""Sends console commands to the running server. Usage: rcon.py <server dir> <command>..."""
import socket
import struct
import sys
from pathlib import Path


def read(sock: socket.socket, size: int) -> bytes:
    data = b""
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("the server closed the connection")
        data += chunk
    return data


def request(sock: socket.socket, kind: int, body: str) -> tuple[int, str]:
    payload = struct.pack("<ii", 1, kind) + body.encode() + b"\0\0"
    sock.sendall(struct.pack("<i", len(payload)) + payload)
    length = struct.unpack("<i", read(sock, 4))[0]
    reply = read(sock, length)
    return struct.unpack("<i", reply[:4])[0], reply[8:-2].decode(errors="replace")


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    lines = (Path(sys.argv[1]) / "server.properties").read_text().splitlines()
    props = dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    with socket.create_connection(("127.0.0.1", int(props.get("rcon.port", 25575))), timeout=120) as sock:
        if request(sock, 3, props["rcon.password"])[0] == -1:
            print("rcon: wrong password", file=sys.stderr)
            return 1
        for command in sys.argv[2:]:
            print(request(sock, 2, command)[1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
