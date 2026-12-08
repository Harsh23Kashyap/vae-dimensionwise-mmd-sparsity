# Data and licenses

| Item | Source | License | How it is used |
|---|---|---|---|
| Fashion-MNIST (train and test IDX files) | https://github.com/zalandoresearch/fashion-mnist | MIT | Training and test data. Not shipped in this package; checked by sha256 (see `FEASIBILITY.md`). The site shows only summary numbers. |
| Paper, arXiv 1812.02833v3 | https://arxiv.org/abs/1812.02833 | arXiv distribution | Read for the method and Figure 3. Not redistributed here. |
| Authors' code, commit 3396d40 | https://github.com/iffsid/disentangling-disentanglement | GPL-3.0 | Read in a private folder to check our implementation. Not copied or shipped. |
| Python dependencies (torch 2.7.1, numpy 2.2.6, pytest 8.3.5 and others in `environment/uv.lock`) | PyPI | Each package's own license (torch and numpy BSD-3-Clause, pytest MIT) | Installed from the lock file, not vendored. |
| Site build tools (Vite, TypeScript) | npm | MIT, Apache-2.0 | Development dependencies only. |
| Our code and text | this package | MIT (`LICENSE`) | |

No personal data, no model weights and no credentials are used.
