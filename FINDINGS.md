# Findings

Paper: Mathieu, Rainforth, Siddharth, Teh, Disentangling Disentanglement in Variational Autoencoders (ICML 2019, arXiv 1812.02833v3), Section 6.3, Fashion-MNIST sparsity.

Question: at gamma 0.8, beta 1, alpha 100, does the sparsity gain come from matching each latent coordinate to the spike and slab prior (the paper's dimension-wise MMD, arm `dim`), or would a kernel on the full 50-dimensional latent vector (arm `joint`) do the same?

## Primary result

On the 10,000 Fashion-MNIST test images, arm `joint` gave lower normalised Hoyer sparsity than arm `dim` in 5 of 5 seed pairs. The mean paired difference (joint minus dim) was -0.0557, SD 0.0167, 95% interval -0.0765 to -0.0349. The sealed target for "joint lower" was an interval upper end below 0, a mean difference of at least 0.03 in magnitude, and at least 4 of 5 pairs with that sign. All three were met, so the sealed verdict is "joint lower".

Seed means over 5 networks per arm: `dim` 0.3365, `joint` 0.2808.

## Control beside it

Arm `control` (alpha 0, same steps, seeds and data) had a seed mean of 0.2841. So `dim` was 0.052 above `control`, the direction the paper reports, while `joint` (0.2808) was close to `control`. At this training length the full-vector kernel removed almost all of the sparsity gain that the dimension-wise kernel gave.

## Mechanism check

The hypothesis also required that `joint` leave a higher dimension-wise MMD between test mean encodings and prior samples (`mmd_dim_test`) than `dim`. It did at 5 of 5 seeds: `joint` ranged 9.47 to 10.33, `dim` 1.26 to 1.61. For reference, `control` ranged 24.06 to 26.07.

## Checks on the numbers

- Independent validation script (imports nothing from the study code): 127 of 127 checks pass, including the recomputed primary endpoint; 7 of 7 corruption tests were rejected.
- Clean rerun of 3 of 15 sealed runs (seed 11, all three arms): test sparsity identical, difference 0.0 on 3 of 3 against a tolerance of 0.01.

## What failed or did not run

- The development baseline in BASELINE_FIDELITY.md never ran. It waited behind other jobs on the shared compute lock and was stopped at the end of its time box. So there is no fidelity verdict against the paper's Figure 3 values, and the sealed design was not tuned by any development result.
- The analysis script as sealed did not code the 0.03 magnitude rule or the 4 of 5 sign floor. Both were checked by hand at the run and then coded in the independent validation script, which agrees.

## Limits

- Training was 1 epoch (120 steps of batch 500) against the paper's 80 epochs, and 5 networks per arm against the paper's 8. Absolute sparsity is far below the paper's values read off Figure 3 (about 0.36 at alpha 0 and about 0.55 at alpha 100). Our alpha gain of 0.052 is smaller than the paper's about 0.19. This is a difference in setup, not a contradiction: the ordering matches.
- The result is about this short training length only. Whether `joint` catches up with `dim` after longer training is not tested.
- One kernel family (inverse multiquadric), one bandwidth set (s in 0.1, 0.2, 0.5, 1, 2, 5), one batch size (500) and one alpha (100). The full-vector kernel's scale constant (C = 2 x 50 x s) is our choice; another scaling could change the gap.
- Following the authors' code rather than the paper text in two places: spike standard deviation 0.05 (text: variance 0.05) and Adam beta1 0.9 with AMSGrad (text: beta1 0.5).
- No novelty search was done, so we do not claim that the comparison is new.

## Unrun

- Development baseline: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/dev_baseline.py --out ./results/dev-baseline`
- Rerun of the other 12 sealed runs (seeds 12 to 15): `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/python3 -B ./validate/rerun_clean.py ./results/rerun-2 12 13 14 15`
- Longer training (for example the paper's 80 epochs) and more seeds: not scheduled.
