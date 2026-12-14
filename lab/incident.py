"""读取讲义的模拟数据。headers_ms 从连接完成算起，total_ms 从建连开始算起。"""
import csv
from pathlib import Path
from timings import percentile

with Path(__file__).with_name("incident.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
for k in list(rows[0])[1:]:
    seq = [int(r[k]) for r in rows]
    print("%-17s p50=%3d  p95=%3d  max=%3d" %
          (k, percentile(seq, 50), percentile(seq, 95), max(seq)))
print("slowest requests")
for r in sorted(rows, key=lambda r: int(r["total_ms"]), reverse=True)[:2]:
    rest = int(r["headers_ms"]) - int(r["worker_queue_ms"])
    print("id=%s  headers_ms=%s  worker_queue_ms=%s  remainder_ms=%d" %
          (r['id'], r['headers_ms'], r['worker_queue_ms'], rest))
