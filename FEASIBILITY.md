# Feasibility

Checked 2026-12-05 on this laptop (Apple silicon, 14 cores, torch using 10 threads).

## Tools and versions

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv
- torch 2.7.1 (CPU), numpy 2.2.6, pytest 8.3.5; full pin set in `environment/uv.lock` (32 packages)
- No torchvision: images are read from the IDX files and resized with `torch.nn.functional.interpolate`

## Install commands used

```
cd environment
uv lock
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
```

## Pinned inputs

| Input | Source | sha256 |
|---|---|---|
| train-images-idx3-ubyte.gz | Fashion-MNIST, github.com/zalandoresearch/fashion-mnist (MIT), shared cache `cache/datasets/fashion-mnist` | 3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84 |
| t10k-images-idx3-ubyte.gz | same | 346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073 |
| environment/uv.lock | this package | a62ace5169bd134658c6c2a3569cc2d069499eb80a9c2bc326629b921a156378 |
| Reference code | github.com/iffsid/disentangling-disentanglement, GPL-3.0 | commit 3396d40f46c34dd928a1241f567a86276b0ff41b (read only, kept in private/) |

## Preflight results

- `pytest tests` : 8 of 8 passed in 0.88 s (Hoyer bounds, prior density integrates to 1 within 1e-3, both MMD forms separate matched from mismatched samples, objective finite for both regularisers, runner refuses to start without a seal and refuses to overwrite a result, analysis verdict rules).
- Step timing, 20 steps at batch 500, gamma 0.8, beta 1 (`results/timing/step-timing.txt`): 0.756 s per step at alpha 0, 0.868 s at alpha 100 with the dimension-wise MMD. Loading and resizing 60,000 images: 0.14 s.
- One epoch of 60,000 images is 120 steps, about 105 s at alpha 100. The paper's 80 epochs would be about 2.3 CPU hours per network.
- Joint-kernel step time not measured; it uses three 500 by 500 distance matrices instead of 500 by 500 by 50 tensors, so it is not expected to be slower, but that is unmeasured.

## Fit

The sealed design (3 arms by 5 seeds, 1 epoch each) is 15 runs of about 105 s, about 27 minutes of CPU, plus queue time on the shared heavy lock.
