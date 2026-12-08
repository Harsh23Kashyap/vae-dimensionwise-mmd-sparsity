# website

Static site for this study: a seed inspector (seeds 11 to 15, three arms), a dot plot of test sparsity and a seed-card export.

- `npm ci`, then `npm run build` (writes `data.json` from `results/` through `build/project_data.py`, then `dist/`).
- `npm run check`: checks the data projection against its sources.
- `python3 tools/check_export.py <exported card>`: checks an exported seed card.
- `SITE_BASE` sets the base path at build time (default `./`).
- `npm run preview` serves `dist/` on 127.0.0.1.

Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`.
