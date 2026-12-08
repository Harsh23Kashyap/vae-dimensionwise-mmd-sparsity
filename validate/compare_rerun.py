"""Compare a clean rerun directory with results/main by the PROTOCOL.md rerun rule
(test sparsity within 0.01 absolute; config and step count exact). Writes results/rerun.json (no overwrite).
Usage: compare_rerun.py <rerun_dir> <command string>"""
import glob
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = {"test_sparsity": 0.01}
EXACT = ["arm", "seed", "steps", "gamma", "alpha", "reg"]
INFO = ["spike_share", "mmd_dim_test", "test_recon_lpx_mean_encoding"]


def main():
    rdir, command = sys.argv[1], sys.argv[2]
    out = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    differences, observed, compared = [], [], []
    files = sorted(glob.glob(os.path.join(rdir, "*-seed*.json")))
    for p in files:
        name = os.path.basename(p)
        new = json.load(open(p))
        old = json.load(open(os.path.join(PKG, "results", "main", name)))
        for k in EXACT:
            compared.append(f"{name}:{k}")
            if new[k] != old[k]:
                differences.append({"field": f"{name}:{k}", "original": old[k], "rerun": new[k], "rule": "exact"})
        for k, tol in TOL.items():
            compared.append(f"{name}:{k}")
            d = abs(new[k] - old[k])
            observed.append({"field": f"{name}:{k}", "original": old[k], "rerun": new[k], "abs_diff": d})
            if d > tol:
                differences.append({"field": f"{name}:{k}", "original": old[k], "rerun": new[k], "abs_diff": d,
                                    "rule": f"within {tol}"})
        for k in INFO:
            observed.append({"field": f"{name}:{k}", "original": old[k], "rerun": new[k], "abs_diff": abs(new[k] - old[k]),
                             "rule": "reported only, PROTOCOL.md sets no tolerance"})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, no new build); "
                          "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1; new output directory",
           "commands": [command], "rerun_dir": os.path.relpath(rdir, PKG),
           "scope": f"{len(files)} of 15 sealed runs rerun (seed 11 for arms control, dim, joint)",
           "compared": compared, "excluded_fields": ["seconds"], "tolerances": TOL,
           "matched": bool(files) and not differences, "differences": differences, "observed": observed}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_files": len(files), "differences": differences}, indent=1))
    for o in observed:
        print(o["field"], round(o["abs_diff"], 6))


if __name__ == "__main__":
    main()
