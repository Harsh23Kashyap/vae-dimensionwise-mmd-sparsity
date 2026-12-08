# Claims

Every sentence and number intended for the site or the email, with its evidence. Machine-readable copy: claims.json.

## C1 (primary, sign count)

On the 10,000 Fashion-MNIST test images, the full-vector kernel (joint) gave lower Hoyer sparsity than the paper's dimension-wise kernel (dim) in 5 of 5 seed pairs.

Evidence: `results/main-analysis.json#/diffs`, `results/main-analysis.json#/n_pairs`, `results/main-analysis.json#/discordant_pairs`

Display values: 10,000, 5, 5

## C2 (primary endpoint)

Mean paired difference, joint minus dim: -0.0557 (SD 0.0167, 95% interval -0.0765 to -0.0349).

Evidence: `results/main-analysis.json#/mean_diff`, `results/main-analysis.json#/sd_diff`, `results/main-analysis.json#/ci95`

Display values: -0.0557, 0.0167, 95%, -0.0765, -0.0349

## C3 (primary verdict)

The sealed target (interval upper end below 0, magnitude at least 0.03, at least 4 of 5 pairs with that sign) was met, so the verdict is joint lower.

Evidence: `results/main-analysis.json#/verdict`, `results/main-analysis.json#/margin`, `PROTOCOL.md`, `results/main-validation.json#/recomputed`

Display values: 0, 0.03, 4, 5

## C4 (arm means)

Seed means over 5 networks per arm: dim 0.3365, joint 0.2808, control (alpha 0) 0.2841.

Evidence: `results/main/dim-seed11.json#/test_sparsity`, `results/main/dim-seed12.json#/test_sparsity`, `results/main/dim-seed13.json#/test_sparsity`, `results/main/dim-seed14.json#/test_sparsity`, `results/main/dim-seed15.json#/test_sparsity`, `results/main/joint-seed11.json#/test_sparsity`, `results/main/joint-seed12.json#/test_sparsity`, `results/main/joint-seed13.json#/test_sparsity`, `results/main/joint-seed14.json#/test_sparsity`, `results/main/joint-seed15.json#/test_sparsity`, `results/main/control-seed11.json#/test_sparsity`, `results/main/control-seed12.json#/test_sparsity`, `results/main/control-seed13.json#/test_sparsity`, `results/main/control-seed14.json#/test_sparsity`, `results/main/control-seed15.json#/test_sparsity`

Display values: 5, 0.3365, 0.2808, 0, 0.2841

## C5 (control comparison)

The dimension-wise kernel raised sparsity by 0.052 over the alpha 0 control, the direction the paper reports; the full-vector kernel stayed close to the control.

Evidence: `results/main/dim-seed11.json#/test_sparsity`, `results/main/dim-seed12.json#/test_sparsity`, `results/main/dim-seed13.json#/test_sparsity`, `results/main/dim-seed14.json#/test_sparsity`, `results/main/dim-seed15.json#/test_sparsity`, `results/main/control-seed11.json#/test_sparsity`, `results/main/control-seed12.json#/test_sparsity`, `results/main/control-seed13.json#/test_sparsity`, `results/main/control-seed14.json#/test_sparsity`, `results/main/control-seed15.json#/test_sparsity`

Display values: 0.052, 0

## C6 (mechanism)

Mechanism check held at 5 of 5 seeds: dimension-wise MMD to the prior was 9.47 to 10.33 for joint against 1.26 to 1.61 for dim (control 24.06 to 26.07).

Evidence: `results/main/joint-seed11.json#/mmd_dim_test`, `results/main/joint-seed12.json#/mmd_dim_test`, `results/main/joint-seed13.json#/mmd_dim_test`, `results/main/joint-seed14.json#/mmd_dim_test`, `results/main/joint-seed15.json#/mmd_dim_test`, `results/main/dim-seed11.json#/mmd_dim_test`, `results/main/dim-seed12.json#/mmd_dim_test`, `results/main/dim-seed13.json#/mmd_dim_test`, `results/main/dim-seed14.json#/mmd_dim_test`, `results/main/dim-seed15.json#/mmd_dim_test`, `results/main/control-seed11.json#/mmd_dim_test`, `results/main/control-seed12.json#/mmd_dim_test`, `results/main/control-seed13.json#/mmd_dim_test`, `results/main/control-seed14.json#/mmd_dim_test`, `results/main/control-seed15.json#/mmd_dim_test`

Display values: 5, 9.47, 10.33, 1.26, 1.61, 24.06, 26.07

## C7 (validation)

An independent validation script passed 127 of 127 checks and rejected 7 of 7 corrupted inputs.

Evidence: `results/main-validation.json#/n_checks_ok`, `results/main-validation.json#/n_checks`, `results/main-validation.json#/corruption_tests`

Display values: 127, 127, 7, 7

## C8 (rerun)

A clean rerun of 3 of 15 sealed runs reproduced test sparsity exactly (difference 0.0 against a tolerance of 0.01).

Evidence: `results/rerun.json#/matched`, `results/rerun.json#/scope`, `results/rerun.json#/tolerances`

Display values: 3, 15, 0.0, 0.01

## C9 (limit, setup)

Training was 1 epoch (120 steps of batch 500) against the paper's 80 epochs, with 5 networks per arm against the paper's 8.

Evidence: `PROTOCOL.md`, `results/main/dim-seed11.json#/steps`, `BASELINE_FIDELITY.md`

Display values: 1, 120, 500, 80, 5, 8

## C10 (limit, fidelity)

Our alpha gain of 0.052 is smaller than the paper's about 0.19 read off Figure 3; the ordering matches, so this is a difference in setup.

Evidence: `BASELINE_FIDELITY.md`, `results/main/dim-seed11.json#/test_sparsity`, `results/main/dim-seed12.json#/test_sparsity`, `results/main/dim-seed13.json#/test_sparsity`, `results/main/dim-seed14.json#/test_sparsity`, `results/main/dim-seed15.json#/test_sparsity`, `results/main/control-seed11.json#/test_sparsity`, `results/main/control-seed12.json#/test_sparsity`, `results/main/control-seed13.json#/test_sparsity`, `results/main/control-seed14.json#/test_sparsity`, `results/main/control-seed15.json#/test_sparsity`

Display values: 0.052, 0.19, 3

## C11 (what failed)

The development baseline against the paper's Figure 3 did not run, so there is no fidelity verdict.

Evidence: `BASELINE_FIDELITY.md`

Display values: 3

## C12 (setup)

Setting: gamma 0.8, beta 1, alpha 100, latent dimension 50.

Evidence: `PROTOCOL.md`, `results/main/dim-seed11.json#/alpha`, `results/main/dim-seed11.json#/gamma`

Display values: 0.8, 1, 100, 50

## C13 (per-seed sparsity)

Test Hoyer sparsity per seed (11 to 15): control 0.2946, 0.2852, 0.2885, 0.2689, 0.2833; dim 0.3324, 0.3394, 0.3420, 0.3479, 0.3208; joint 0.2911, 0.2862, 0.2750, 0.2699, 0.2818.

Evidence: `results/main/control-seed11.json#/test_sparsity`, `results/main/control-seed12.json#/test_sparsity`, `results/main/control-seed13.json#/test_sparsity`, and the other 12 per-seed files

Display values: 11, 15, 0.2946, 0.2852, 0.2885, 0.2689, 0.2833, 0.3324, 0.3394, 0.3420, 0.3479, 0.3208, 0.2911, 0.2862, 0.2750, 0.2699, 0.2818

## C14 (per-seed mechanism)

Dimension-wise MMD to the prior on test mean encodings per seed (11 to 15): control 24.96, 24.68, 24.55, 26.07, 24.06; dim 1.61, 1.42, 1.28, 1.26, 1.47; joint 9.47, 10.33, 10.07, 10.00, 9.54.

Evidence: `results/main/control-seed11.json#/mmd_dim_test`, `results/main/control-seed12.json#/mmd_dim_test`, `results/main/control-seed13.json#/mmd_dim_test`, and the other 12 per-seed files

Display values: 11, 15, 24.96, 24.68, 24.55, 26.07, 24.06, 1.61, 1.42, 1.28, 1.26, 1.47, 9.47, 10.33, 10.07, 10.00, 9.54

## C15 (per-seed primary)

Paired differences, joint minus dim, for seeds 11 to 15: -0.0413, -0.0532, -0.0670, -0.0781, -0.0390.

Evidence: `results/main-analysis.json#/diffs`

Display values: 11, 15, -0.0413, -0.0532, -0.0670, -0.0781, -0.0390
