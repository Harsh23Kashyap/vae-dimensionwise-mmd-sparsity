# Exposure ledger

Which data each step has looked at, so the sealed test-set result is not tuned on.

| Date | Step | Data touched | Outputs looked at |
|---|---|---|---|
| 2026-12-05 | Step timing | training images 0 to 19,999 (20 batches of 500, two runs) | wall time only |
| 2026-12-05 | Unit tests | random tensors only | pass or fail |
| 2026-12-05 | Development baseline (queued, see BASELINE_FIDELITY.md) | training images 0 to 49,999 for training, 50,000 to 59,999 for sparsity | none yet |

The Fashion-MNIST test set (10,000 images) has not been read by any step before the seal.
