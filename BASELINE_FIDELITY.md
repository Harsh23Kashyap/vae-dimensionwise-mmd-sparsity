# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-05 before any baseline run. Verdict was added after the development run.

## Reported

Mathieu, Rainforth, Siddharth, Teh (ICML 2019, arXiv 1812.02833v3), Section 6.3 and Figure 3 (left panel, normalised Hoyer sparsity against alpha). The authors release code but no trained networks, logs or output files, so there is nothing to replay; the baseline is a small retraining.

Values read off the rendered figure (the paper prints no table), beta = 1, mean of 8 networks at 80 epochs:

- gamma = 0 (Gaussian prior), alpha = 0: about 0.23
- gamma = 0.8 (sparse prior), alpha = 0: about 0.36
- gamma = 0.8, alpha = 100: about 0.55

Reported ordering: gamma 0 alpha 0 < gamma 0.8 alpha 0 < gamma 0.8 alpha 100.

## Ours

- Own reimplementation in `src/dd.py`, checked line by line against the authors' code at commit 3396d40.
- Training: 1 epoch on the first 50,000 Fashion-MNIST training images (100 steps of batch 500) instead of 80 epochs on 60,000. This is about 1/96 of the paper's step count.
- Sparsity is computed on the development slice, training images 50,000 to 59,999 (10,000 images), not on the test set. The test set is kept for the sealed run.
- Seeds: 2 for the two gamma 0.8 cells, 1 for gamma 0. The paper uses 8.
- Following the code, not the text: spike standard deviation 0.05 (text: variance 0.05), Adam beta1 0.9 with AMSGrad (text: beta1 0.5). Learning rate 5e-4 as in the text.
- The objective is averaged over the batch rather than summed; with Adam this only changes the effective epsilon.
- Resizing 28 to 32 pixels uses bilinear interpolation in torch, not the PIL resize in torchvision.

## Tolerance

Stated before running. At 1/96 of the training steps the absolute values are not expected to match, so the tolerance is on the ordering and the size of the gap:

- Pass: the mean over seeds keeps the reported ordering (gamma 0 alpha 0 < gamma 0.8 alpha 0 < gamma 0.8 alpha 100), and the alpha gap (gamma 0.8, alpha 100 minus alpha 0) is at least 0.05, about a quarter of the reported gap of 0.19.
- Partial: the ordering holds but the alpha gap is under 0.05. The sealed design would then need more epochs.
- Fail: the alpha 100 cell is not above the alpha 0 cell for gamma 0.8. The sealed design would then be changed before the seal.

## Verdict

Not run. The development baseline was started on 2026-12-05 through `python3 -m prt heavy` but was still waiting behind other jobs on the shared heavy lock when this stage's time box ended, and it was stopped with the stage. No sparsity value has been measured, so there is no verdict on the ordering or the gap. The command is listed under Unrun in PROTOCOL.md; the tolerance above stands for when it runs.
