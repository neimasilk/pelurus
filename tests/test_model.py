"""The network is villa's, its normalisation is ours, whether villa's compiled reader is on the computer or not."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

import pelurus

NETWORK = """
from vc_reader import transforms as vc_transforms


class AtlasV9Model:
    @staticmethod
    def normalise(x):
        return vc_transforms.Normalize("zscore", nonzero=True, eps=1e-6).batch(x)
"""
REFUSES = """
class Normalize:
    def __init__(self, *a, **k):
        pass

    def batch(self, x, targets=None):
        raise ValueError("CUDA transform is unavailable: build with VC_READER_ENABLE_CUDA=ON and use a CUDA device")
"""
RUN = """
import sys

import torch

from pelurus.model import _import_network

for _ in range(2):
    network = _import_network(sys.argv[1])
y = network.normalise(torch.tensor([0.0, 1.0, 2.0, 3.0]).reshape(1, 1, 1, 2, 2)).flatten()
assert y[0] == 0 and abs(y[1:].mean()) < 1e-6 and abs((y[1:] ** 2).mean() - 1) < 1e-5, y
"""

NEWER = """
import sys

import torch

from pelurus.model import WindingModel

torch.save(dict(cfg=dict(coarse_pyramid_2x=True)), sys.argv[2])
WindingModel(sys.argv[2], sys.argv[1], "cpu")
"""


@pytest.mark.parametrize("installed, folder", [(False, "atlas_surface"), (True, "atlas_surface"), (False, "wsm")])
def test_the_normalisation_does_not_depend_on_villas_reader(tmp_path, installed, folder):
    module = tmp_path / "villa/vesuvius/src/vesuvius/neural_tracing/winding_models" / folder
    module.mkdir(parents=True)
    (module / "model.py").write_text(NETWORK)
    if installed:  # as from a wheel that was built without CUDA
        (tmp_path / "site/vc_reader").mkdir(parents=True)
        (tmp_path / "site/vc_reader/__init__.py").write_text("")
        (tmp_path / "site/vc_reader/transforms.py").write_text(REFUSES)
    paths = [str(tmp_path / "site"), str(Path(pelurus.__file__).parents[1]), os.environ.get("PYTHONPATH", "")]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in paths if p))
    r = subprocess.run([sys.executable, "-c", RUN, str(tmp_path / "villa")], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    r = subprocess.run([sys.executable, "-c", RUN, str(tmp_path)], env=env, capture_output=True, text=True)
    assert "is no checkout of ScrollPrize/villa" in r.stderr
    if folder == "wsm":
        r = subprocess.run([sys.executable, "-c", NEWER, str(tmp_path / "villa"), str(tmp_path / "v4.pt")], env=env, capture_output=True, text=True)
        assert "(v4): `read` takes v3" in r.stderr
