# src

- `dd.py`: VAE, spike and slab prior, dimension-wise IMQ MMD and the normalised Hoyer sparsity metric, written from the paper and checked against the authors' code at commit 3396d40.
- `joint.py`: the full-vector IMQ MMD used by arm `joint`.

Both files are sealed in `results/freeze.json`. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
