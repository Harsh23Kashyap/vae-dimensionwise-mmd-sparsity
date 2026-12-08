# Environment

Fresh machine setup (macOS or Linux, CPU only):

1. Install uv (0.11.31 used here).
2. From this folder: `uv sync --frozen` (or `UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen`). This installs Python 3.12 and the 32 pinned packages from `uv.lock`.
3. Put the Fashion-MNIST IDX files (`train-images-idx3-ubyte.gz`, `t10k-images-idx3-ubyte.gz`) from https://github.com/zalandoresearch/fashion-mnist under `../../../cache/datasets/fashion-mnist/` relative to `src/`, and check their sha256 against FEASIBILITY.md.
4. Check: `.venv/bin/python -m pytest -q ../tests` should report 8 passed.

No network access, credentials or GPU are needed after step 3.
