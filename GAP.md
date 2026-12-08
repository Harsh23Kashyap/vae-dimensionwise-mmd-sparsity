# Gap

## Demonstrated

Mathieu, Rainforth, Siddharth, Teh (ICML 2019) argue that a VAE representation decomposes well when two things hold: encodings of different datapoints overlap by the right amount, and the aggregate posterior q(z) matches a prior that carries the wanted structure. Their objective (eq. 7) adds a term alpha D(q(z), p(z)) to the beta-VAE objective. In Section 6.3 they train a DCGAN-style VAE (50 latent dimensions) on Fashion-MNIST at 32 by 32 pixels for 80 epochs with a spike and slab prior (gamma = 0.8). Figure 3 shows normalised Hoyer sparsity of the mean encodings rising from about 0.36 at alpha = 0 to about 0.55 at alpha = 100 for beta = 1, against about 0.23 for a Gaussian prior; 8 networks per point. D is a dimension-wise MMD with inverse multiquadric kernels. Assumptions: the marginal-only kernel is a usable stand-in for a divergence on q(z), and Hoyer sparsity of mean encodings, after scaling each dimension by its spread, measures the structure the prior asks for.

## Reproducible here

The whole sparsity pipeline runs on this laptop's CPU from public parts: GPL-3.0 code (read, then reimplemented in about 150 lines), MIT-licensed Fashion-MNIST already in the shared cache with sha256 checked, and PyTorch 2.7.1. A training step at batch 500 takes 0.76 s (alpha = 0) to 0.87 s (alpha = 100) on 10 threads (20 timed steps each, `results/timing/step-timing.txt`). The 80-epoch grid of 3 beta by 2 gamma by 5 alpha by 8 seeds is about 230 CPU days and is out of reach; a few cells at 1 to 2 epochs per run are in reach.

## Weakness

- The dimension-wise kernel compares each latent coordinate's marginal with the prior marginal and ignores dependence between coordinates. The authors say it is not a valid divergence and suggest this may explain the slight fall in sparsity at alpha = 1000 (Appendix B). No run in the paper compares it with a kernel on the joint 50-dimensional vector, so whether the marginal form is what produces the gain is untested.
- The paper text and code differ in three settings (spike variance against standard deviation, Adam beta1, and the split used for sparsity), so the reported numbers belong to the code settings.
- Values are only shown as a plot.

## Prior work

The paper itself names the choice of D as open (Section 5) and uses KL(q(z) || p(z)) estimates elsewhere. MMD on the aggregate posterior with a kernel on the full latent vector is the regulariser of Wasserstein autoencoders (Tolstikhin et al., ICLR 2018), cited by the paper. At quick depth no search was run for later work that compares the two kernels under a sparse prior, so whether this comparison already exists is not known.

## Outcomes

- Useful: at matched alpha, steps and seeds, the two kernels give test-set sparsity that differs by more than the tie margin in PROTOCOL.md (0.03). Either direction tells us whether marginal matching is the working part of the regulariser.
- Tie: the paired difference sits inside the equivalence margin. The validity of D would then not matter for this endpoint at this scale.
- Failure: the reduced-scale baseline does not show the paper's alpha gain, or the confidence interval is too wide to separate a tie from a difference. Both are reported as they come out.
