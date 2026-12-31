"""A solved winding field on disk, and its value at any point of the scroll."""
import os

import numpy as np
import torch
import torch.nn.functional as F

from . import align
from .solve import TAU, Grid, pick_device
from .umbilicus import Umbilicus


def save(path, solver, locked, settings, volume=None, level=None):
    """W + phase0 in 1/256 winding (phase0 is one number for the block, so that integers lie on the bright ridges of the
    sheets), its drift against the sheets (align.py; `Field` adds it when it reads the file), the coherence with the CT, and
    what the field was made on: all coordinates are voxels of `level` of `volume`. Returns the name of the file.

    16 bits hold 256 windings. The integer `winding_offset` puts the middle of the field's own range at 0.
    """
    grid, mask, path = solver.grid, solver.mask, os.fspath(path)
    slabs = [(a, min(a + 32, len(mask))) for a in range(0, len(mask), 32)]  # a whole scroll does not fit on the card at once
    if not path.endswith(".npz"):
        path += ".npz"
    if not all(torch.isfinite(solver.W[a:b]).all() for a, b in slabs):
        raise ValueError("the solved field holds values that are not numbers; nothing was saved")
    (_, _, k), (re, im, k_wide) = locked
    total = lambda v: sum(float((v[a:b].float() * mask[a:b]).sum(dtype=torch.float64)) for a, b in slabs)
    mean = complex(total(re), total(im))
    phase0 = float(np.angle(mean) / TAU)
    rim = torch.zeros_like(mask)  # papyrus and one cell around it
    for a, b in slabs:
        a0, b0 = max(0, a - 1), min(len(mask), b + 1)
        near = F.max_pool3d(mask[a0:b0].to(solver.W.device)[None, None].float(), 3, 1, 1)[0, 0] > 0
        rim[a:b] = near[a - a0 : b - a0].cpu()
    ends = [torch.aminmax(solver.W[a:b].cpu()[rim[a:b]]) for a, b in slabs if rim[a:b].any()]
    low, high = min(float(v[0]) for v in ends) + phase0, max(float(v[1]) for v in ends) + phase0
    offset = round((low + high) / 2)
    if max(high - offset, offset - low) > 127.9:
        raise ValueError(
            f"the field spans {high - low:.0f} windings, and a file holds about 255. If the scroll has fewer, check --sense and "
            "--umbilicus"
        )
    size = tuple(mask.shape)
    winding = np.zeros(size, np.int16)
    pack = lambda v: torch.round(v.float().clamp(0, 1) * 255).to(torch.uint8).numpy()
    for a, b in slabs:
        W = torch.round((solver.W[a:b] + phase0) * 256) - 256 * offset
        winding[a:b] = (W.cpu() * rim[a:b]).to(torch.int16).numpy()
    z = np.flatnonzero(mask.any(2).any(1).numpy())
    drift, block = align.measure(re, im, mask, grid.h, phase0, solver.W.device)
    known = {k: v for k, v in dict(volume=volume, level=level).items() if v is not None}
    np.savez_compressed(
        path,
        winding=winding,
        winding_offset=offset,
        drift=drift,
        drift_block=block,
        mask=np.packbits(mask.numpy()),
        n=np.array(grid.n),
        lo=grid.lo,
        h=grid.h,
        sense=grid.sense,
        z_range=[grid.lo[0], grid.lo[0] + (z.max() + 1) * grid.h[0]],
        umbilicus=grid.umbilicus.points,
        coherence=pack(k),
        coherence_wide=pack(k_wide),
        settings=str(settings),
        **known,
    )
    return path


class Field(Grid):
    """One solved block. `umbilicus` may be left out when the file holds it. With aligned=False the drift against the sheets
    is left in. The first files held neither the drift nor the umbilicus, the volume, the level and the winding offset (which
    is then 0)."""

    def __init__(self, path, umbilicus=None, device=None, slab=8, aligned=True):
        q, device = np.load(path), pick_device(device)
        stored = Umbilicus(q["umbilicus"]) if "umbilicus" in q else None
        if umbilicus is None and stored is None:
            raise ValueError(f"{path} does not hold the umbilicus it was solved with (an older file): give --umbilicus")
        self.n, self.lo, self.h = q["n"], q["lo"], q["h"]
        self.offset, self.sense = (self.h - 1) / 2, int(q["sense"])
        self.umbilicus, self.device = umbilicus or stored, device
        self.volume = str(q["volume"]) if "volume" in q else None
        self.level = int(q["level"]) if "level" in q else None
        self._axes()
        if stored is None:
            umbilicus.must_lie_in(self.lo, self.lo + self.n * self.h)
        else:
            away = np.abs(self.centre - stored(self.axis[0])).max()
            if away > 0.5:
                raise ValueError(
                    f"{path} was solved with another umbilicus, up to {away:.1f} voxels away from this one. "
                    "Leave --umbilicus out to use the one it was solved with"
                )
            self.centre = stored(self.axis[0])  # W is cut along this line; the given one only sets the branch of the points
        winding = q["winding"].astype(np.float32) / 256 + (int(q["winding_offset"]) if "winding_offset" in q else 0)
        self.W = torch.from_numpy(winding).to(device)
        mask = np.unpackbits(q["mask"], count=int(np.prod(self.n))).reshape(self.n).astype(bool)
        self.mask = torch.from_numpy(mask).to(device)
        self.coherence, self.coherence_wide = q["coherence"], q["coherence_wide"]
        N = int(self.n[0])
        if aligned and "drift" in q:  # outside the papyrus too: the differences at its edge reach there
            drift, block = q["drift"], [int(v) for v in q["drift_block"]]
            for a in range(0, N, slab):
                b = min(a + slab, N)
                self.W[a:b] += align.layers_of(drift, block, self.n, a, b, device)
        self.R = torch.zeros((3, *[int(k) for k in self.n]), dtype=torch.half, device=device)
        for a in range(0, N, slab):
            b = min(a + slab, N)
            self.R[:, a:b] = ((self.difference(self.W, a, b) - self.jump(a, b, device)) * self.mask[a:b]).half()
        z = np.flatnonzero(mask.any((1, 2)))
        self.z_range = float(self.lo[0]), float(self.lo[0] + (z.max() + 1) * self.h[0])

    @torch.no_grad()
    def __call__(self, points, batch=2000000):
        """W at points (n, 3) in z, y, x, on the branch of their own angle; NaN outside the papyrus.

        Every neighbouring cell with papyrus is continued to the point with its own gradient.
        """
        points, out = np.asarray(points, float), []
        n, h = torch.tensor(self.n, device=self.device), torch.tensor(self.h, device=self.device, dtype=torch.float32)
        for j in range(0, len(points), batch):
            x = torch.as_tensor(points[j : j + batch], dtype=torch.float64, device=self.device)
            q = (x - torch.tensor(self.lo + self.offset, device=self.device)) / torch.tensor(self.h, device=self.device)
            i0 = torch.floor(q).long()
            frac = (q - i0).float()
            theta = torch.as_tensor(self.umbilicus.angle(points[j : j + batch]), device=self.device).float()
            centre = torch.as_tensor(self.centre, device=self.device)
            y, xx = (torch.as_tensor(self.axis[k], device=self.device) for k in (1, 2))
            total, weight = torch.zeros(len(x), device=self.device), torch.zeros(len(x), device=self.device)
            for corner in range(8):
                t = torch.tensor([corner >> 2 & 1, corner >> 1 & 1, corner & 1], device=self.device)
                i = i0 + t
                ok = ((i >= 0) & (i < n)).all(1)
                i = torch.minimum(i.clamp(min=0), n - 1)
                p = (i[:, 0], i[:, 1], i[:, 2])
                w = torch.prod(torch.where(t.bool(), frac, 1 - frac), 1).clamp(min=1e-3) * (ok & self.mask[p])
                there = torch.atan2(y[p[1]] - centre[p[0], 0], xx[p[2]] - centre[p[0], 1]).float()
                value = self.W[p] + self.sense * torch.round((there - theta) / TAU)
                value += (self.R[:, p[0], p[1], p[2]].float().T * (frac - t) * h).sum(1)
                total += w * value
                weight += w
            v = torch.where(weight > 0.2, total / weight.clamp(min=1e-6), torch.full_like(total, float("nan")))
            out.append(v.cpu().numpy())
        return np.concatenate(out).astype(float) if out else np.zeros(0)

    def confidence(self, points, wide=False):
        """CT coherence (0..1) of the cell a point lies in, over 16 voxels around it (48 with wide=True)."""
        i = np.floor((np.asarray(points, float) - self.lo + 0.5) / self.h).astype(int)
        ok = ((i >= 0) & (i < self.n)).all(1)
        out = np.zeros(len(points))
        out[ok] = (self.coherence_wide if wide else self.coherence)[tuple(i[ok].T)] / 255.0
        return out


class MergedField:
    """Pieces of one scroll that overlap in z, read as one field.

    Every piece has a free integer; it is set by the median difference in the overlap, where W passes linearly from
    one piece to the next. `report` keeps how well the pieces agree there.
    """

    def __init__(self, paths, umbilicus=None, device=None, samples=400000, say=print, aligned=True):
        first = Field(paths[0], umbilicus, device, aligned=aligned)
        rest = [Field(p, first.umbilicus, device, aligned=aligned) for p in paths[1:]]
        self.parts = sorted([first, *rest], key=lambda f: f.lo[0])
        for key in ("sense", "level"):
            values = {getattr(f, key) for f in self.parts} - {None}
            if len(values) > 1:
                raise ValueError(f"these fields cannot be merged, their {key} differs: {values}")
        self.shift, self.report, r = [0], [], np.random.default_rng(0)
        for A, B in zip(self.parts, self.parts[1:]):
            low, high = B.z_range[0], A.z_range[1]
            pieces = f"the fields of z {A.z_range[0]:.0f}-{high:.0f} and z {low:.0f}-{B.z_range[1]:.0f}"
            if high - low <= 64:
                raise ValueError(
                    f"{pieces} share {max(high - low, 0):.0f} slices, and merging needs more than 64. Solve them again with "
                    "--z ranges that overlap by 480 slices: `solve` uses only the tiles that lie wholly in its range"
                )
            cells = torch.nonzero(B.mask[: int((high - low) / B.h[0])]).cpu().numpy()
            x = B.lo + B.offset + cells[r.integers(0, len(cells), samples if len(cells) else 0)] * B.h
            x = x[(x[:, 0] > low + 32) & (x[:, 0] < high - 32)]
            d = A(x) - B(x)
            d = d[np.isfinite(d)]
            if not len(d):
                raise ValueError(f"{pieces} have no papyrus in common")
            k = int(np.round(np.median(d)))
            self.shift.append(self.shift[-1] + k)
            self.report.append(dict(z=[low, high], shift=k, within_half=float((np.abs(d - k) < 0.5).mean())))
            say(f"overlap z {low:.0f}-{high:.0f}: shift {k}, {100 * self.report[-1]['within_half']:.1f} % agree", flush=True)
        first = self.parts[0]
        self.h, self.offset, self.sense, self.umbilicus = first.h, first.offset, first.sense, first.umbilicus
        self.device, self.volume, self.level = first.device, first.volume, first.level
        self.lo = np.min([p.lo for p in self.parts], 0)
        hi = np.max([p.lo + p.n * p.h for p in self.parts], 0)
        self.z_range = self.parts[0].z_range[0], max(p.z_range[1] for p in self.parts)
        hi[0] = self.z_range[1]
        self.n = np.ceil((hi - self.lo) / self.h).astype(int)

    def __call__(self, points):
        points = np.asarray(points, float)
        z, total, weight, last = points[:, 0], np.zeros(len(points)), np.zeros(len(points)), len(self.parts) - 1
        for i, (part, shift) in enumerate(zip(self.parts, self.shift)):
            a, b = part.z_range
            w = np.ones(len(points))
            if i > 0:
                w = np.minimum(w, (z - a - 16) / max(1.0, self.parts[i - 1].z_range[1] - a - 32))
            if i < last:
                w = np.minimum(w, (b - 16 - z) / max(1.0, b - self.parts[i + 1].z_range[0] - 32))
            r = np.flatnonzero((z >= a) & (z < b))
            if len(r):
                v = part(points[r]) + shift
                ok = np.isfinite(v)
                s = np.clip(w[r[ok]], 1e-6, 1)
                total[r[ok]] += s * v[ok]
                weight[r[ok]] += s
        return np.where(weight > 0, total / np.maximum(weight, 1e-12), np.nan)

    def confidence(self, points, wide=False):
        return np.max([p.confidence(points, wide) for p in self.parts], 0)


def open_field(paths, umbilicus=None, device=None, aligned=True):
    """One field.npz, or several whose slices overlap"""
    paths = [paths] if isinstance(paths, (str, os.PathLike)) else list(paths)
    if len(paths) == 1:
        return Field(paths[0], umbilicus, device, aligned=aligned)
    return MergedField(paths, umbilicus, device, aligned=aligned)
