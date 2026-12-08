# scripts

- `run_main.py`: one sealed run, `--arm control|dim|joint --seed 11..15 --out <folder>` (sealed).
- `analyse_main.py`: primary endpoint over the 15 runs (sealed).
- `execute_main.py`: driver that ran the 15 sealed runs and the analysis with receipts (not sealed).
- `dev_baseline.py`: development baseline against Figure 3, not sealed and never run.

Run with `environment/.venv/bin/python` from the package folder.
