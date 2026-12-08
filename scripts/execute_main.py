"""Driver for the sealed extension: runs the 15 (arm, seed) jobs and the analysis exactly as PROTOCOL.md lists them.

Each call goes through prt.integrity.run_with_receipt (one gzip receipt per call). Driver progress is JSONL.
A failed call is kept as it is and the driver moves on; nothing is retried here.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(ROOT, "environment", ".venv", "bin", "python")
ARMS = ("control", "dim", "joint")
SEEDS = (11, 12, 13, 14, 15)
OUT = os.path.join(ROOT, "results", "main")
RECEIPTS = os.path.join(OUT, "receipts")
PROGRESS = os.path.join(OUT, "driver-progress.jsonl")


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def main():
    changed = integrity.check_seal(ROOT)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + ", ".join(changed))
    os.makedirs(RECEIPTS, exist_ok=False)
    integrity.append_progress(PROGRESS, {"event": "start", "time": stamp()})
    failures = 0
    for seed in SEEDS:
        for arm in ARMS:
            cmd = [PY, os.path.join(ROOT, "scripts", "run_main.py"), "--arm", arm, "--seed", str(seed)]
            rec = integrity.run_with_receipt(cmd, os.path.join(RECEIPTS, f"{arm}-seed{seed}.json.gz"), cwd=ROOT,
                                             timeout=1800)
            failures += rec["returncode"] != 0
            integrity.append_progress(PROGRESS, {"event": "run", "arm": arm, "seed": seed, "time": stamp(),
                                                 "returncode": rec["returncode"], "timed_out": rec["timed_out"],
                                                 "seconds": rec["seconds"]})
    rec = integrity.run_with_receipt([PY, os.path.join(ROOT, "scripts", "analyse_main.py")],
                                     os.path.join(RECEIPTS, "analysis.json.gz"), cwd=ROOT, timeout=600)
    failures += rec["returncode"] != 0
    integrity.append_progress(PROGRESS, {"event": "analysis", "time": stamp(), "returncode": rec["returncode"]})
    integrity.append_progress(PROGRESS, {"event": "end", "time": stamp(), "failed_calls": failures})
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
