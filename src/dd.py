"""Reimplementation of the Fashion-MNIST sparsity setting of Mathieu, Rainforth, Siddharth, Teh (ICML 2019).

Written fresh from the paper (Section 6.3, Appendix B) and checked against the authors' code at
github.com/iffsid/disentangling-disentanglement commit 3396d40 (GPL-3.0). Choices that follow the
code rather than the text are marked where they are made.
"""
import gzip
import math
import os

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.distributions import Laplace, Normal

ETA = 1e-6
CACHE = os.path.join(os.path.dirname(__file__), "..", "..", "..", "cache", "datasets", "fashion-mnist")
FILES = {
    "train": "train-images-idx3-ubyte.gz",
    "test": "t10k-images-idx3-ubyte.gz",
}
SHA256 = {
    "train-images-idx3-ubyte.gz": "3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84",
    "t10k-images-idx3-ubyte.gz": "346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073",
}


def load_images(split, root=CACHE):
    with gzip.open(os.path.join(root, FILES[split]), "rb") as f:
        raw = np.frombuffer(f.read(), dtype=np.uint8, offset=16)
    x = torch.from_numpy(raw.copy()).float().view(-1, 1, 28, 28) / 255.0
    x = F.interpolate(x, size=(32, 32), mode="bilinear", align_corners=False)
    return x.clamp(ETA, 1 - ETA)


class Enc(nn.Module):
    def __init__(self, latent_dim=50, f=32):
        super().__init__()
        self.body = nn.Sequential(
            nn.Conv2d(1, f, 4, 2, 1, bias=False), nn.LeakyReLU(0.2),
            nn.Conv2d(f, f * 2, 4, 2, 1, bias=False), nn.BatchNorm2d(f * 2), nn.LeakyReLU(0.2),
            nn.Conv2d(f * 2, f * 4, 4, 2, 1, bias=False), nn.BatchNorm2d(f * 4), nn.LeakyReLU(0.2),
        )
        self.mu = nn.Conv2d(f * 4, latent_dim, 4)
        self.sc = nn.Conv2d(f * 4, latent_dim, 4)
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                m.weight.data.normal_(0.0, 0.02)
                if m.bias is not None:
                    m.bias.data.zero_()

    def forward(self, x):
        e = self.body(x)
        return self.mu(e).flatten(1), F.softplus(self.sc(e)).flatten(1) + ETA


class Dec(nn.Module):
    def __init__(self, latent_dim=50, f=32):
        super().__init__()
        self.body = nn.Sequential(
            nn.ConvTranspose2d(latent_dim, f * 4, 4, 1, 0, bias=False), nn.BatchNorm2d(f * 4), nn.ReLU(),
            nn.ConvTranspose2d(f * 4, f * 2, 4, 2, 1, bias=False), nn.BatchNorm2d(f * 2), nn.ReLU(),
            nn.ConvTranspose2d(f * 2, f, 4, 2, 1, bias=False), nn.BatchNorm2d(f), nn.ReLU(),
            nn.ConvTranspose2d(f, 1, 4, 2, 1, bias=False),
        )
        for m in self.modules():
            if isinstance(m, nn.ConvTranspose2d):
                m.weight.data.normal_(0.0, 0.02)

    def forward(self, z):
        return self.body(z.view(z.size(0), -1, 1, 1))


def sparse_log_prob(z, gamma, spike_std=0.05):
    """Per-dimension log density of (1 - gamma) N(0, 1) + gamma N(0, spike_std^2).

    spike_std = 0.05 follows the code (a standard deviation); the paper text gives variance 0.05.
    """
    slab = Normal(0.0, 1.0).log_prob(z) + math.log(1 - gamma)
    if gamma == 0:
        return slab
    spike = Normal(0.0, spike_std).log_prob(z) + math.log(gamma)
    return torch.logsumexp(torch.stack([spike, slab]), 0)


def sample_sparse(n, d, gamma, spike_std=0.05):
    p = torch.bernoulli(torch.full((n, d), float(gamma)))
    return p * spike_std * torch.randn(n, d) + (1 - p) * torch.randn(n, d)


def mmd_dim(x, y):
    """Dimension-wise MMD with a sum of inverse multiquadric kernels, as in the authors' code."""
    b, d = x.shape
    dx = (x.unsqueeze(0) - x.unsqueeze(1)).pow(2)
    dy = (y.unsqueeze(0) - y.unsqueeze(1)).pow(2)
    dc = (x.unsqueeze(0) - y.unsqueeze(1)).pow(2)
    off = (1 - torch.eye(b)).unsqueeze(-1)
    stats = 0.0
    for scale in (0.1, 0.2, 0.5, 1.0, 2.0, 5.0):
        c = 2 * scale
        r1 = (off * (c / (c + dx) + c / (c + dy))).sum((0, 1)) / (b - 1)
        r2 = (c / (c + dc)).sum((0, 1)) * 2.0 / b
        stats = stats + (r1 - r2).sum()
    return stats / b


class VAE(nn.Module):
    def __init__(self, gamma, latent_dim=50):
        super().__init__()
        self.gamma = gamma
        self.latent_dim = latent_dim
        self.enc = Enc(latent_dim)
        self.dec = Dec(latent_dim)

    def objective(self, x, beta, alpha):
        """Mean over the batch of the per-datapoint terms of eq. 7, K = 1 sample."""
        mu, sc = self.enc(x)
        q = Normal(mu, sc)
        z = q.rsample()
        lpx = Laplace(self.dec(z), 0.1).log_prob(x).flatten(1).sum(-1)
        kl = (q.log_prob(z) - sparse_log_prob(z, self.gamma)).sum(-1)
        reg = mmd_dim(sample_sparse(x.size(0), self.latent_dim, self.gamma), z) if alpha > 0 else torch.zeros(())
        obj = lpx - beta * kl - alpha * reg
        return obj.mean(), lpx.mean().detach(), kl.mean().detach(), reg.detach()

    @torch.no_grad()
    def encode_mean(self, x, batch=1000):
        return torch.cat([self.enc(x[i:i + batch])[0] for i in range(0, x.size(0), batch)])


def hoyer_sparsity(z):
    """Normalised Hoyer sparsity averaged over datapoints; each dimension scaled by its std over the data."""
    d = z.size(-1)
    z = z / z.std(0)
    l1_l2 = (z.abs().sum(-1) / z.pow(2).sum(-1).sqrt()).mean()
    return float((math.sqrt(d) - l1_l2) / (math.sqrt(d) - 1))
