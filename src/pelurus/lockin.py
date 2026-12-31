"""Lock-in: how well the winding field fits the sheets seen in the CT, without labels.

    Z(x) = blur[ (CT - local mean) * exp(-2 pi i W) ]

If W counts the sheets right, exp(-2 pi i W) turns with them, the product is a constant and survives the blur. If W
passes over a sheet, the product keeps turning and the blur removes it. So |Z|, divided by the contrast of the CT, is
a confidence for every place, and the phase of Z tells how far W's integers lie from the bright ridges.
"""
from types import SimpleNamespace

import numpy as np
import torch
import torch.nn.functional as F

from .solve import TAU, free_memory

BYTES = 100  # of card memory for every cell that is demodulated at once


def gauss(x, sigma, h):
    for k in range(3):
        s = sigma / h[k]
        if s < 0.3:
            continue
        r = int(np.ceil(3 * s))
        g = torch.exp(-0.5 * (torch.arange(-r, r + 1, device=x.device, dtype=torch.float32) / s) ** 2)
        shape, pad = [1] * 5, [0, 0, 0]
        shape[2 + k], pad[k] = 2 * r + 1, r
        x = F.conv3d(x[None, None], (g / g.sum()).view(shape), padding=pad)[0, 0]
    return x


class Demodulator:
    """Sums over the CT voxels of every cell of a z range of the field."""

    def __init__(self, part, device, ct_cell=2.0):
        self.p, self.device, self.ct_cell = part, device, ct_cell
        self.m = [int(round(part.h[k] / ct_cell)) for k in range(3)]
        zero = lambda *a: torch.zeros((*a, *part.W.shape), device=device)
        self.Z, self.C, self.I, self.I2, self.B = zero(2), zero(2), zero(), zero(), zero()

    def add(self, origin, ct):
        """One CT tile (cells of ct_cell voxels, 0 outside the papyrus); it may stick out of the z range."""
        p, m, shape = self.p, self.m, self.p.W.shape
        at = [int(round((origin[k] - p.lo[k]) / p.h[k])) for k in range(3)]
        first = [max(0, -at[k]) for k in range(3)]
        last = [min(ct.shape[k] // m[k], shape[k] - at[k]) for k in range(3)]
        if any(e <= f for e, f in zip(last, first)):
            return
        ct = torch.as_tensor(ct[tuple(slice(f * s, e * s) for f, e, s in zip(first, last, m))], device=self.device).float()
        size = [e - f for e, f in zip(last, first)]
        box = tuple(slice(a + f, a + e) for a, f, e in zip(at, first, last))
        ct = ct.reshape(size[0], m[0], size[1], m[1], size[2], m[2])
        inside = (ct > 0) & p.mask[box][:, None, :, None, :, None]
        dx = [(torch.arange(m[k], device=self.device) + 0.5) * self.ct_cell - p.h[k] / 2 for k in range(3)]
        R = p.R[(slice(None), *box)].float()
        w = p.W[box][:, None, :, None, :, None]  # inside a cell W is continued with its own gradient
        w = w + R[0][:, None, :, None, :, None] * dx[0].view(1, -1, 1, 1, 1, 1)
        w = w + R[1][:, None, :, None, :, None] * dx[1].view(1, 1, 1, -1, 1, 1)
        w = w + R[2][:, None, :, None, :, None] * dx[2].view(1, 1, 1, 1, 1, -1)
        w = TAU * (w - torch.floor(w))
        c, s, ct = torch.cos(w) * inside, -torch.sin(w) * inside, ct * inside
        total = lambda v: v.sum((1, 3, 5))
        self.Z[0][box] += total(ct * c)
        self.Z[1][box] += total(ct * s)
        self.C[0][box] += total(c)
        self.C[1][box] += total(s)
        self.I[box] += total(ct)
        self.I2[box] += total(ct * ct)
        self.B[box] += total(inside.float())

    def result(self, sigma, contrast_sigma):
        """re, im (unit phasor times coherence) and the coherence 0..1"""
        h = self.p.h
        mean = gauss(self.I, contrast_sigma, h) / gauss(self.B, contrast_sigma, h).clamp(min=1e-3)
        n = gauss(self.B, sigma, h).clamp(min=1e-3)
        re = gauss(self.Z[0] - mean * self.C[0], sigma, h) / n
        im = gauss(self.Z[1] - mean * self.C[1], sigma, h) / n
        var = (gauss(self.I2, sigma, h) / n - (gauss(self.I, sigma, h) / n) ** 2).clamp(min=1.0)
        size = torch.sqrt(re * re + im * im)
        k = (size / torch.sqrt(var) * 2**0.5).clamp(0, 1)
        size = size.clamp(min=1e-9)
        return re / size * k, im / size * k, k


def ct_share(solver, ct):
    """Share of the papyrus cells that lie in a CT tile (192 voxels a side)"""
    grid, seen = solver.grid, torch.zeros(solver.mask.shape, dtype=torch.bool)
    for origin in ct.origins:
        first = np.round((origin - grid.lo) / grid.h).astype(int)
        last = first + (192 / grid.h).astype(int)
        seen[tuple(slice(max(a, 0), max(b, 0)) for a, b in zip(first, last))] = True
    inside = solver.mask.cpu()
    return float((seen & inside).sum() / inside.sum().clamp(min=1))


def part_size(n, margin, cells):
    """(layers, rows) to work on at once: with the margins that the blur needs they hold at most `cells`, and as little as
    possible is computed twice"""
    best = (np.inf, 1, max(1, -(-n[1] // 8)))
    for strips in range(1, 9):
        rows = -(-n[1] // strips)
        wide = min(n[1], rows + 2 * margin[1]) if strips > 1 else n[1]
        layers = int(min(64, cells / (wide * n[2]) - 2 * margin[0]))
        if layers >= 1:
            best = min(best, ((1 + 2 * margin[0] / layers) * wide * strips, layers, rows))
    return best[1:]


@torch.no_grad()
def lock_in(solver, ct, scales, device, layers=None, rows=None):
    """For every (sigma, contrast sigma): re, im, coherence over the whole grid (half, in main memory). re and im only for
    the last scale, None before."""
    grid, n = solver.grid, [int(v) for v in solver.grid.n]
    margin = [int(np.ceil(3 * max(max(s) for s in scales) / h)) for h in grid.h]
    fit = part_size(n, margin, min(0.8 * free_memory(device) / BYTES, 1e8))
    layers, rows = layers or fit[0], rows or fit[1]
    out = [[torch.zeros(n, dtype=torch.half) if i == 2 or s == scales[-1] else None for i in range(3)] for s in scales]
    corner, size = (ct.origins - grid.lo) / grid.h, 192 / grid.h
    for a in range(0, n[0], layers):
        for c in range(0, n[1], rows):
            b, d = min(a + layers, n[0]), min(c + rows, n[1])
            a0, b0, c0, d0 = max(0, a - margin[0]), min(n[0], b + margin[0]), max(0, c - margin[1]), min(n[1], d + margin[1])
            steps = [(e, min(e + solver.slab, b0)) for e in range(a0, b0, solver.slab)]
            R = torch.cat([solver.gradient(*e)[:, :, c0:d0].half() for e in steps], 1)
            lo, mask = grid.lo + np.array([a0, c0, 0]) * grid.h, solver.mask[a0:b0, c0:d0].to(device)
            part = Demodulator(SimpleNamespace(h=grid.h, lo=lo, W=solver.W[a0:b0, c0:d0], R=R, mask=mask), device)
            del R
            touches = (corner[:, :2] + size[:2] > [a0, c0]) & (corner[:, :2] < [b0, d0])
            for i in np.flatnonzero(touches.all(1)):
                part.add(ct.origins[i], ct[i])
            for o, scale in zip(out, scales):
                for whole, v in zip(o, part.result(*scale)):
                    if whole is not None:
                        whole[a:b, c:d] = v[a - a0 : b - a0, c - c0 : d - c0].half().cpu()
            del part
    return out
