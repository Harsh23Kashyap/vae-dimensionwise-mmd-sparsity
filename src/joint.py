"""Extension arm: inverse multiquadric MMD on the whole latent vector instead of per dimension."""
import torch
from torch.distributions import Laplace, Normal

import dd


def mmd_joint(x, y):
    """Unbiased IMQ MMD^2 on full vectors, kernel C / (C + ||a - b||^2) with C = 2 d s for the code's scales s.

    C = 2 * latent_dim * scale is the form left commented out in the authors' regulariser and the one
    used by Wasserstein autoencoders.
    """
    b, d = x.shape
    dx = torch.cdist(x, x).pow(2)
    dy = torch.cdist(y, y).pow(2)
    dc = torch.cdist(x, y).pow(2)
    off = 1 - torch.eye(b)
    stats = 0.0
    for scale in (0.1, 0.2, 0.5, 1.0, 2.0, 5.0):
        c = 2 * d * scale
        r1 = (off * (c / (c + dx) + c / (c + dy))).sum() / (b - 1)
        r2 = (c / (c + dc)).sum() * 2.0 / b
        stats = stats + (r1 - r2)
    return stats / b


REGULARISERS = {"dim": dd.mmd_dim, "joint": mmd_joint}


class VAEReg(dd.VAE):
    def __init__(self, gamma, reg="dim", latent_dim=50):
        super().__init__(gamma, latent_dim)
        self.reg_fn = REGULARISERS[reg]

    def objective(self, x, beta, alpha):
        mu, sc = self.enc(x)
        q = Normal(mu, sc)
        z = q.rsample()
        lpx = Laplace(self.dec(z), 0.1).log_prob(x).flatten(1).sum(-1)
        kl = (q.log_prob(z) - dd.sparse_log_prob(z, self.gamma)).sum(-1)
        if alpha > 0:
            reg = self.reg_fn(dd.sample_sparse(x.size(0), self.latent_dim, self.gamma), z)
        else:
            reg = torch.zeros(())
        obj = lpx - beta * kl - alpha * reg
        return obj.mean(), lpx.mean().detach(), kl.mean().detach(), reg.detach()


def spike_share(z, thresh=0.1):
    """Share of coordinates of std-normalised mean encodings with absolute value below thresh."""
    return float(((z / z.std(0)).abs() < thresh).float().mean())
