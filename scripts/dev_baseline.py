"""Development-slice baseline: train each cell for a fixed number of steps, report Hoyer sparsity on images 50,000 to 59,999."""
import argparse
import json
import os
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import dd  # noqa: E402


def train_cell(x_train, gamma, alpha, seed, epochs, beta=1.0, batch=500, lr=5e-4, log=None):
    torch.manual_seed(seed)
    model = dd.VAE(gamma)
    opt = torch.optim.Adam(model.parameters(), lr=lr, amsgrad=True)
    n = x_train.size(0)
    step = 0
    for _ in range(epochs):
        perm = torch.randperm(n)
        for i in range(0, n - batch + 1, batch):
            obj, lpx, kl, reg = model.objective(x_train[perm[i:i + batch]], beta, alpha)
            opt.zero_grad()
            (-obj).backward()
            opt.step()
            step += 1
            if log is not None and step % 20 == 0:
                log.write(json.dumps({"gamma": gamma, "alpha": alpha, "seed": seed, "step": step,
                                      "obj": float(obj), "lpx": float(lpx), "kl": float(kl), "reg": float(reg)}) + "\n")
                log.flush()
    model.eval()
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=1)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=False)
    x = dd.load_images("train")
    x_train, x_dev = x[:50000], x[50000:]
    cells = [(0.0, 0.0, 0), (0.8, 0.0, 0), (0.8, 100.0, 0), (0.8, 0.0, 1), (0.8, 100.0, 1)]
    rows = []
    with open(os.path.join(args.out, "progress.jsonl"), "x") as log:
        for gamma, alpha, seed in cells:
            t = time.time()
            model = train_cell(x_train, gamma, alpha, seed, args.epochs, log=log)
            z = model.encode_mean(x_dev)
            rows.append({"gamma": gamma, "alpha": alpha, "seed": seed, "epochs": args.epochs,
                         "dev_sparsity": dd.hoyer_sparsity(z), "seconds": round(time.time() - t, 1)})
            print(json.dumps(rows[-1]), flush=True)
    with open(os.path.join(args.out, "dev_baseline.json"), "x") as f:
        json.dump({"slice": "train images 50000-59999", "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main()
