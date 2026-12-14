"""Connect to the lab backend. Wait for the operator before completing a request."""
import socket
import sys

with socket.create_connection(("198.51.100.20", 8000), timeout=10) as client:
    print("local", client.getsockname(), "peer", client.getpeername(), flush=True)
    input("Press Enter to send HTTP GET > ")
    client.sendall(b"GET / HTTP/1.0\r\nHost: lab\r\n\r\n")
    print(client.makefile("rb").read().split(b"\r\n", 1)[0].decode(), flush=True)
