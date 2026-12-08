# Paper selection

Speed-first selection (quick depth): two candidates shortlisted, the first that passes the feasibility gate is taken. Candidate 1 passed, so candidate 2 was not gated.

## Candidate 1: Disentangling Disentanglement in Variational Autoencoders

- Venue and year: ICML 2019, PMLR volume 97, pages 4402 to 4412
- Authors: Emile Mathieu, Tom Rainforth, N. Siddharth, Yee Whye Teh. Siddharth is third author, marked with an asterisk for equal contribution with the first two.
- Authorship check: the arXiv source (main.tex) lists Siddharth under "Department of Engineering, University of Oxford" with a correspondence address at robots.ox.ac.uk; Mathieu, Rainforth and Teh under the Department of Statistics, Oxford. The paper is listed on his Edinburgh publications page. Pass.
- Open access: https://arxiv.org/abs/1812.02833 (v3, 12 Jun 2019). Pass.
- Code: https://github.com/iffsid/disentangling-disentanglement at commit 3396d40f46c34dd928a1241f567a86276b0ff41b. LICENSE file read: GNU General Public License version 3. Pure Python with pip packages (torch, torchvision, matplotlib, numpy, scipy). Pass.
- Data for the reproduced result: Fashion-MNIST, downloaded by torchvision (about 30 MB), MIT License (zalandoresearch/fashion-mnist). Pass.
- Primary experiment: the sparsity result of Section 6.3 and Figure 3 (left). A VAE with a sparse spike and slab style prior (gamma = 0.8) gains normalised Hoyer sparsity over a Gaussian prior (gamma = 0), and the aggregate posterior MMD term (alpha > 0) adds more.
- Compute fit: the paper setting is a DCGAN-style conv encoder and decoder on 32 by 32 images, 80 epochs, batch 500, 8 seeds per point, a grid of 3 beta values, 2 gamma values and 5 alpha values. That does not fit the time box on a CPU. A reduced setting does: beta = 1, two or three cells (gamma 0.8 with alpha 0 and alpha 100, plus gamma 0 with alpha 0 as the control), 1 seed, a few epochs. Per-step CPU time is not measured yet; the feasibility stage must time 20 steps and size the epoch count so each run plus its clean rerun stays near 15 minutes. Conditional pass.
- Scale: the claimed effect in Figure 3 (left) is large, roughly 0.36 to 0.55 sparsity for gamma 0.8 when alpha goes from 0 to 100, against about 0.23 for gamma 0 (values read off the plot, not printed in the paper). A gap that size should still be visible after a few epochs if it appears at all; whether it does is the open question. Pass, pending a measured run.
- Not chosen as the primary experiment: the 2D Shapes disentanglement result (100 trained networks per point, dSprites, too heavy) and the pinwheel clustering result (qualitative density plots only, and the data generator is a MATLAB script).
- Substance scores: scientific value 24/30 (the overlap plus aggregate-regularisation framing is the paper's main contribution), centrality 20/25 (Siddharth is an equal-contribution author and this is a core representation learning paper for him), headroom 15/20 (the paper itself notes that the dimension-wise MMD kernel is not a true divergence and that sparsity drops at very large alpha), scale invariance 10/15 (sparsity is a ratio metric, but epochs and seeds are cut hard), application and fit 8/10. Total 77/100.

## Candidate 2: Variational Mixture-of-Experts Autoencoders for Multi-Modal Deep Generative Models

- Venue and year: NeurIPS 2019. Authors: Yuge Shi, N. Siddharth (equal first author), Brooks Paige, Philip H. S. Torr, as listed on his publications page.
- Code: https://github.com/iffsid/mmvae, LICENSE file read: GNU General Public License version 3.
- Gate not run: candidate 1 passed first. The MNIST-SVHN setting is also heavier on a CPU than a single-modality Fashion-MNIST VAE.

## Chosen paper

Chosen paper: Disentangling Disentanglement in Variational Autoencoders (Mathieu, Rainforth, Siddharth, Teh, ICML 2019), the Fashion-MNIST sparsity result of Section 6.3 and Figure 3, at reduced scale. It won because it was the first candidate to pass the gate: pip-installable GPL-3.0 code, public MIT-licensed data, and an effect large enough to check in a short CPU run.
