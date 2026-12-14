"""两轮本机回环实验。只监听 127.0.0.1 的临时端口，不访问外部站点。"""
import math
import threading
import time
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # 每十次中有一次在模拟业务逻辑中多等待 60 ms。
        if self.path == "/slow":
            time.sleep(0.060)
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args):
        pass

def percentile(xs, p):
    return sorted(xs)[math.ceil(len(xs) * p / 100) - 1]

def measure(addr, inject):
    samples = []
    for i in range(40):
        client = HTTPConnection(*addr, timeout=3)
        path = "/slow" if inject and i % 10 == 9 else "/"
        try:
            t0 = time.perf_counter()
            client.connect()
            t1 = time.perf_counter()
            client.request("GET", path)
            resp = client.getresponse()
            t2 = time.perf_counter()
            if resp.status != 200 or resp.read() != b"ok":
                raise RuntimeError("Unexpected HTTP response")
            t3 = time.perf_counter()
            samples.append(tuple(1000 * t for t in (t1-t0, t2-t1, t3-t0)))
        finally:
            client.close()
    print("round=%s  n=%d  unit=ms" % ("delayed" if inject else "baseline", len(samples)))
    for name, seq in zip(("connect", "headers", "total"), zip(*samples)):
        print("%-9s p50=%7.3f  p95=%7.3f  max=%7.3f" %
              (name, percentile(seq, 50), percentile(seq, 95), max(seq)))

def main():
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            measure(server.server_address, False)
            measure(server.server_address, True)
        finally:
            server.shutdown()
            t.join()

if __name__ == "__main__":
    main()
