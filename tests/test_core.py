import json
import math
import os
import sys

import pytest
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import analyse_main  # noqa: E402
import dd  # noqa: E402
import joint  # noqa: E402
import run_main  # noqa: E402


def test_hoyer_bounds():
    torch.manual_seed(0)
    dense = torch.randn(4000, 9).sign()
    assert dd.hoyer_sparsity(dense) == pytest.approx(0.0, abs=1e-5)
    assert dd.hoyer_sparsity(torch.eye(9).repeat(10, 1)) == pytest.approx(1.0, abs=1e-5)


def test_sparse_prior_normalises():
    z = torch.linspace(-8, 8, 200001).unsqueeze(1)
    dens = dd.sparse_log_prob(z, 0.8).exp().squeeze()
    assert float(torch.trapz(dens, z.squeeze())) == pytest.approx(1.0, abs=1e-3)
    assert torch.allclose(dd.sparse_log_prob(z, 0.0), torch.distributions.Normal(0, 1).log_prob(z))


@pytest.mark.parametrize("fn", [dd.mmd_dim, joint.mmd_joint])
def test_mmd_separates(fn):
    torch.manual_seed(0)
    a, b = dd.sample_sparse(300, 5, 0.8), dd.sample_sparse(300, 5, 0.8)
    far = torch.randn(300, 5) * 3
    assert abs(float(fn(a, b))) < float(fn(a, far))


def test_objective_runs_both_regs():
    torch.manual_seed(0)
    x = torch.rand(8, 1, 32, 32).clamp(1e-6, 1 - 1e-6)
    for reg in ("dim", "joint"):
        obj, *_ = joint.VAEReg(0.8, reg).objective(x, 1.0, 100.0)
        assert math.isfinite(float(obj))


def test_runner_refuses_without_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_main, "ROOT", str(tmp_path))
    with pytest.raises(SystemExit, match="no seal"):
        run_main.check_seal(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "dim-seed11.json").write_text("{}")
    with pytest.raises(SystemExit, match="overwrite"):
        run_main.run("dim", 11, str(tmp_path))


def test_analysis_verdicts():
    rows = []
    for s, d in zip(range(5), [0.001, -0.002, 0.0, 0.002, -0.001]):
        rows += [{"arm": "dim", "seed": s, "test_sparsity": 0.4}, {"arm": "joint", "seed": s, "test_sparsity": 0.4 + d}]
    assert analyse_main.summarise(rows)["verdict"] == "tie"
    lower = [dict(r, test_sparsity=r["test_sparsity"] - (0.1 + 0.001 * r["seed"]) * (r["arm"] == "joint")) for r in rows]
    assert analyse_main.summarise(lower)["verdict"] == "joint lower"
    assert json.dumps(analyse_main.summarise(rows[:2]))
