"""The Scroll Prize team's winding surface model v3 as a function: CT tile -> phase of the winding count.

The network comes from a checkout of https://github.com/ScrollPrize/villa (`vesuvius/src` and `dinovol`; commit
c8f498097390750cf514c4029281f332ed863a15 is the one used here; since f1fe84e villa calls the folder wsm) and the weights from
https://huggingface.co/scrollprize/winding_surface_model_v3. Neither is part of this repository.
villa's module takes only the intensity normalisation from its compiled reader `vc_reader`. The same normalisation is
supplied here (z-score over the non-zero voxels) and always used: `vc_reader` need not be installed, and a build of it
without CUDA, which stops at the first tile on a graphics card, does no harm.
"""
import importlib
import importlib.util
import inspect
import os
import sys
import types

import torch

FOLDERS = "atlas_surface", "wsm"  # where villa keeps the network: until 31 December 2026, and since


class _ZScoreNonZero:
    def __init__(self, mode, nonzero=True, masked=False, eps=1e-6):
        if mode != "zscore" or not nonzero or masked:
            raise ValueError("only the normalisation of the released model is supplied")
        self.eps = eps

    def batch(self, x, targets=None):
        x = x.float()
        inside = x != 0
        n = inside.sum((2, 3, 4), keepdim=True).clamp(min=1)
        mean = (x * inside).sum((2, 3, 4), keepdim=True) / n
        std = (((x - mean) * inside) ** 2).sum((2, 3, 4), keepdim=True).div(n).sqrt()
        return torch.where(inside, (x - mean) / std.clamp(min=self.eps), torch.zeros_like(x))


def _import_network(villa):
    ours = types.ModuleType("vc_reader.transforms")
    ours.Normalize, ours.Image, ours.ValidMask = _ZScoreNonZero, lambda **k: None, lambda **k: None
    if "vc_reader" not in sys.modules and importlib.util.find_spec("vc_reader") is None:
        reader = types.ModuleType("vc_reader")
        reader.transforms, reader.__path__ = ours, []
        sys.modules["vc_reader"], sys.modules["vc_reader.transforms"] = reader, ours
    source = os.path.join(villa, "vesuvius", "src")
    for path in (os.path.join(villa, "dinovol"), source):
        if path not in sys.path:
            sys.path.insert(0, path)
    # the packages' own __init__ files pull in parts of villa that are not needed here
    for name in ("vesuvius", "vesuvius.neural_tracing"):
        if name not in sys.modules:
            module = types.ModuleType(name)
            module.__path__ = [os.path.join(source, *name.split("."))]
            sys.modules[name] = module
    package = "vesuvius.neural_tracing.winding_models"
    found = [f for f in FOLDERS if os.path.exists(os.path.join(source, *package.split("."), f, "model.py"))]
    if not found:
        raise FileNotFoundError(f"{villa} is no checkout of ScrollPrize/villa with the winding surface model (winding_models/{' or '.join(FOLDERS)})")
    model = importlib.import_module(f"{package}.{found[0]}.model")
    model.vc_transforms = ours
    return model.AtlasV9Model


class WindingModel:
    side = 192

    def __init__(self, checkpoint, villa, device="cuda"):
        Network = _import_network(villa)
        ckpt = torch.load(checkpoint, map_location="cpu", weights_only=False)
        cfg = dict(ckpt.get("cfg", {}))
        if cfg.get("coarse_pyramid_2x"):
            raise ValueError(f"{checkpoint} belongs to a newer model, which looks at two cubes at once (v4): `read` takes v3")
        options = dict(
            pooled_phasor_grid=int(cfg.get("pooled_phasor_grid", 0)),
            pooled_phasor_max_turns=float(cfg.get("pooled_phasor_max_turns", 0.55)),
            ct_norm=str(cfg.get("ct_norm", "zscore")),
        )
        if "vit_attention_mode" in inspect.signature(Network).parameters:  # the newer villa has only what v3 uses
            options["vit_attention_mode"] = str(cfg.get("vit_attention_mode", "full"))
            options["decoder_96_only"] = bool(cfg.get("decoder_96_only", False))
        net = Network(init_backbone="none", **options)
        state = ckpt.get("ema_model") or ckpt.get("model", ckpt)
        net.load_state_dict({k.replace("_orig_mod.", "").replace("module.", ""): v for k, v in state.items()}, strict=True)
        self.net, self.device = net.to(device).eval(), device

    @torch.no_grad()
    def phase(self, ct):
        """ct: (192, 192, 192) tensor, 0 outside the scroll. Returns the phase in windings on a 96^3 grid."""
        kind = torch.device(self.device).type  # "cuda" for cuda:1 as well
        with torch.autocast(kind, dtype=torch.float16, enabled=kind == "cuda"):
            return self.net(ct[None, None], phase_only=True)["phi_96"].float()[0, 0]
