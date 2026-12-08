"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    shown = {v for cl in claims.values() for v in cl["display_values"]}
    diffs = json.load(open(os.path.join(PKG, "results", "main-analysis.json")))["diffs"]
    if [r["seed"] for r in data["seeds"]] != list(range(11, 16)):
        problems.append("seed list differs from 11 to 15")
    for i, row in enumerate(data["seeds"]):
        if row["diff_joint_minus_dim"] != f"{diffs[i]:.4f}" or row["diff_joint_minus_dim"] not in shown:
            problems.append(f"seed {row['seed']} difference differs from results or claims")
        for arm, a in row["arms"].items():
            rec = json.load(open(os.path.join(PKG, a["source"])))
            if a["sparsity"] != f"{rec['test_sparsity']:.4f}" or a["mmd_dim"] != f"{rec['mmd_dim_test']:.2f}" or a["steps"] != rec["steps"]:
                problems.append(f"seed {row['seed']} {arm} differs from {a['source']}")
            if a["sparsity"] not in shown or a["mmd_dim"] not in shown:
                problems.append(f"seed {row['seed']} {arm} value not in claims.json display_values")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
