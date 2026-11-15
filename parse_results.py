#!/usr/bin/env python3
"""Summarise fio JSON results into results.csv (mean and std dev over repetitions).

Usage: python3 parse_results.py [lab_dir]     (default: ~/fio-lab)
"""
import csv
import glob
import json
import os
import re
import statistics
import sys
from collections import defaultdict

lab = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/fio-lab")
files = sorted(glob.glob(os.path.join(lab, "results", "case*_qd*_run*.json")))
if not files:
    sys.exit(f"No JSON results found in {lab}/results")

METRICS = ["iops", "bw_mib_s", "lat_avg_us", "p95_us", "p99_us"]
runs = defaultdict(list)  # (case, qd, direction) -> list of metric dicts

for path in files:
    m = re.search(r"case(\w)_qd(\d+)_run(\d+)\.json$", path)
    case, qd = m.group(1), int(m.group(2))
    with open(path) as f:
        job = json.load(f)["jobs"][0]
    for direction in ("read", "write"):
        d = job[direction]
        if d["total_ios"] == 0:
            continue
        pct = d["clat_ns"].get("percentile", {})
        runs[(case, qd, direction)].append({
            "iops": d["iops"],
            "bw_mib_s": d["bw"] / 1024,            # fio reports KiB/s
            "lat_avg_us": d["lat_ns"]["mean"] / 1000,
            "p95_us": pct.get("95.000000", 0) / 1000,
            "p99_us": pct.get("99.000000", 0) / 1000,
        })

header = ["case", "qd", "dir", "runs"]
for k in METRICS:
    header += [k + "_mean", k + "_sd"]

rows = []
for (case, qd, direction), vals in sorted(runs.items()):
    row = [case, qd, direction, len(vals)]
    for k in METRICS:
        xs = [v[k] for v in vals]
        sd = statistics.stdev(xs) if len(xs) > 1 else 0.0
        row += [round(statistics.mean(xs), 2), round(sd, 2)]
    rows.append(row)

out = os.path.join(lab, "results.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(rows)

print(f"{'case':<5}{'qd':>4} {'dir':<6}{'IOPS':>10}{'BW MiB/s':>10}"
      f"{'avg us':>10}{'P95 us':>10}{'P99 us':>10}")
for r in rows:
    print(f"{r[0]:<5}{r[1]:>4} {r[2]:<6}{r[4]:>10.0f}{r[6]:>10.1f}"
          f"{r[8]:>10.0f}{r[10]:>10.0f}{r[12]:>10.0f}")
print(f"\nWrote {out}")
