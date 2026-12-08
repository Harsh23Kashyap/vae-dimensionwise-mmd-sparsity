"""Check a saved seed card against the published data.json. Exit 0 if it matches, 1 otherwise."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    card = json.load(open(path))
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if card.get("schema") != 1 or card.get("kind") != "seed card":
        problems.append("not a seed card")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the published data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    row = next((r for r in data["seeds"] if r["seed"] == card.get("seed")), None)
    if row is None:
        problems.append("seed not in the published data")
    elif card.get("arms") != row["arms"] or card.get("diff_joint_minus_dim") != row["diff_joint_minus_dim"]:
        problems.append("seed values differ from the published data")
    for p in problems:
        print("FAIL", p)
    print("seed card check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
