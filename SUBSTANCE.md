# Substance

## What an expert learns

At 1 epoch on Fashion-MNIST with gamma 0.8 and alpha 100, swapping the paper's dimension-wise IMQ MMD for one on the full 50-dimensional latent vector lowered test Hoyer sparsity by 0.0557 on average (5 of 5 seed pairs, 95% interval -0.0765 to -0.0349), close to the alpha 0 control. This is evidence that the per-coordinate kernel is what does the work in this setup.

## Strongest objection

The training was 1 epoch against the paper's 80, and the development baseline that would have checked our setup against Figure 3 never ran. The full-vector kernel may just converge more slowly and catch up later. Its scale constant (C = 2 x 50 x s) is also our choice, and a different scaling could narrow the gap. The result supports "per-coordinate matching acts faster at batch 500". It does not show that a full-vector kernel cannot induce sparsity.

## Auditor verdict

Accept. The primary result holds on 5 of 5 seed pairs with a matched alpha 0 control, a 127 of 127 independent validation and a bit-identical rerun of 3 of 15 runs. The audit stage (2026-12-06) kept the strongest objection above as the main limit: it rests on 1 epoch of training, and the development baseline against Figure 3 never ran, so the package is an execution kit and does not yet test reproduction fidelity.
