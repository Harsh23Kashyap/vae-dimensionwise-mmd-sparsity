# UI spec

## Audience and job

A reader in representation learning, or the paper's authors, who has two minutes. Job: see the question, what the paper showed, what we ran at short training, and check one seed's numbers for themselves, then take away a seed card that a bundled checker accepts.

## Direction

- Product: a one-page account of a short Fashion-MNIST sparsity study on the paper's aggregate-posterior regulariser, with a seed inspector.
- Character: exact, unhurried, a little tactile.
- World: the cutting table of a garment workroom, because the data is Fashion-MNIST clothing. Pattern paper, pencil ink, tailor's chalk, seams.
- Moments: one. The stitched seed chart: 5 seeds, 3 dots each (control, dim, joint), with a dashed seam joining dim and joint for the same seed.
- Signature: the dashed seam. It joins each seed's dim and joint dots in the chart, marks section rules and frames the seed card.

## Type pairing

Didot for headings (fashion plate, high contrast; used only at 1.5rem and above), Avenir Next for text, Menlo for every figure so columns of numbers align. All are macOS system fonts with serif, sans and monospace fallbacks; nothing is downloaded.

## Palette with contrast

Declared in palette.json, checked by `prt contrast`, all pairs pass. Light: pattern-paper background #f6f2ea, raised #fffcf6, ink #2a2521 (14.3 on bg), muted #5e554d, accent chalk #9c6054 for dots and rules (UI pairs), accent ink #8a5045 for accent text and the primary button. Dark: #1c1917 background, ink #ece6dc, accent #e0a597. Series: control in warm grey, dim in ink, joint in accent. One accent, used for the extension arm and the primary action only.

## Spacing

4px grid. Section gap 48, group gap 16, inside a group 8. Page edge 24 phone, 32 wider. Content column max 68rem.

## Layout archetype

Cutting-table split: the first screen puts the question and the paper's finding on the left and the stitched chart with our primary result on the right; below 56rem it stacks. Then one application view (seed inspector), then disclosures for the paper, our extension, reproduction, methods and limits, evidence, sources and licenses.

## Signature visualisation

SVG dot chart drawn from data.json: x axis test Hoyer sparsity, one row per seed (11 to 15), three marks per row, dashed seam between dim and joint. The selected seed's row is highlighted and matches the inspector. The seed inspector table below it gives the selected seed's exact values as text, for screen readers and enlarged text.

## Control states

Seed buttons are a radio group (aria-pressed buttons, 44px). States: rest (hairline border), hover (raised surface), focus (3px outline), selected (ink fill). Export button: accent ink fill. Loading: status line with aria-busy. Error: plain sentence plus Retry.

## Motion

One user-started "Step through seeds" control that walks seeds 11 to 15 once at 900 ms each and stops; Pause stops it; a hidden tab pauses it; under reduced motion the button is hidden and all seeds are shown at once. No load animation.

## Copy tone

Plain and specific. Every number carries its denominator and comes from claims.json. The differing magnitude against the paper (0.052 against about 0.19) sits in the reproduction section, framed as a setup difference (1 epoch against 80). No model-generated or scraped text is shown, so no redaction is needed; the site says so in the evidence section.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0): the one-bright-element rule decided that only the chart carries colour.
2. The paper's Figure 3 (arXiv 1812.02833): sparsity on the x axis per regulariser setting, so our chart keeps sparsity as the shared axis.
3. Cleveland-style dot plots: decided dots on a shared axis over bars, since differences of 0.04 to 0.08 vanish in bar lengths.
4. Tailor's pattern sheets: the dashed seam line and the warm paper ground.
