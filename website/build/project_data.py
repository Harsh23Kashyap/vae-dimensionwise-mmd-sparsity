"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ARMS = ("control", "dim", "joint")


def seed_rows():
    diffs = json.load(open(os.path.join(PKG, "results", "main-analysis.json")))["diffs"]
    rows = []
    for i, seed in enumerate(range(11, 16)):
        row = {"seed": seed, "diff_joint_minus_dim": f"{diffs[i]:.4f}", "arms": {}}
        for arm in ARMS:
            rel = f"results/main/{arm}-seed{seed}.json"
            rec = json.load(open(os.path.join(PKG, rel)))
            row["arms"][arm] = {"sparsity": f"{rec['test_sparsity']:.4f}", "mmd_dim": f"{rec['mmd_dim_test']:.2f}",
                                "steps": rec["steps"], "source": rel, "source_sha256": sha256(os.path.join(PKG, rel))}
        rows.append(row)
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["seeds"] = seed_rows()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
