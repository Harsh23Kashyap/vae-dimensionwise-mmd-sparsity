"""Sealed evaluation runner. One call trains one (arm, seed) and writes one result file that must not exist yet."""
import argparse
import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(ROOT, "..", "..", "toolkit")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, TOOLKIT)
import dd  # noqa: E402
import joint  # noqa: E402
from prt import integrity  # noqa: E402

ARMS = {
    "control": {"gamma": 0.8, "alpha": 0.0, "reg": "dim"},
    "dim": {"gamma": 0.8, "alpha": 100.0, "reg": "dim"},
    "joint": {"gamma": 0.8, "alpha": 100.0, "reg": "joint"},
}
SEEDS = (11, 12, 13, 14, 15)
EPOCHS = 1
BATCH = 500
LR = 5e-4
BETA = 1.0


def check_seal(pkg=ROOT):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + ", ".join(changed))


def run(arm, seed, out_dir):
    out_path = os.path.join(out_dir, f"{arm}-seed{seed}.json")
    if os.path.exists(out_path):
        raise SystemExit(f"refusing to overwrite {out_path}")
    cfg = ARMS[arm]
    torch.manual_seed(seed)
    x_train, x_test = dd.load_images("train"), dd.load_images("test")
    model = joint.VAEReg(cfg["gamma"], cfg["reg"])
    opt = torch.optim.Adam(model.parameters(), lr=LR, amsgrad=True)
    t = time.time()
    progress = os.path.join(out_dir, f"{arm}-seed{seed}.progress.jsonl")
    step = 0
    for _ in range(EPOCHS):
        perm = torch.randperm(x_train.size(0))
        for i in range(0, x_train.size(0) - BATCH + 1, BATCH):
            obj, lpx, kl, reg = model.objective(x_train[perm[i:i + BATCH]], BETA, cfg["alpha"])
            opt.zero_grad()
            (-obj).backward()
            opt.step()
            step += 1
            if step % 20 == 0:
                integrity.append_progress(progress, {"step": step, "obj": float(obj), "lpx": float(lpx),
                                                     "kl": float(kl), "reg": float(reg)})
    model.eval()
    z = model.encode_mean(x_test)
    torch.manual_seed(0)
    idx = torch.randperm(z.size(0))[:1000]
    prior = dd.sample_sparse(1000, z.size(1), cfg["gamma"])
    with torch.no_grad():
        test_lpx = float(torch.cat([
            torch.distributions.Laplace(model.dec(z[i:i + 1000]), 0.1).log_prob(x_test[i:i + 1000]).flatten(1).sum(-1)
            for i in range(0, z.size(0), 1000)]).mean())
        mmd_dim_test = float(dd.mmd_dim(prior, z[idx]))
    record = {"arm": arm, "seed": seed, "steps": step, "seconds": round(time.time() - t, 1),
              "test_sparsity": dd.hoyer_sparsity(z), "spike_share": joint.spike_share(z),
              "mmd_dim_test": mmd_dim_test, "test_recon_lpx_mean_encoding": test_lpx, **cfg}
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record), flush=True)
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=sorted(ARMS), required=True)
    ap.add_argument("--seed", type=int, choices=SEEDS, required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "main"))
    args = ap.parse_args()
    check_seal()
    os.makedirs(args.out, exist_ok=True)
    run(args.arm, args.seed, args.out)


if __name__ == "__main__":
    main()
