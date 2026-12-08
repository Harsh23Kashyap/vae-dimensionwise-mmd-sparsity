# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), references/signs.md, applied to 3 QA screenshots: desktop-home.png, tablet-text-200.png, phone-text-250.png.

## Audit

- Surfaces and color: no gradients, glows, glass or blobs. One accent (chalk #9c6054, accent ink #8a5045), used for the joint arm, the two primary buttons and link text. No sign found.
- Type: Didot headings at weight 400, sentence case, no tracked uppercase labels, figures in Menlo with tabular numbers. No sign found.
- Icons: none used; legend keys are flat dots matching the chart. No sign found.
- Spacing: 4px grid throughout. Sign found: the chart seed labels were small at phone width. Fixed by raising them from 14 to 15 units.
- Copy: no greeting, hype or exclamation marks; every number comes from claims.json. Sign found: the status line "Saved results loaded" sat at full ink weight above the headline like a banner. Fixed by setting it in the muted color at a smaller size. Hiding it visually was tried first and failed the QA narrow-column check, so it stays visible and quiet.
- Components: one chart with three series, muted guides, one highlight row. No sign found.
- Landing and hero: asymmetric split, one primary action ("Inspect one seed"). No sign found.
- Motion: only a user-started, finite seed walk; nothing on load. No sign found.
- Template look: the paper-and-chalk ground, Didot and the dashed seam come from the Fashion-MNIST workroom direction in UI-SPEC.md. Not a default template.

## Accuracy fix found in review

The chart's accessible label promised a table of every value below it; the inspector shows one seed at a time. The label and UI-SPEC.md now say what the page does.

## Enlarged text

Tablet at 200% and phone at 250% stack into one column with no horizontal overflow and no squeezed column (QA checks pass). At 250% the chart is small but the inspector table gives the same values as text.

## QA runs

First run: 36 of 38 (Lighthouse layout shift on mobile and desktop, and a "4.0" token flagged by the site gate). Second run after fixes: 38 of 38. Third run after the review fixes: 36 of 38 (the visually hidden status line); fourth run: 38 of 38. Earlier reports are in qa/history.
