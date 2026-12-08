# Protocol

## Status at registration

UNRUN; locally frozen on 2026-12-05. The development baseline in BASELINE_FIDELITY.md had not run at the seal because the shared heavy lock was held by other jobs, so the design below was not adjusted by any development result.

## Question

In the Fashion-MNIST sparsity setting of Mathieu, Rainforth, Siddharth, Teh (ICML 2019, Section 6.3), does the alpha-weighted aggregate-posterior regulariser raise sparsity because it matches each latent coordinate's marginal to the spike and slab prior, or would a kernel on the full latent vector do the same?

## Hypothesis

At gamma 0.8, beta 1, alpha 100 and equal training, an inverse multiquadric MMD on the full 50-dimensional latent vector (arm `joint`) gives lower test-set Hoyer sparsity than the paper's dimension-wise MMD (arm `dim`), because a full-vector kernel at batch 500 is weakly sensitive to per-coordinate spike shape. Mechanism check: arm `joint` should also leave a higher dimension-wise MMD between test mean encodings and prior samples (`mmd_dim_test`) than arm `dim`. If the sparsity difference appears without the mechanism difference, the hypothesis is not supported even if the endpoint moves.

## Data

Fashion-MNIST (MIT), IDX files with sha256 in FEASIBILITY.md, resized to 32 by 32 by bilinear interpolation, clamped to [1e-6, 1 - 1e-6]. Training: all 60,000 training images. Evaluation: all 10,000 test images, mean encodings.

## Evaluation cohort

Rule fixed now: the 10,000 Fashion-MNIST test images, scored once per trained network; the independent unit is the trained network (one seed). Seeds 11, 12, 13, 14, 15 for every arm, 5 networks per arm. The development slice (training images 50,000 to 59,999) is reserved for the development baseline and is not used by the sealed runs except as training data.

## Methods

Code in `src/dd.py` (model, prior, dimension-wise MMD, Hoyer metric) and `src/joint.py` (joint MMD, extension arm). DCGAN-style encoder and decoder, latent dim 50, Laplace likelihood scale 0.1, sparse prior per dimension (1 - gamma) N(0, 1) + gamma N(0, 0.05^2) with gamma 0.8, beta 1, K = 1 sample, Adam lr 5e-4 with AMSGrad and default betas (as in the authors' code), batch 500, 1 epoch (120 steps), batch-mean objective. Arms:

- `control`: alpha 0
- `dim`: alpha 100, dimension-wise IMQ MMD, kernel C / (C + (a - b)^2) per coordinate, C = 2 s
- `joint`: alpha 100, IMQ MMD on full vectors, C / (C + ||a - b||^2), C = 2 x 50 x s

with s in {0.1, 0.2, 0.5, 1, 2, 5} for both. Command per run: `python scripts/run_main.py --arm <arm> --seed <seed>`; analysis: `python scripts/analyse_main.py`.

## Control

Arm `dim` is the paper's own method at the same alpha, steps, seeds and data, which is the strongest equally informed comparison for arm `joint`. Arm `control` (alpha 0) checks that the reduced-scale setup shows the paper's alpha gain at all.

## Primary endpoint

Paired difference in test-set normalised Hoyer sparsity, `joint` minus `dim`, over the 5 seeds. Numerical target for "joint lower": the upper end of the 95% interval below 0, with a mean difference of at least 0.03 in magnitude.

## Analysis plan

- Independent unit: trained network; pairs are matched by seed (same initial seed, same data order generator). No clustering beyond the pairing.
- Method: mean paired difference with a t interval, t(0.975, 4) = 2.776, as coded in `scripts/analyse_main.py`.
- Discriminating-power check (calculation, done before the seal): with 5 pairs the 95% half-width is 2.776 / sqrt(5) = 1.24 times the SD of the paired differences. A tie inside the margin of 0.03 can be declared only if that SD is under 0.024. The paper's alpha gain of about 0.19 (control against dim, read off Figure 3) is resolved if the SD is under about 0.15. The SD itself is not known here because the development baseline did not run before the seal; that is a stated risk, not an estimate.
- Minimum detectable effect: 1.24 x SD_diff at 5 pairs (two-sided 95% interval excluding zero); with the 0.03 target that needs SD_diff under 0.024.
- Discordant-pair floor: for a "joint lower" or "joint higher" verdict, at least 4 of 5 pairs must have the sign of the mean difference.
- Equivalence margin for a tie: plus or minus 0.03 sparsity, the whole 95% interval inside it.
- Inconclusive: any other case, including an interval that crosses zero and a margin edge, fewer than 5 complete pairs, or a sign floor not met.
- Seeds: 11 to 15; results reported per seed.

## Secondary measures

- Fidelity check: `dim` minus `control` sparsity (paper ordering says positive, about 0.19 at 80 epochs).
- `spike_share`: share of std-normalised test mean-encoding coordinates under 0.1 in absolute value.
- `mmd_dim_test`: dimension-wise MMD between 1,000 test mean encodings (fixed index set) and 1,000 prior samples (the mechanism check).
- Reconstruction log-likelihood of test images from mean encodings.
- Wall time per run.

## Costs

15 runs of about 105 s CPU each (measured step time 0.87 s at alpha 100 times 120 steps), about 27 minutes in total, run one at a time through `python3 -m prt heavy`. No GPU, no network, disk under 10 MB of results.

## Rerun tolerance

A clean rerun of any one (arm, seed) on this machine should reproduce test sparsity within 0.01 absolute; CPU thread scheduling makes bit-identical results unlikely. A rerun outside 0.01 is reported and the run is flagged.

## Failure handling

- A crashed or timed-out run keeps its progress log; it is rerun once into a new directory with an AMENDMENT-1.md naming the cause. A second failure leaves that pair missing and counts toward "inconclusive".
- If arm `control` is not below arm `dim` on the seed mean, the reduced setup does not show the paper's effect; the primary result is still reported but labelled as uninformative about the paper's mechanism.
- No change to arms, seeds, epochs or the analysis after the seal without an amendment.

## Validation scope

Validated: the metric, prior density and MMD forms by unit tests (`tests/test_core.py`), and the code paths against the authors' code by reading. Not validated: agreement with the paper's absolute numbers, which need 80 epochs and 8 seeds per point; the result speaks to 1 epoch of training only.

## Unrun

- Development baseline: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/dev_baseline.py --out ./results/dev-baseline`
- All 15 sealed runs: for each arm in control, dim, joint and seed in 11 to 15, `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_main.py --arm <arm> --seed <seed>`
- Analysis: `./environment/.venv/bin/python ./scripts/analyse_main.py`
- Novelty search for prior comparisons of joint and dimension-wise kernels under sparse priors.
