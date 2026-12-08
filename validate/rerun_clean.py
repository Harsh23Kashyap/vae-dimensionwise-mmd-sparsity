"""Clean rerun driver: calls the sealed scripts/run_main.py as a subprocess (no import) with bytecode
and user site off, into a new directory. Usage: rerun_clean.py <out_dir> <seed> [<seed> ...]"""
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def main():
    out, seeds = sys.argv[1], [int(s) for s in sys.argv[2:]]
    os.makedirs(out, exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1"})
    log = os.path.join(out, "rerun-progress.jsonl")
    for seed in seeds:
        for arm in ("control", "dim", "joint"):
            cmd = [PY, "-B", os.path.join(PKG, "scripts", "run_main.py"), "--arm", arm, "--seed", str(seed), "--out", out]
            t = time.time()
            p = subprocess.run(cmd, env=env, cwd=PKG, capture_output=True, text=True)
            with open(log, "a") as f:
                f.write(json.dumps({"cmd": cmd, "returncode": p.returncode, "seconds": round(time.time() - t, 1),
                                    "stderr_tail": p.stderr[-500:]}) + "\n")
            if p.returncode != 0:
                sys.exit(p.returncode)


if __name__ == "__main__":
    main()
