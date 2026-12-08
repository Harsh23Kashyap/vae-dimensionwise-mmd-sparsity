"""Primary analysis: paired difference joint minus dim in test sparsity over the 5 sealed seeds."""
import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

T_975_DF4 = 2.776
MARGIN = 0.03


def summarise(rows):
    by = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["seed"]] = r
    seeds = sorted(set(by.get("dim", {})) & set(by.get("joint", {})))
    diffs = [by["joint"][s]["test_sparsity"] - by["dim"][s]["test_sparsity"] for s in seeds]
    n = len(diffs)
    out = {"n_pairs": n, "diffs": diffs}
    if n < 2:
        out["verdict"] = "inconclusive: fewer than 2 complete pairs"
        return out
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    half = (T_975_DF4 if n == 5 else 2.0) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    elif hi < 0:
        verdict = "joint lower"
    elif lo > 0:
        verdict = "joint higher"
    else:
        verdict = "inconclusive"
    out.update({"mean_diff": mean, "sd_diff": sd, "ci95": [lo, hi], "margin": MARGIN, "verdict": verdict,
                "discordant_pairs": sum(1 for d in diffs if d > 0)})
    return out


def main():
    rows = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "results", "main", "*-seed*.json")))]
    out = summarise(rows)
    with integrity.open_new(os.path.join(ROOT, "results", "main-analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
