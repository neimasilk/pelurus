"""Read a scan with the team's winding surface model v4; what it writes is a reading that `pelurus solve` takes as it is.

    python read_v4.py VOLUME OUT --level 2 --z 2880 3620 --villa VILLA --weights winding_surface_model_v4.pt

VILLA is a checkout of ScrollPrize/villa that holds winding_models/wsm (commit f1fe84ea20b35bd2d4a3adafdf2a5b531622636e of
31 December 2026 is the one used here). The weights are those of https://huggingface.co/scrollprize/winding_surface_model_v4.

v4 looks at two cubes of 192 voxels with the same middle: the tile itself, and one twice as wide from the next level of the
scan's pyramid. Tiles, places and the stored averages are those of `pelurus read`; only the network differs. The phase is
`phi_96`, as with v3: villa's own correction of it is left out here, too.
"""
import argparse
import json
import os
import time
from collections import Counter

import numpy as np
import torch
import torch.nn.functional as F

from pelurus import model as v3
from pelurus.tiles import SIDE, begin, check, cut, downloads, layers, plan, save_ct, with_level, write_whole
from pelurus.volume import Volume

SLOW = ("compile_phasor", "phase_snap_triton", "cuda_winograd")  # other ways to compute the same; not needed to read


class WindingModel4:
    def __init__(self, checkpoint, villa, device="cuda"):
        if not os.path.exists(f"{villa}/vesuvius/src/vesuvius/neural_tracing/winding_models/wsm/model.py"):
            raise FileNotFoundError(f"{villa} has no winding_models/wsm: v4 needs ScrollPrize/villa from commit f1fe84e on")
        v3._import_network(villa)  # sets the paths, and gives villa's module our normalisation
        from vesuvius.neural_tracing.winding_models.wsm import model

        ckpt = torch.load(checkpoint, map_location="cpu", weights_only=True, mmap=True)
        cfg = {k: v for k, v in ckpt["cfg"].items() if not k.startswith("triton_") and k not in SLOW}
        if cfg.get("architecture") != model.V15 or not cfg.get("coarse_pyramid_2x"):
            raise ValueError(f"{checkpoint} is not the winding surface model v4")
        net = model.build_v9_model(cfg, init_backbone="none", grad_checkpointing=False)
        net.load_state_dict(ckpt["ema_model"], strict=True)
        self.net, self.device = net.to(device).eval(), device
        cuda = torch.device(device).type == "cuda"
        self.kind = torch.bfloat16 if cuda and torch.cuda.is_bf16_supported(including_emulation=False) else torch.float16 if cuda else None

    @torch.no_grad()
    def phase(self, ct, around, kind="best"):
        """ct, around: (192, 192, 192) tensors, `around` twice as wide and of half the size. The phase in windings, 96^3."""
        kind = self.kind if kind == "best" else kind
        with torch.autocast(torch.device(self.device).type, dtype=kind or torch.bfloat16, enabled=kind is not None):
            phase = self.net(ct[None, None], context_ct=around[None, None], phase_only=True)["phi_96"].float()[0, 0]
        return self.phase(ct, around, None) if kind == torch.float16 and not torch.isfinite(phase).all() else phase


def read(volume, wide, model, out, z0, z1, overlap=0.25, fill=0.3):
    check(volume, z0, z1)
    check(wide, z0 // 2, z1 // 2 + 1)
    step = int(round(SIDE * (1 - overlap) / 8)) * 8
    zs = layers(z0, z1, SIDE, step, volume.shape[0])
    covered = [zs[0], zs[-1] + SIDE]
    begin(out, with_level(dict(model="v4", volume=volume.root, enlarge=1.0, side=SIDE, step=step, parts=1, z=covered)))
    print(f"tiles of {SIDE} voxels cover z {covered[0]}-{covered[1]} (asked for {z0}-{z1})", flush=True)
    path = lambda z: f"{out}/phase/{z}_0.npz"
    todo = [(z, origins) for z, origins in plan(volume.shape, z0, z1, SIDE, step) if not os.path.exists(path(z))]
    outer = lambda origin: tuple((v - SIDE // 2) // 2 for v in origin)  # origins are multiples of 8
    left, total = Counter(z for z, _ in todo), sum(len(origins) for _, origins in todo)
    keep, seen, tiles, start = {}, 0, 0, time.time()
    boxes = zip(downloads(volume, todo, SIDE), downloads(wide, [(z, [outer(o) for o in origins]) for z, origins in todo], SIDE))
    for (z, origins, corner, box), (_, _, corner2, box2) in boxes:
        for origin in origins:
            seen, ct = seen + 1, cut(box, corner, origin, SIDE)
            if (ct > 0).mean() < fill:
                continue
            x = torch.from_numpy(ct.astype(np.float32)).to(model.device)
            around = torch.from_numpy(cut(box2, corner2, outer(origin), SIDE).astype(np.float32)).to(model.device)
            save_ct(out, origin, x[None, None])
            phase = model.phase(x, around)
            if tiles == 0:  # half precision against full, once
                full = model.phase(x, around, None)
                inside = F.avg_pool3d((x[None, None] > 0).float(), 2)[0, 0] > 0.5
                print("half against full precision: phase differs by at most %.4f windings, where it runs over %.2f"
                      % ((phase - full)[inside].abs().max(), full[inside].max() - full[inside].min()), flush=True)
            phase[F.avg_pool3d((x[None, None] > 0).float(), 2)[0, 0] <= 0.5] = float("nan")
            keep[origin] = phase.view(24, 4, 48, 2, 48, 2).mean((1, 3, 5)).half().cpu().numpy()
            tiles += 1
            if tiles % 50 == 1:
                print(f"tile {tiles}, {seen} of {total} places seen, {time.time() - start:.0f} s", flush=True)
        left[z] -= 1
        if not left[z]:
            at = np.array(list(keep), np.int32).reshape(-1, 3)
            phase = np.stack(list(keep.values())) if keep else np.zeros((0, 24, 48, 48), np.float16)
            write_whole(path(z), lambda f: np.savez_compressed(f, origins=at, phase=phase))
            keep = {}
    open(f"{out}/part1.done", "w").close()
    return tiles


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("volume")
    q.add_argument("out")
    q.add_argument("--level", type=int, required=True)
    q.add_argument("--z", type=int, nargs=2, required=True)
    q.add_argument("--villa", required=True)
    q.add_argument("--weights", required=True)
    q.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = q.parse_args()
    print(read(Volume(a.volume, a.level), Volume(a.volume, a.level + 1), WindingModel4(a.weights, a.villa, a.device), a.out, *a.z), "tiles read")
