# validate

- `validate_main.py`: independent check of the 15 run files, receipts, progress logs, seal hashes and the primary endpoint, plus 7 corruption tests. Imports nothing from `src/` or `scripts/`. Writes `results/main-validation.json` and refuses to overwrite it.
- `rerun_clean.py <out> <seeds...>`: reruns the sealed runs for the given seeds into a new folder.
- `compare_rerun.py <out> "<command>"`: compares a rerun folder with `results/main/` and writes `results/rerun.json` (refuses to overwrite).

All use the Python standard library and run from the package folder.
