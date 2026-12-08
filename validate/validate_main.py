"""Independent validator for the sealed main runs.

Reads only raw outputs (results/main/*.json, progress logs, gzip receipts), results/freeze.json and
the rules in PROTOCOL.md. Imports nothing from src/ or scripts/.
Writes results/main-validation.json (refuses to overwrite).
"""
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = {"control": (0.8, 0.0, "dim"), "dim": (0.8, 100.0, "dim"), "joint": (0.8, 100.0, "joint")}
SEEDS = [11, 12, 13, 14, 15]
STEPS = 60000 // 500  # 1 epoch, batch 500, last partial batch dropped
T975_DF4 = 2.776
MARGIN = 0.03
TOL = 1e-9


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load():
    rows = {}
    for p in sorted(glob.glob(os.path.join(PKG, "results", "main", "*-seed*.json"))):
        rows[os.path.relpath(p, PKG)] = json.load(open(p))
    receipts = {}
    for p in sorted(glob.glob(os.path.join(PKG, "results", "main", "receipts", "*-seed*.json.gz"))):
        rec = json.loads(gzip.open(p).read())
        receipts[os.path.basename(p)[:-8]] = rec
    progress = {}
    for p in sorted(glob.glob(os.path.join(PKG, "results", "main", "*.progress.jsonl"))):
        progress[os.path.basename(p)[:-len(".progress.jsonl")]] = [json.loads(l) for l in open(p) if l.strip()]
    analysis = json.load(open(os.path.join(PKG, "results", "main-analysis.json")))
    return rows, receipts, progress, analysis


def endpoint(rows):
    by = {(r["arm"], r["seed"]): r["test_sparsity"] for r in rows.values()}
    diffs = [by[("joint", s)] - by[("dim", s)] for s in SEEDS]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    half = T975_DF4 * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    neg = sum(1 for d in diffs if d < 0)
    if -MARGIN < lo and hi < MARGIN:
        verdict = "tie"
    elif hi < 0 and abs(mean) >= MARGIN and neg >= 4:
        verdict = "joint lower"
    elif lo > 0 and abs(mean) >= MARGIN and n - neg >= 4:
        verdict = "joint higher"
    else:
        verdict = "inconclusive"
    return {"diffs": diffs, "mean_diff": mean, "sd_diff": sd, "ci95": [lo, hi], "negative_pairs": neg,
            "n_pairs": n, "verdict": verdict}


def run_checks(rows, receipts, progress, analysis):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = sorted((r["arm"], r["seed"]) for r in rows.values())
    want = sorted((a, s) for a in ARMS for s in SEEDS)
    add("membership: 3 arms x 5 seeds, no duplicates", keys == want, f"{len(keys)} rows, expected {len(want)}")
    if keys != want:
        return checks, None
    for rel, r in rows.items():
        stem = os.path.basename(rel)[:-5]
        add(f"{stem}: file name matches arm and seed", stem == f"{r['arm']}-seed{r['seed']}")
        g, a, reg = ARMS[r["arm"]]
        add(f"{stem}: config matches PROTOCOL arm", (r["gamma"], r["alpha"], r["reg"]) == (g, a, reg),
            f"{r['gamma']}, {r['alpha']}, {r['reg']}")
        add(f"{stem}: steps == {STEPS}", r["steps"] == STEPS, str(r["steps"]))
        add(f"{stem}: sparsity in [0, 1]", 0.0 <= r["test_sparsity"] <= 1.0, str(r["test_sparsity"]))
        add(f"{stem}: spike_share in [0, 1]", 0.0 <= r["spike_share"] <= 1.0)
        rc = receipts.get(stem)
        ok = False
        if rc:
            out = json.loads(rc["stdout"].strip().splitlines()[-1])
            ok = rc["returncode"] == 0 and out == r and rc["cmd"][-4:] == ["--arm", r["arm"], "--seed", str(r["seed"])]
        add(f"{stem}: identical to receipt stdout, exit 0, command matches", ok)
        pr = progress.get(stem, [])
        add(f"{stem}: progress log steps 20..120", [p["step"] for p in pr] == list(range(20, STEPS + 1, 20)))
        if r["alpha"] == 0.0:
            add(f"{stem}: alpha 0 progress reg term is zero", all(p["reg"] == 0.0 for p in pr) if pr else False)

    ep = endpoint(rows)
    add("primary: stored diffs equal recomputed per seed order",
        len(analysis.get("diffs", [])) == 5 and all(abs(a - b) < TOL for a, b in zip(analysis["diffs"], ep["diffs"])))
    for k in ("mean_diff", "sd_diff"):
        add(f"primary: stored {k} equals recomputed", abs(analysis.get(k, float("nan")) - ep[k]) < TOL,
            f"{analysis.get(k)} vs {ep[k]}")
    add("primary: stored ci95 equals recomputed",
        all(abs(a - b) < TOL for a, b in zip(analysis.get("ci95", [9, 9]), ep["ci95"])))
    add("primary: n_pairs == 5", analysis.get("n_pairs") == 5 == ep["n_pairs"])
    add("primary: discordant pairs count", analysis.get("discordant_pairs") == ep["n_pairs"] - ep["negative_pairs"])
    add("primary: verdict with magnitude 0.03 and sign floor 4 of 5 equals stored verdict",
        analysis.get("verdict") == ep["verdict"], f"recomputed {ep['verdict']}, stored {analysis.get('verdict')}")
    by = {(r["arm"], r["seed"]): r for r in rows.values()}
    mech = all(by[("joint", s)]["mmd_dim_test"] > by[("dim", s)]["mmd_dim_test"] for s in SEEDS)
    add("mechanism: mmd_dim_test joint > dim for every seed", mech)
    return checks, ep


def all_ok(checks):
    return checks and all(c["ok"] for c in checks)


def corruptions(rows, receipts, progress, analysis):
    tests = []

    def attempt(name, r2, a2):
        try:
            c, _ = run_checks(r2, receipts, progress, a2)
            rejected = not all_ok(c)
        except Exception as e:  # a crash on corrupted input also counts as rejection
            rejected = True
        tests.append({"name": name, "rejected": rejected})

    a = copy.deepcopy(analysis)
    a["diffs"] = list(reversed(a["diffs"]))
    attempt("reorder stored per-seed diffs", rows, a)

    r = copy.deepcopy(rows)
    r["results/main/joint-seed13.json"]["test_sparsity"] += 0.01
    attempt("change one score (joint seed 13 +0.01)", r, analysis)

    a = copy.deepcopy(analysis)
    a["mean_diff"] -= 0.005
    attempt("change stored mean difference", rows, a)

    r = copy.deepcopy(rows)
    del r["results/main/dim-seed15.json"]
    attempt("membership: drop dim seed 15", r, analysis)

    r = copy.deepcopy(rows)
    r["results/main/dim-seed15.json"]["seed"] = 14
    attempt("membership: duplicate seed 14 in dim", r, analysis)

    r = copy.deepcopy(rows)
    x, y = r["results/main/dim-seed12.json"], r["results/main/joint-seed12.json"]
    x["arm"], y["arm"] = "joint", "dim"
    x["reg"], y["reg"] = "joint", "dim"
    attempt("label flip: swap arm labels dim and joint at seed 12", r, analysis)

    a = copy.deepcopy(analysis)
    a["verdict"] = "tie"
    attempt("flip stored verdict to tie", rows, a)
    return tests


def main():
    out = os.path.join(PKG, "results", "main-validation.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    rows, receipts, progress, analysis = load()
    checks, ep = run_checks(rows, receipts, progress, analysis)
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    files = seal.get("files", {})
    for rel, h in files.items():
        checks.append({"name": f"seal hash {rel}", "ok": sha(os.path.join(PKG, rel)) == h, "detail": ""})
    inputs = {rel: sha(os.path.join(PKG, rel)) for rel in rows}
    inputs["results/main-analysis.json"] = sha(os.path.join(PKG, "results", "main-analysis.json"))
    tests = corruptions(rows, receipts, progress, analysis)
    rec = {"validator": "validate/validate_main.py", "inputs": inputs,
           "passed": bool(all_ok(checks) and all(t["rejected"] for t in tests)),
           "n_checks": len(checks), "n_checks_ok": sum(c["ok"] for c in checks),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": ep["mean_diff"] if ep else None, **(ep or {})}}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("passed", "n_checks", "n_checks_ok")}),
          [t for t in tests if not t["rejected"]], [c["name"] for c in checks if not c["ok"]])


if __name__ == "__main__":
    main()
