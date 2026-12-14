import socket
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind(("127.0.0.1", 0))
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as c:
        c.settimeout(2)
        s.settimeout(2)
        for msg in (b"AA", b"BCD"):
            c.sendto(msg, s.getsockname())
        for i in range(2):
            data, addr = s.recvfrom(32)
            print(i + 1, data, addr)
