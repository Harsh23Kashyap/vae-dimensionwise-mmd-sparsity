# Dimension-wise MMD and latent sparsity: a short Fashion-MNIST check

An independent study of Disentangling Disentanglement in Variational Autoencoders (Mathieu, Rainforth, Siddharth, Teh, ICML 2019, arXiv 1812.02833v3), Section 6.3: a VAE with a sparse prior and an aggregate-posterior MMD term gains latent sparsity on Fashion-MNIST.

## Question

At gamma 0.8, beta 1 and alpha 100, does the sparsity gain need the paper's dimension-wise MMD (arm `dim`), which matches each latent coordinate to the prior, or does an IMQ kernel on the full 50-dimensional latent vector (arm `joint`) give the same gain?

## Finding

On the 10,000 Fashion-MNIST test images, `joint` gave lower normalised Hoyer sparsity than `dim` in 5 of 5 seed pairs. Mean paired difference (joint minus dim): -0.0557, SD 0.0167, 95% interval -0.0765 to -0.0349. The sealed rule for "joint lower" (upper end below 0, magnitude at least 0.03, at least 4 of 5 pairs) was met.

Control beside it: seed means over 5 networks per arm were `control` (alpha 0) 0.2841, `dim` 0.3365, `joint` 0.2808. So `dim` sat 0.052 above `control`, the direction the paper reports, and `joint` stayed close to `control`. The mechanism check held at 5 of 5 seeds: `joint` left a higher dimension-wise MMD (9.47 to 10.33) than `dim` (1.26 to 1.61).

Main limit: 1 epoch of training (120 steps of batch 500) against the paper's 80 epochs, so the full-vector kernel may only be slower to act. See Limits.

## What was reproduced, extended and built

- Reproduced (reduced scale): the ordering of `dim` above `control`. Absolute values are far below the paper's Figure 3 values (about 0.36 at alpha 0 and about 0.55 at alpha 100, read off the plot). The development baseline against Figure 3 did not run.
- Extended and measured: the `joint` arm, 15 sealed runs (3 arms by seeds 11 to 15), analysis plan sealed before the runs in `PROTOCOL.md` and `results/freeze.json`.
- Application: a static site (`website/`) with a seed inspector for seeds 11 to 15, a dot plot of test sparsity and an export of a seed card.

## Install and run

All commands run from this folder.

1. Environment: `cd environment && uv sync --frozen` (Python 3.12, pins in `environment/uv.lock`). Place the Fashion-MNIST IDX files as described in `environment/README.md`.
2. Tests: `environment/.venv/bin/python -m pytest -q tests` (8 passed here).
3. Validator on saved outputs: `python3 -B validate/validate_main.py`. It refuses to overwrite `results/main-validation.json`, so run it in a copy of the folder with that file removed. Expected: 127 of 127 checks and 7 of 7 corruption tests rejected.
4. One sealed run: `environment/.venv/bin/python scripts/run_main.py --arm dim --seed 11 --out <new folder>` (about 2 minutes on a laptop CPU).
5. Clean rerun: `python3 -B validate/rerun_clean.py <new folder> 11`, then `python3 -B validate/compare_rerun.py <new folder> "<command used>"`.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (serves on 127.0.0.1).

## Evidence labels

- Sealed runs: `actual local execution`, `locally frozen`.
- Validation: `separately implemented local validation` (127 of 127).
- Rerun: `clean rerun`, 3 of 15 runs (seed 11), test sparsity difference 0.0 on 3 of 3.
- Development baseline, rerun of seeds 12 to 15, longer training: `unrun`.
- Site: `locally QA checked`, `awaiting deployment`.

## Limits

- 1 epoch against 80, and 5 networks per arm against the paper's 8.
- One kernel family (inverse multiquadric), one bandwidth set, one batch size (500), one alpha (100). The full-vector kernel's scale constant (C = 2 x 50 x s) is our choice.
- Spike standard deviation 0.05 and Adam beta1 0.9 with AMSGrad follow the authors' code, not the paper text.
- No novelty search was done, so the comparison is not claimed to be new.

## Licenses and credits

Our code is MIT (`LICENSE`). Fashion-MNIST is MIT (Zalando Research). The authors' code is GPL-3.0; it was read, not copied, and `src/` is a separate implementation. Details in `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of Disentangling Disentanglement in Variational Autoencoders; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
