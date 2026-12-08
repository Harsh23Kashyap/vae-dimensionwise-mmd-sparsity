# Ideas

## Candidates

1. Joint kernel against dimension-wise kernel. Replace the dimension-wise inverse multiquadric MMD with an inverse multiquadric MMD on the whole 50-dimensional latent vector (a characteristic kernel, so a valid divergence), same alpha, prior and steps. Tests whether matching marginals, rather than matching the joint, is what raises sparsity.
2. Spike width as written against as coded. Train with spike variance 0.05 (text) against standard deviation 0.05 (code). Tests whether the reported gain depends on a setting the text and code disagree on.
3. Alpha schedule. Ramp alpha from 0 to 100 over training against a constant 100, to see whether the reconstruction cost reported in Figure 3 (middle) can be reduced at equal sparsity.
4. Metric check. Report a second sparsity measure (share of normalised coordinates below 0.1 in absolute value) next to Hoyer, to see whether the gain is a property of the metric.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Tolstikhin, Bousquet, Gelly, Schoelkopf, Wasserstein Auto-Encoders, ICLR 2018 (https://arxiv.org/abs/1711.01558), which regularises the aggregate posterior with an inverse multiquadric MMD on the full latent vector but uses Gaussian priors and does not measure sparsity. Candidate 1 may already have been run by later work; that is unknown until a search is done.

## Chosen hypothesis

Candidate 1. Mechanism: a kernel on the full 50-dimensional vector sees distances summed over all coordinates, so with batch 500 it is weakly sensitive to whether each single coordinate has the spike shape; the dimension-wise kernel tests each coordinate's marginal directly. If per-coordinate marginal matching is what pushes mass into the spike, the joint kernel at the same alpha gives lower sparsity than the dimension-wise kernel, and its per-dimension MMD to the prior on test encodings stays higher.

Outcomes that can be told apart:

- Joint lower than dimension-wise by more than the tie margin, with higher per-dimension MMD: supports marginal matching as the mechanism.
- Joint higher by more than the margin: supports the authors' Appendix B reading that the invalid divergence costs sparsity.
- Within the margin: a tie; the kernel choice does not matter for this endpoint at this scale.
