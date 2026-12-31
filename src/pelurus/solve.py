"""From the phase gradients of many small tiles to one continuous winding field W over a block of a scroll.

    minimise over W   sum_cells  w * price(n . (grad W - G))  +  stiffness * | (grad W)_along_sheet - T |

    G  gradient of the network's phase, taken inside one tile (never across tiles)
    n  normal of the sheets, from the same gradients smoothed over 12 voxels, oriented so that n . G > 0
    T  along-sheet part of G where G leans less than `max_tilt` from n, else 0
    price(r) = `price` * r for r > 0 (more windings than the tile read), -r for r < 0 (fewer)

The problem is convex. It is solved with ADMM: a Poisson equation by FFT for W, and a closed-form step per cell for
the two absolute values. Papyrus is where some tile has a reading; everywhere else the gradient is free, so the count
passes through gaps only by way of the papyrus around them. The air around the roll is no papyrus, whatever the
network reads there (air.py). W is multivalued around the axis: on the cut (the half
plane theta = +-pi) it jumps by one winding, which `Grid.jump` adds to every forward difference that crosses it.
"""
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F

TAU = 2 * np.pi

def free_memory(device):
    """Bytes that are free on the card; the processor's own memory is not looked at"""
    if torch.device(device).type != "cuda":
        return float("inf")
    torch.cuda.empty_cache()
    return torch.cuda.mem_get_info(torch.device(device))[0]


def pick_device(name=None):
    """The device that was asked for ("cuda", "cuda:1", "cpu"), else the graphics card, else the processor"""
    return name or ("cuda" if torch.cuda.is_available() else "cpu")


@dataclass
class Settings:
    price: float = 0.5  # cost of one winding more than read, relative to one winding fewer
    stiffness: float = 16.0  # lambda, the price of a change along the sheet
    max_tilt: float = 20.0  # degrees
    normal_sigma: float = 12.0  # voxels
    weight_sigma: float = 16.0  # voxels, CT coherence that weighs the readings in the second round
    contrast_sigma: float = 32.0  # voxels, local mean brightness that is taken off the CT
    lockin_sigma: float = 48.0  # voxels, the wider CT coherence, by which `pelurus choose` ranks fields
    weight_power: float = 2.0  # 0 = one round without CT weights
    iterations: int = 150
    keep_air: bool = False  # also read the air that a masked scan holds around the roll
    cell: tuple = (8, 4, 4)  # voxels, z y x


def fft_size(n):
    """The smallest size >= n without prime factors above 7."""
    while True:
        m = n
        for p in (2, 3, 5, 7):
            while m % p == 0:
                m //= p
        if m == 1:
            return n
        n += 1


def resample(f, q):
    """Trilinear values of the array f on the lattice q (three coordinate lists); NaN spreads to every value that it has a part in."""
    for k in range(3):
        i = np.clip(np.floor(q[k]).astype(int), 0, f.shape[k] - 2)
        t = (q[k] - i).astype(np.float32).clip(0, 1).reshape([-1 if d == k else 1 for d in range(3)])
        a, b = np.take(f, i, k), np.take(f, i + 1, k)
        f = np.where(t == 0, a, np.where(t == 1, b, a * (1 - t) + b * t))
    return f


class Grid:
    """Cells of h voxels from the corner lo; cell i covers lo + i h .. lo + (i + 1) h - 1."""

    def __init__(self, lo, hi, h, umbilicus, sense):
        self.h, self.lo = np.array(h, float), np.array(lo, float)
        self.offset = (self.h - 1) / 2
        self.n = np.array([fft_size(int(np.ceil((b - a) / s)) + 1) for a, b, s in zip(self.lo, hi, self.h)])
        self.umbilicus, self.sense = umbilicus, sense
        self._axes()

    def _axes(self):
        self.axis = [self.lo[k] + self.offset[k] + self.h[k] * np.arange(self.n[k]) for k in range(3)]
        self.centre = self.umbilicus(self.axis[0])

    def angle(self, a, b, device):
        """theta of the cells of the layers a..b-1 (b may be n + 1: the grid is periodic for the FFT)."""
        c = torch.as_tensor(self.centre[np.arange(a, b) % self.n[0]], device=device)
        y, x = (torch.as_tensor(self.axis[k], device=device) for k in (1, 2))
        return torch.atan2(y[None, :, None] - c[:, 0, None, None], x[None, None, :] - c[:, 1, None, None]).float()

    def radius(self, a, b, device):
        """The distance of the cells of the layers a..b-1 from the axis, in voxels"""
        c = torch.as_tensor(self.centre[a:b], device=device)
        y, x = (torch.as_tensor(self.axis[k], device=device) for k in (1, 2))
        return torch.hypot(y[None, :, None] - c[:, 0, None, None], x[None, None, :] - c[:, 1, None, None]).float()

    def difference(self, W, a, b):
        """Forward differences of W in windings per voxel, for the layers a..b-1."""
        return self.forward(W[torch.arange(a, b + 1, device=W.device) % int(self.n[0])])

    def forward(self, w):
        """Forward differences of all layers of w but the last"""
        return torch.stack(
            [
                (w[1:] - w[:-1]) / float(self.h[0]),
                (torch.roll(w[:-1], -1, 1) - w[:-1]) / float(self.h[1]),
                (torch.roll(w[:-1], -1, 2) - w[:-1]) / float(self.h[2]),
            ]
        )

    def jump(self, a, b, device):
        """What the cut adds to these differences: a sheet that crosses it with growing theta gains `sense`."""
        t = self.angle(a, b + 1, device)
        d = [t[1:] - t[:-1], torch.roll(t[:-1], -1, 1) - t[:-1], torch.roll(t[:-1], -1, 2) - t[:-1]]
        return torch.stack([-self.sense * torch.round(d[k] / TAU) / float(self.h[k]) for k in range(3)])


def tile_gradients(grid, readings):
    """Phase gradient per cell, from the tile in which the cell lies deepest. float16 (3, *n), NaN without a reading."""
    G, depth = np.full((3, *grid.n), np.nan, np.float16), np.zeros(grid.n, np.uint8)
    side, ax = readings.side, grid.axis
    for i in range(len(readings)):
        o = readings.origins[i]
        a = np.ceil((o - grid.lo - grid.offset) / grid.h + 0.01).astype(int).clip(0)
        e = np.minimum(np.floor((o + side - 1 - grid.lo - grid.offset) / grid.h).astype(int) + 1, grid.n)
        if (e - a < 2).any():
            continue
        at = [(ax[k][a[k] : e[k]] - o[k] + 0.5) / readings.cell[k] - 0.5 for k in range(3)]
        f = resample(readings.phase(i) * readings.sign[i], at).astype(np.float32)
        f0 = f[:-1, :-1, :-1]
        d = np.stack([(f[1:, :-1, :-1] - f0) / grid.h[0], (f[:-1, 1:, :-1] - f0) / grid.h[1], (f[:-1, :-1, 1:] - f0) / grid.h[2]])
        rim = [np.minimum(ax[k][a[k] : e[k] - 1] - o[k], o[k] + side - 1 - grid.h[k] - ax[k][a[k] : e[k] - 1]) for k in range(3)]
        deep = np.minimum(np.minimum(rim[0][:, None, None], rim[1][None, :, None]), rim[2][None, None, :])
        deep = deep.clip(0, 250).astype(np.uint8) + 1
        deep[~np.isfinite(d).all(0)] = 0
        box = tuple(slice(a[k], e[k] - 1) for k in range(3))
        better = deep > depth[box]
        depth[box][better] = deep[better]
        for k in range(3):
            G[k][box][better] = d[k][better]
    return torch.from_numpy(G)


def box_blur(x, sigma, h):
    """Two passes of a running mean of radius sigma along every axis."""
    for k in range(3):
        r = int(round(sigma / h[k]))
        if r >= 1:
            kernel, pad = [1, 1, 1], [0, 0, 0]
            kernel[k], pad[k] = 2 * r + 1, r
            for _ in range(2):
                x = F.avg_pool3d(x[None, None], kernel, 1, pad)[0, 0]
    return x


PAIRS = ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))


@torch.no_grad()
def sheet_normals(grid, G, sigma, device, slab=48):
    """Main axis of the smoothed structure tensor of the unit gradients. int8 (3, *n) and the mask of its support."""
    N, margin = int(grid.n[0]), 2 * int(round(sigma / grid.h[0])) + 1
    normal, support = torch.zeros((3, *grid.n), dtype=torch.int8), torch.zeros(tuple(grid.n), dtype=torch.bool)
    for a in range(0, N, slab):
        b = min(a + slab, N)
        a0, b0 = max(0, a - margin), min(N, b + margin)
        g = G[:, a0:b0].to(device).float()
        ok = torch.isfinite(g[0]).float()
        g = torch.nan_to_num(g)
        g = g / g.norm(dim=0).clamp(min=1e-6) * ok
        J = torch.stack([box_blur(g[i] * g[j], sigma, grid.h) for i, j in PAIRS])
        w = box_blur(ok, sigma, grid.h)
        J = J / w.clamp(min=1e-3)
        times = lambda v: torch.stack(
            [J[0] * v[0] + J[3] * v[1] + J[4] * v[2], J[3] * v[0] + J[1] * v[1] + J[5] * v[2], J[4] * v[0] + J[5] * v[1] + J[2] * v[2]]
        )
        v = torch.ones(3, *J.shape[1:], device=device) * torch.tensor([0.1, 0.7, 0.7], device=device).view(3, 1, 1, 1)
        for _ in range(30):  # power iteration
            v = times(v)
            v = v / v.norm(dim=0).clamp(min=1e-9)
        keep = slice(a - a0, b - a0)
        normal[:, a:b] = torch.round(127 * v[:, keep]).to(torch.int8).cpu()
        support[a:b] = (w[keep] > 0.02).cpu()
    return normal, support


class Solver:
    """ADMM with one state per cell, Y: its closed-form step gives the gradient R of the field, and Y - R is the dual.

    W and its spectrum take turns in one buffer of 4 bytes a cell. Y and the weight take 8 more and the readings 10. What does
    not fit on the card stays in main memory and passes through it in slabs, so that a whole scroll can be one problem.
    """

    def __init__(self, grid, G, normal, support, settings, device="cuda", room=None):
        self.grid, self.settings, self.device = grid, settings, device
        N, ny, nx = (int(k) for k in grid.n)
        self.slab = int(np.clip(1.2e9 / (110 * ny * nx), 4, 48))
        cells, room = N * ny * nx, free_memory(device) if room is None else room
        slab, chunk = self.slab * ny * nx, min(1e9, 4 * cells)
        work = max(160 * slab, 110 * slab + 4.5 * chunk) + 2e8  # `poisson` holds 3.5 chunks, its FFT one more, `run` its last slab
        near = lambda bytes_: device if bytes_ * cells + work < room else "cpu"
        self.place, readings = near(12), near(22)  # W 4, Y 6, weight 2; G 6, normal 3, support 1
        self.G, self.normal, self.support = G.to(readings), normal.to(readings), support.to(readings)
        self.weight = None  # per cell, mean 1
        self.mask = torch.zeros((N, ny, nx), dtype=torch.bool)
        self.tilt = float(np.tan(np.radians(settings.max_tilt)))
        f = [torch.fft.fftfreq(k, device=device, dtype=torch.float64) for k in (N, ny)]
        f.append(torch.fft.rfftfreq(nx, device=device, dtype=torch.float64))
        self.eigen = [((2 - 2 * torch.cos(TAU * f[k])) / grid.h[k] ** 2).float() for k in range(3)]
        self.spectrum = torch.zeros((N, ny, nx // 2 + 1), dtype=torch.complex64, device=device)
        self.W = torch.view_as_real(self.spectrum).view(N, ny, 2 * (nx // 2 + 1))[:, :, :nx]  # the same memory

    def slabs(self):
        N = int(self.grid.n[0])
        return [(a, min(a + self.slab, N)) for a in range(0, N, self.slab)]

    def terms(self, a, b):
        """normal, reading along it (>= 0), along-sheet target, weight and mask of the layers a..b-1"""
        n = self.normal[:, a:b].to(self.device).float() / 127
        n = n / n.norm(dim=0).clamp(min=1e-6)
        G = self.G[:, a:b].to(self.device).float()
        inside = torch.isfinite(G[0]) & self.support[a:b].to(self.device)
        G = torch.nan_to_num(G)
        across = (G * n).sum(0)
        along = G - across * n
        del G
        T = torch.where(inside & (along.norm(dim=0) / across.abs().clamp(min=1e-4) < self.tilt), along, torch.zeros_like(along))
        across = torch.where(inside, across, 0 * across)
        w = inside.float() if self.weight is None else self.weight[a:b].to(self.device).float() * inside
        mask = inside.clone()
        if b == self.grid.n[0]:
            mask[-1] = False
        mask[:, -1] = False
        mask[:, :, -1] = False
        out = torch.where(across * w < 0, -1.0, 1.0)
        return n * out, across * out, T, w, mask

    def step(self, Y, n, g, T, w, mask, tau):
        """The gradient that costs least near Y: a shifted soft threshold along n, a shrinkage towards T along the sheet"""
        yn = (Y * n).sum(0)
        x, w = yn - g, w * tau
        vn = g + (x - self.settings.price * w).clamp(min=0) - (-x - w).clamp(min=0)
        E = Y - yn * n - T
        E *= (1 - self.settings.stiffness * tau / E.norm(dim=0).clamp(min=1e-9)).clamp(min=0)
        return torch.where(mask, vn * n + T + E, Y)

    def gradient(self, a, b):
        """Differences of W without the jump of the cut, 0 outside the papyrus, for the layers a..b-1"""
        d = self.grid.difference(self.W, a, b) - self.grid.jump(a, b, self.device)
        return d * self.mask[a:b].to(self.device)

    def poisson(self):
        """W = argmin | grad W - P |^2, from the transformed divergence of P that `spread` left in the buffer"""
        N, ny, columns = self.spectrum.shape
        chunk = max(1, int(1e9 / (8 * N * columns)))
        for j in range(0, ny, chunk):
            q = torch.fft.fft(self.spectrum[:, j : j + chunk], dim=0)
            e = self.eigen[0][:, None, None] + self.eigen[1][None, j : j + chunk, None] + self.eigen[2][None, None, :]
            if j == 0:
                e[0, 0, 0] = 1.0
            self.spectrum[:, j : j + chunk] = torch.fft.ifft(q / e, dim=0)
        for a, b in self.slabs():
            self.W[a:b] = torch.fft.irfft2(self.spectrum[a:b], s=self.W.shape[1:])

    def spread(self, a, b, P, before):
        """The divergence of P in the layers a..b-1, transformed along y and x. `before` is the z part of layer a - 1."""
        h, q = [float(v) for v in self.grid.h], -P[0] / float(self.grid.h[0])
        q[1:] += P[0][:-1] / h[0]
        if before is not None:
            q[0] += before / h[0]
        for k in (1, 2):
            q += (torch.roll(P[k], 1, k) - P[k]) / h[k]
        self.spectrum[a:b] = torch.fft.rfft2(q)
        if b == len(self.spectrum):  # the grid is periodic
            self.spectrum[0] += torch.fft.rfft2(P[0][-1] / h[0])
        return P[0][-1].clone()

    @torch.no_grad()
    def run(self, iterations=None, tau=0.01, relax=1.7, say=None):
        iterations = iterations or self.settings.iterations
        self.Y, before = torch.zeros((3, *self.mask.shape), dtype=torch.half, device=self.place), None
        for a, b in self.slabs():  # start from the readings themselves
            n, g, T, w, mask = self.terms(a, b)
            R = (g * n + T) * mask
            self.Y[:, a:b], self.mask[a:b] = R.half().to(self.place), mask.cpu()
            before = self.spread(a, b, self.grid.jump(a, b, self.device) + R, before)
        for i in range(iterations):
            self.poisson()
            first, before = self.W[0].clone(), None
            for a, b in self.slabs():
                after = first if b == len(self.W) else self.W[b]
                jump = self.grid.jump(a, b, self.device)
                d = self.grid.forward(torch.cat([self.W[a:b], after[None]])) - jump
                terms = self.terms(a, b)
                Y = self.Y[:, a:b].to(self.device).float()
                Y += relax * (d - self.step(Y, *terms, tau))
                del d
                self.Y[:, a:b] = Y.half().to(self.place)
                if i < iterations - 1:  # the last field stays in the buffer
                    before = self.spread(a, b, jump + 2 * self.step(Y, *terms, tau) - Y, before)
        return self.W


def solve(readings, ct, umbilicus, sense, settings=None, device=None, say=print):
    """readings -> (solver with the field, CT coherence at two scales) in two rounds; see lockin.py for the weights of the
    second one."""
    from .air import Air
    from .lockin import ct_share, lock_in

    s, device = settings or Settings(), pick_device(device)
    lo, hi = readings.origins.min(0), (readings.origins + readings.side).max(0)
    umbilicus.must_lie_in(lo, hi)
    if not ((ct.origins + 192 > lo) & (ct.origins < hi)).all(1).any():
        raise ValueError(
            f"{ct.folder} has no CT tile in z {lo[0]}-{hi[0]}, and the coherence needs the scan at its own size. "
            "Give --ct, a folder in which `read` stored these slices"
        )
    grid = Grid(lo, hi, s.cell, umbilicus, sense)
    cells = np.prod(grid.n) / 1e6
    say(f"{len(readings)} tiles cover z {lo[0]}-{hi[0]}; grid {grid.n.tolist()}, {cells:.1f} million cells", flush=True)
    if not s.keep_air:
        air = Air(ct)
        readings.leave_out(air)
        say(f"{100 * air.share:.0f} % of the scan inside its mask is air around the roll: what was read there is dropped", flush=True)
    G = tile_gradients(grid, readings)
    layers = int(np.clip(3e9 / (80 * grid.n[1] * grid.n[2]) - 10, 4, 48))  # at once; 80 bytes a cell, and 5 layers more on either side
    solver = Solver(grid, G, *sheet_normals(grid, G, s.normal_sigma, device, layers), s, device)
    del G
    where = f"the solver keeps its state on {solver.place} and the readings on {solver.G.device}"
    say(f"{where}, and works in slabs of {solver.slab} layers", flush=True)
    solver.run()
    share = ct_share(solver, ct)
    if share < 0.98:
        say(f"warning: only {100 * share:.0f} % of the papyrus has CT; elsewhere the coherence is 0", flush=True)
    if s.weight_power:
        solver.Y = None
        k = lock_in(solver, ct, [(s.weight_sigma, s.contrast_sigma)], device)[0][2]
        mean = lambda v: sum(float(a[m].double().sum()) for a, m in zip(v, solver.mask)) / int(solver.mask.sum())
        level = mean(k)
        for layer in k:
            layer.copy_((layer.float() / level).clamp(0.05, 3) ** s.weight_power)
        k /= mean(k)
        solver.weight = k.to(solver.place)
        say(f"round 1: CT coherence {level:.3f}", flush=True)
        solver.run()
    solver.Y = solver.G = solver.normal = solver.support = solver.weight = None
    if torch.device(device).type == "cuda":
        torch.cuda.empty_cache()
    return solver, lock_in(solver, ct, [(s.weight_sigma, s.contrast_sigma), (s.lockin_sigma, s.contrast_sigma)], device)
