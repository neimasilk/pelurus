"""The inputs of both arms of our comparison with villa's spiral fitter, for a window of a scroll.

    python window_inputs.py edge READING --umbilicus umbilicus.json --z 5904 6720 --out edge.npz
    python window_inputs.py normals READING --z 5904 6720 --out normals.npz
    python window_inputs.py rays READING --field FIELD.npz --umbilicus umbilicus.json --z 5904 6720 --out rays

READING is a folder written by `pelurus read` without --enlarge. FIELD.npz is a field that `pelurus solve` made of these
slices or of a longer block around them. fit_window.py takes the results. No surface, no label and nobody's winding numbers are
read here.

    edge      where the papyrus ends, from the CT alone. The fitter leaves out pairs of crossings that lie beyond.
              z (middles of blocks of about 64 slices), theta (360 angles in radians), r (blocks, angles) in voxels
    normals   which way the sheets face, from the CT alone (a structure tensor), for the fitter's direction loss.
              lo (z, y, x of the first node), cell (voxels from node to node), normal (3, Z, Y, X) = 127 * unit vector in z, y, x
              with a free sign, coherence (Z, Y, X) = 255 * (l1 - l2) / (l1 + l2) * share of papyrus, with l1 and l2 the two
              largest eigenvalues of the tensor; 0 = not measured
    rays      the only input in which the arms differ: rays with counted crossings, read on the same random lines and stored
              in the format of villa's fitter (`winding_inference_crossings`, version 1)
              OUT/model   straight from the network: the phase of single tiles, counted on from tile to tile along a line.
                          This is our own way of reading the network, not the one by which the team makes its stores
              OUT/field   from the solved field

A tile counts if it starts in the window and reaches more than 60 slices into it. The window may be a part of the reading and of
the field. Ours were the slices 4896-5712, 5904-6720 and 7056-7872 of PHerc. 139, and `pelurus read` with --z 4608 5808,
5904 6816 and 6912 8112 puts the layers of tiles where they were in our readings. The default numbers of lines are those of
these windows. The slabs of 192 slices had --flat 33000 --tilted 29000, a reading of their own and the field of the block around
them; README.md lists the blocks.

One thing cannot be made again with this script: the rays from the model in those slabs. They were read from phases in cells of 2
voxels, before `pelurus read` averages them over 8 x 4 x 4. In the windows of 816 slices they were read as here.

Needs numpy, scipy, torch and the package `pelurus` of this repository. It runs on the processor. Side by side on four cores,
816 slices took 30 minutes for the normals, 55 for the rays from the model and 40 for those from the field.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

import numpy as np
import torch
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components, minimum_spanning_tree

from pelurus.field import Field
from pelurus.rays import crossings, write_store
from pelurus.tiles import SIDE, CtTiles, Readings
from pelurus.umbilicus import Umbilicus

TAU = 2 * np.pi
CELLS = SIDE // 2  # cells of 2 voxels along the side of a CT tile
INTO = 60  # slices that a tile must reach into the window
RADIAL, EVERY = 360, 8  # lines from the axis outwards, in every 8th slice
REACH = 1400.0  # voxels that the other lines run to either side of their random point
GAP = 4  # steps from one sample with papyrus to the next; if there are more, the line is broken
BATCH = 3000  # lines at a time, as in our runs; it touches a few rays, see count_from_tiles


class CentreLine(Umbilicus):
    """The umbilicus as villa's fitter reads it: in single precision, which moves it by about 1e-4 voxels. With it the files come
    out as we used them, to the last bit."""

    def __init__(self, path):
        super().__init__(path)
        self.line = interp1d(self.z.astype(np.float32), self.yx.astype(np.float32), axis=0, fill_value="extrapolate")

    def __call__(self, z):
        return self.line(z)


def whole_tiles(z):
    """The slices that hold every tile of the window z from end to end, as `Readings` and `CtTiles.within` ask for them"""
    return z[0], z[1] - INTO + SIDE - 1


def ct_tiles(folder, z):
    """Origins and files of the CT tiles of the window"""
    tiles = CtTiles(folder).within(*whole_tiles(z))
    if not tiles.names:
        raise SystemExit(f"{folder}/ct holds no tile of the slices {z[0]}-{z[1]}")
    return tiles.origins, [f"{folder}/ct/{name}.npy" for name in tiles.names]


# ---------------------------------------------------------------------------------------------------------------- edge


def papyrus_points(folder, z, trials=1500, bright=60):
    """Random places in the CT that are brighter than `bright` (of 255)"""
    r, points = np.random.default_rng(0), []
    for origin, file in zip(*ct_tiles(folder, z)):
        ct, cell = np.load(file), r.integers(0, CELLS, (trials, 3))
        points.append(origin + 2 * cell[ct[tuple(cell.T)] > bright] + 0.5)
    points = np.concatenate(points)
    return points[(points[:, 0] >= z[0]) & (points[:, 0] < z[1])]


def outer_edge(points, umbilicus, z, block=64, angles=360, core=300.0, gap=100.0, flake=0.08, margin=20.0):
    """Radius of the outermost papyrus, per block of slices and per degree: middles of the blocks, angles, radius[block, angle].

    An angle sees the points within 1.5 degrees of it that lie more than `core` voxels from the axis. Loose flakes do not
    count: where more than `gap` voxels are empty and less than the share `flake` of the points lies further out, the edge is
    the last point before that gap. A running median over 7 degrees and `margin` voxels, about one winding, finish it.

    This is the edge of the papyrus, not a winding: a broken outer sheet lets it run across dozens of them. So it may tell
    the fitter which pairs of crossings to use, but the fitter must not pull one winding onto it (loss_weight_shell_outer = 0).
    """
    d = points[:, 1:] - umbilicus(points[:, 0])
    radius, angle = np.hypot(d[:, 0], d[:, 1]), np.degrees(np.arctan2(d[:, 0], d[:, 1])) % 360
    blocks, width = max(1, int(round((z[1] - z[0]) / block))), 360 / angles
    limit, edge = np.linspace(z[0], z[1], blocks + 1), np.full((blocks, angles), np.nan)
    for b in range(blocks):
        here = (points[:, 0] >= limit[b]) & (points[:, 0] < limit[b + 1])
        r, t = radius[here], angle[here]
        for a in range(angles):
            near = np.sort(r[np.abs((t - (a + 0.5) * width + 180) % 360 - 180) < 1.5])
            near = near[near > core]
            if len(near) < 3:
                continue
            gaps = np.flatnonzero(np.diff(near) > gap)
            gaps = gaps[len(near) - 1 - gaps < flake * len(near)]
            edge[b, a] = near[gaps[0]] if len(gaps) else near[-1]
        known = np.flatnonzero(np.isfinite(edge[b]))
        if not len(known):
            raise SystemExit(f"no papyrus in the slices {limit[b]:.0f}-{limit[b + 1]:.0f}")
        edge[b] = np.interp(np.arange(angles), np.r_[known - angles, known, known + angles], np.tile(edge[b, known], 3))
        edge[b] = np.median([np.roll(edge[b], k) for k in range(-3, 4)], axis=0)
    return 0.5 * (limit[1:] + limit[:-1]), (np.arange(angles) + 0.5) * np.radians(width), edge + margin


# ------------------------------------------------------------------------------------------------------------- normals

AXES = ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))  # the six entries of a symmetric tensor over z, y, x


def tile_tensor(file, origin, lo, step, fine=1.0, wide=4.0):
    """Structure tensor of one CT tile at the nodes lo + step * k inside it.

    Returns the box of nodes, the six sums, the share of papyrus and the weight, which falls off towards the rim of the tile and
    is multiplied into the others. `fine` (gradient) and `wide` (average) are the sigmas in cells of 2 voxels.
    """
    ct = np.load(file).astype(np.float32)
    papyrus = (ct > 0).astype(np.float32)
    around = gaussian_filter(ct * papyrus, 3.0) / np.maximum(gaussian_filter(papyrus, 3.0), 1e-3)
    ct = np.where(papyrus > 0, ct, around)  # so that the border to the air is no slope
    slope = [gaussian_filter(ct, fine, order=tuple(int(k == axis) for k in range(3))) for axis in range(3)]
    share = gaussian_filter(papyrus, wide)
    first = np.ceil((origin - lo) / step).astype(int)
    last = np.floor((origin + SIDE - 1 - lo) / step).astype(int) + 1
    at = [((np.arange(first[k], last[k]) * step + lo[k] - origin[k] + 0.5) / 2 - 0.5) for k in range(3)]
    cell = np.ix_(*[np.clip(np.round(u).astype(int), 0, CELLS - 1) for u in at])
    rim = [np.minimum(u, CELLS - 1 - u).clip(0, 24) / 24 + 0.02 for u in at]
    weight = rim[0][:, None, None] * rim[1][None, :, None] * rim[2][None, None, :]
    sums = [gaussian_filter(slope[p] * slope[q] * papyrus, wide)[cell] * weight for p, q in AXES]
    return tuple(slice(a, b) for a, b in zip(first, last)), sums, share[cell] * weight, weight


def sheet_normals(origins, files, step=8, threads=4, least=0.3, batch=200000, say=print):
    """Direction in which the CT changes most, on one grid for all tiles: origin of the grid, normals, coherence.

    Nodes with less than the share `least` of papyrus around them stay 0.
    """
    lo = origins.min(0) // step * step
    n = ((origins.max(0) + SIDE - lo) / step).astype(int) + 1
    sums, share, weight = np.zeros((6, *n), np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)
    with ThreadPoolExecutor(threads) as pool:
        for i, (box, s, p, w) in enumerate(pool.map(lambda f, o: tile_tensor(f, o, lo, step), files, origins)):
            for k in range(6):
                sums[(k, *box)] += s[k]
            share[box] += p
            weight[box] += w
            if i % 100 == 0:
                say(f"CT tile {i + 1} of {len(files)}", flush=True)
    share /= np.maximum(weight, 1e-6)
    known = share > least
    tensor = np.zeros((known.sum(), 3, 3), np.float32)
    for k, (p, q) in enumerate(AXES):
        tensor[:, p, q] = tensor[:, q, p] = sums[k][known]
    unit, clear = np.zeros((len(tensor), 3), np.float32), np.zeros(len(tensor), np.float32)
    for j in range(0, len(tensor), batch):
        size, direction = np.linalg.eigh(tensor[j : j + batch])  # from small to large
        unit[j : j + batch] = direction[:, :, 2]
        clear[j : j + batch] = (size[:, 2] - size[:, 1]) / np.maximum(size[:, 2] + size[:, 1], 1e-9)
    normal, coherence = np.zeros((3, *n), np.int8), np.zeros(n, np.uint8)
    for k in range(3):
        normal[k][known] = np.round(127 * unit[:, k]).astype(np.int8)
    coherence[known] = np.round(255 * clear * np.clip(share[known], 0, 1)).astype(np.uint8)
    return lo, normal, coherence


# ---------------------------------------------------------------------------------------------------------------- rays


class Lines(NamedTuple):
    """Lines that are looked at every voxel, at the points origin + t * step for t = first, first + 1 .. last"""

    origin: np.ndarray  # (n, 3), z y x
    step: np.ndarray  # (n, 3), of length 1 within the slice; a tilted line climbs besides
    first: np.ndarray
    last: np.ndarray


def random_lines(tiles, umbilicus, z, flat, tilted, seed=1):
    """Three kinds of lines through the window: from the axis outwards, one per degree in every 8th slice; `flat` ones that stay
    in their slice; `tilted` ones that leave it by up to 45 degrees. The last two pass through random points of random tiles,
    up to 90 degrees off the way outwards. Lines beside the axis tie the angles to each other, tilted ones the slices."""
    r, kinds = np.random.default_rng(seed), []
    middle = tiles + SIDE / 2
    far = np.hypot(*(np.abs(middle[:, 1:] - umbilicus(middle[:, 0])).max(0) + SIDE / 2))
    for slice_ in np.arange(z[0] + EVERY / 2, z[1], EVERY):
        angle = (np.arange(RADIAL) + r.uniform()) * TAU / RADIAL
        origin = np.tile(np.r_[slice_, umbilicus(np.array([slice_]))[0]], (RADIAL, 1))
        kinds.append((origin, np.zeros(RADIAL), angle, np.zeros(RADIAL), np.full(RADIAL, far)))
    for n, leaves in ((flat, False), (tilted, True)):
        origin = tiles[r.integers(len(tiles), size=n)] + r.uniform(8, SIDE - 8, (n, 3))
        origin[:, 0] = np.clip(origin[:, 0], z[0] + 4, z[1] - 4)
        angle = umbilicus.angle(origin) + np.radians(r.uniform(-90, 90, n))
        climb = np.tan(np.radians(r.uniform(-45, 45, n))) if leaves else np.zeros(n)
        kinds.append((origin, climb, angle, np.full(n, -REACH), np.full(n, REACH)))
    origin, climb, angle, first, last = (np.concatenate(v) for v in zip(*kinds))
    with np.errstate(divide="ignore", invalid="ignore"):
        bottom, top = (z[0] + 1 - origin[:, 0]) / climb, (z[1] - 2 - origin[:, 0]) / climb
    first = np.where(climb != 0, np.maximum(first, np.minimum(bottom, top)), first)
    last = np.where(climb != 0, np.minimum(last, np.maximum(bottom, top)), last)
    return Lines(origin, np.c_[climb, np.sin(angle), np.cos(angle)], np.ceil(first), np.floor(last))


def samples(lines, a, b):
    """All points of the lines a..b-1: number of the line, t, and place in z, y, x"""
    number = np.arange(a, min(b, len(lines.origin)))
    many = (lines.last[number] - lines.first[number] + 1).clip(min=0).astype(int)
    line = np.repeat(number, many)
    t = lines.first[line] + np.arange(many.sum()) - np.repeat(np.cumsum(many) - many, many)
    return line, t, lines.origin[line] + t[:, None] * lines.step[line]


def by_value(v):
    """(value, places) for every value of an integer array"""
    order = np.argsort(v, kind="stable")
    ends = np.flatnonzero(np.diff(v[order], prepend=-2, append=-2)) if len(v) else []
    return [(int(v[order[a]]), order[a:b]) for a, b in zip(ends[:-1], ends[1:])]


def turns(v):
    """The angle of complex numbers, as a part of a full turn"""
    return np.angle(v) / TAU


class TilePhases:
    """The network's phase in every tile, made comparable between tiles.

    The network leaves the sign and the zero of the phase free in every tile. The sign is set so that the phase grows
    outwards (`Readings` does that). The zeros are made alike in the overlaps of neighbouring tiles, on the circle: whole numbers
    stay free. Then the CT tells at which phase the sheets are brightest; this is averaged over the tiles around and
    taken off, so that whole numbers lie on the middle of a sheet.
    """

    def __init__(self, readings, umbilicus):
        self.readings, self.origins, self.cell = readings, readings.origins, readings.cell
        n = len(readings)
        self.starts = [np.unique(self.origins[:, k]) for k in range(3)]
        self.number = np.full([len(s) for s in self.starts], -1)
        self.number[tuple(np.searchsorted(s, o) for s, o in zip(self.starts, self.origins.T))] = np.arange(n)
        self.zero, self.bright = np.zeros(n), np.zeros((n, 2, 2, 2))
        self.changes = self.broken = 0  # places where lines go from tile to tile, and how many of them could not be joined
        self.zero = turns(self._common_zeros(*self._steps()))
        self.bright = self._bright_phase(self._ct_phase())

    def at(self, i, x):
        """Phase of tile i at points x; NaN outside its papyrus"""
        q = (x - self.origins[i] + 0.5) / self.cell - 0.5
        phase = map_coordinates(self.readings.phase(i), q.T.astype(np.float32), order=1, mode="constant", cval=np.nan)
        u, bright = np.clip((x - self.origins[i]) / (SIDE - 1), 0, 1).T, 0
        for a, b, c in np.ndindex(2, 2, 2):  # known at the corners of the tile
            bright = bright + self.bright[i, a, b, c] * np.abs(1 - a - u[0]) * np.abs(1 - b - u[1]) * np.abs(1 - c - u[2])
        return phase * self.readings.sign[i] - self.zero[i] - bright

    def deepest(self, x, least=6.0):
        """The tile in which each point lies deepest, the last in z, y, x among equals; -1 if it is `least` voxels deep in none"""
        tile, depth = np.full(len(x), -1), np.full(len(x), -1.0)
        last = [np.searchsorted(s, x[:, k], side="right") - 1 for k, s in enumerate(self.starts)]
        most = [int((np.arange(len(s)) - np.searchsorted(s, s - SIDE, side="right")).max()) + 1 for s in self.starts]
        for back in np.ndindex(*most):
            place = [p - b for p, b in zip(last, back)]
            i = np.where(np.min(place, 0) >= 0, self.number[tuple(np.maximum(p, 0) for p in place)], -1)
            inside = x - self.origins[i]
            d = np.minimum(inside, SIDE - 1 - inside).min(1)
            better = (i >= 0) & (d >= least) & (d > depth)
            tile[better], depth[better] = i[better], d[better]
        return tile

    def _neighbours(self, least=0.1):
        """Pairs of tiles that share more than 8 voxels along every axis and a tenth of their volume"""
        for i, o in enumerate(self.origins):
            d = self.origins - o
            later = (d[:, 0] > 0) | (d[:, 0] == 0) & ((d[:, 1] > 0) | (d[:, 1] == 0) & (d[:, 2] > 0))
            shared = SIDE - np.abs(d)
            for j in np.flatnonzero(later & (shared > 8).all(1) & (np.prod(shared / SIDE, 1) >= least)):
                yield i, j

    def _steps(self, points=3000):
        """How far the phases of neighbours are apart in their overlap: i, j, weight, unit complex number"""
        r, steps = np.random.default_rng(0).uniform(0, 1, (points, 3)), []
        for i, j in self._neighbours():
            lo = np.maximum(self.origins[i], self.origins[j]) + 1.5 * self.cell
            hi = np.minimum(self.origins[i], self.origins[j]) + SIDE - 1 - 1.5 * self.cell
            x = lo + r * (hi - lo)
            d = self.at(j, x) - self.at(i, x)
            d = d[np.isfinite(d)]
            if len(d) >= 200:
                mean = np.exp(1j * TAU * d).mean()
                steps.append((i, j, abs(mean) ** 2 * np.sqrt(len(d)), np.exp(1j * TAU * turns(mean))))
        i, j, weight, step = zip(*steps) if steps else ((), (), (), ())
        return np.array(i, int), np.array(j, int), np.array(weight, float), np.array(step, complex)

    def _common_zeros(self, i, j, weight, step, rounds=400):
        """Unit complex numbers x with x[j] = x[i] * step as nearly as possible: first along the tree of the surest pairs, then
        by averaging over all neighbours, where a pair that is off by more than about a tenth of a turn counts little"""
        n = len(self.origins)
        tree = minimum_spanning_tree(coo_matrix((1 / (weight + 1e-9), (i, j)), (n, n)).tocsr())
        tree = tree + tree.T
        part = connected_components(tree, False)[1]
        between, x = {}, np.zeros(n, complex)
        for a, b, s in zip(i, j, step):
            between[a, b], between[b, a] = s, np.conj(s)
        for k in np.unique(part):
            root = np.flatnonzero(part == k)[0]
            order, before = breadth_first_order(tree, root, False)
            x[root] = 1
            for v in order[1:]:
                x[v] = x[before[v]] * between[before[v], v]
        for _ in range(rounds):
            w = weight / (1 + (turns(x[j] * np.conj(x[i]) * np.conj(step)) / 0.1) ** 2)
            y = np.zeros(n, complex)
            np.add.at(y, j, w * x[i] * step)
            np.add.at(y, i, w * x[j] * np.conj(step))
            x = 0.5 * x + 0.5 * np.where(np.abs(y) > 0, y / (np.abs(y) + 1e-12), x)
            x /= np.abs(x) + 1e-12
        return x

    def _ct_phase(self):
        """Per tile the correlation of the CT with exp(2 pi i phase): its angle is the phase of the bright sheets"""
        out, inner = np.zeros(len(self.origins), complex), (slice(1, 23), slice(1, 47), slice(1, 47))
        for i, o in enumerate(self.origins):
            ct = np.load(f"{self.readings.folder}/ct/{o[0]}_{o[1]}_{o[2]}.npy")
            ct = ct.reshape(24, 4, 48, 2, 48, 2).mean((1, 3, 5))[inner]
            phase = (self.readings.phase(i) * self.readings.sign[i] - self.zero[i])[inner]
            ok = np.isfinite(phase) & (ct > 0)
            if ok.sum() > 800:
                v = ct[ok]
                out[i] = (np.exp(1j * TAU * phase[ok]) * (v - v.mean())).mean() / (v.std() + 1e-6)
        return out

    def _bright_phase(self, ct_phase, sigma=120.0):
        """Phase of the bright sheets at the corners of every tile, averaged over the tiles around; no jumps within a tile"""
        middle, out = self.origins + (SIDE - 1) / 2, np.zeros((len(self.origins), 2, 2, 2))
        for i, o in enumerate(self.origins):
            at = np.r_[middle[i][None], o + np.array(list(np.ndindex(2, 2, 2))) * (SIDE - 1)]
            w = np.exp(-((at[:, None] - middle[None]) ** 2).sum(-1) / 2 / sigma**2)
            mean = (w * ct_phase[None]).sum(1)
            out[i] = (turns(mean[0]) + turns(mean[1:] * np.conj(mean[0]))).reshape(2, 2, 2)
        return out


def most_voted(place, number, n):
    """For each of n places the number with most votes (the largest among equals), and how many it has"""
    best, votes = np.zeros(n), np.zeros(n, int)
    key, count = np.unique(place * 4096 + number + 2048, return_counts=True)
    order = np.lexsort([count, key // 4096])
    key, count = key[order], count[order]
    last = np.flatnonzero(np.diff(key // 4096, append=-1))
    best[key[last] // 4096], votes[key[last] // 4096] = key[last] % 4096 - 2048, count[last]
    return best, votes


def count_from_tiles(phases, line, t, x, near=20, least=6, share=0.6):
    """Windings along lines from the phases of single tiles: line, t, count, and the first sample of every unbroken run.

    Each point is read in the tile in which it lies deepest. Where a line changes tile, up to `near` samples on either side are
    read in both tiles. The difference should be a whole number. A sample votes for one if it comes within a quarter of it, and
    the number with most votes is taken off from there on. Where fewer than `least` samples can be compared, or less than
    `share` of them voted for that number, the line is broken.

    At the end of a batch of lines the last sample votes several times (`clip`). About 1 in 500 of the lines that stand last in
    a batch comes out differently for it, so another BATCH gives a few other crossings. Our rays were made like this.
    """
    tile, phase = phases.deepest(x), np.full(len(x), np.nan, np.float32)
    for i, places in by_value(tile):
        if i >= 0:
            phase[places] = phases.at(i, x[places])
    line, t, x, tile, phase = (v[np.isfinite(phase)] for v in (line, t, x, tile, phase))
    if len(t) < 2:
        return line, t, phase, np.zeros(0, int)
    joined = (line[1:] == line[:-1]) & (t[1:] - t[:-1] <= GAP)
    change = np.flatnonzero(joined & (tile[1:] != tile[:-1]))  # the last sample in the old tile
    old, new = tile[change][:, None], tile[change + 1][:, None]
    away = np.arange(-near + 1, near + 1)
    s = (change[:, None] + away).clip(0, len(t) - 1)
    ok = (line[s] == line[change][:, None]) & (np.abs(t[s] - t[change][:, None]) <= near + 4)
    where, k = np.nonzero(ok & (tile[s] == np.where(away <= 0, old, new)))
    s, before = s[where, k], away[k] <= 0
    other, there = np.where(before, new[where, 0], old[where, 0]), np.full(len(s), np.nan)
    for i, places in by_value(other):
        there[places] = phases.at(i, x[s[places]])
    d = np.where(before, there - phase[s], phase[s] - there)  # new tile less old tile
    where, d = where[np.isfinite(d)], d[np.isfinite(d)]
    whole = np.round(d).astype(int)
    close = np.abs(d - whole) < 0.25
    best, votes = most_voted(where[close], whole[close], len(change))
    compared = np.bincount(where, minlength=len(change))
    good = (compared >= least) & (votes >= share * compared)
    phases.changes, phases.broken = phases.changes + len(good), phases.broken + int((~good).sum())
    start, step = np.r_[True, ~joined], np.zeros(len(t))
    start[change[~good] + 1], step[change[good] + 1] = True, -best[good]
    return line, t, phase + sum_since_start(step, start), np.flatnonzero(start)


def sum_since_start(step, start):
    """Running sum of `step`, begun again at every start"""
    total = np.cumsum(step)
    return total - total[start][np.cumsum(start) - 1]


@torch.no_grad()
def plain_value(field, angle, x, least=0.7):
    """W at points x and their angles. `angle` holds the angles of the cells.

    The mean of the cells around a point that hold papyrus, NaN where they weigh less than `least`. The rays of our tests were
    read like this. `Field` itself also uses the gradient in every cell and reaches further beyond the papyrus.
    """
    h, n, theta = torch.tensor(field.h), torch.tensor(field.n), torch.as_tensor(field.umbilicus.angle(x)).float()
    q = (torch.as_tensor(x) - torch.tensor(field.lo + field.offset)) / h
    below = torch.floor(q).long()
    part, total, weight = (q - below).float(), torch.zeros(len(x)), torch.zeros(len(x))
    for corner in range(8):
        up = torch.tensor([corner >> 2 & 1, corner >> 1 & 1, corner & 1])
        i = below + up
        inside = ((i >= 0) & (i < n)).all(1)
        i = tuple(torch.minimum(i.clamp(min=0), n - 1).T)
        w = torch.prod(torch.where(up.bool(), part, 1 - part), 1) * (inside & field.mask[i])
        total += w * (field.W[i] + field.sense * torch.round((angle[i] - theta) / TAU))
        weight += w
    value = torch.where(weight > least, total / weight.clamp(min=1e-6), torch.full_like(total, float("nan")))
    return value.numpy(), theta.numpy()


def count_from_field(field, angle, line, t, x):
    """Windings along lines from the solved field: line, t, count, and the first sample of every unbroken run"""
    value, theta = plain_value(field, angle, x)
    line, t, value, theta = (v[np.isfinite(value)] for v in (line, t, value, theta))
    if len(t) < 2:
        return line, t, value, np.zeros(0, int)
    start = np.r_[True, (line[1:] != line[:-1]) | (t[1:] - t[:-1] > GAP)]
    cut = np.round(np.diff(theta, prepend=theta[:1]) / TAU)  # W jumps by one where a line crosses theta = +-pi
    cut[start] = 0
    return line, t, value + field.sense * sum_since_start(cut, start), np.flatnonzero(start)


def store_rays(folder, lines, count, umbilicus, readings, shortest=40, fewest=4, say=print):
    """Follow all lines with `count` and store the crossings of every run that has at least `shortest` samples and `fewest`
    crossings. A ray is turned so that it ends further from the axis than it begins; its levels count from its first crossing."""
    rays = []
    for a in range(0, len(lines.origin), BATCH):
        line, t, value, first = count(*samples(lines, a, a + BATCH))
        for i, j in zip(first, np.r_[first[1:], len(t)]):
            if j - i < shortest:
                continue
            at, level = crossings(t[i:j], value[i:j])
            if len(at) < fewest:
                continue
            origin, step = lines.origin[line[i]], lines.step[line[i]]
            ends = origin + at[[0, -1], None] * step
            begin, end = np.hypot(*(ends[:, 1:] - umbilicus(ends[:, 0])).T)
            if end < begin:
                at, level, step = -at[::-1], level[::-1], -step
            rays.append((origin, step, at, level - level[0]))
        if a // BATCH % 10 == 9:
            say(f"{folder}: line {min(a + BATCH, len(lines.origin))} of {len(lines.origin)}", flush=True)
    if not rays:
        raise SystemExit(f"no line crosses {fewest} windings in this window")
    origin, step, at, level = zip(*rays)
    n = np.array([len(v) for v in at])
    start, offsets, frame = np.zeros(len(n)), np.r_[0, np.cumsum(n)], (readings.volume, readings.level)
    write_store(folder, origin, step, np.concatenate(at), np.concatenate(level), start, offsets, *frame)
    per_ray = "%d / %d / %d per ray (10, 50, 90 %%)" % tuple(np.percentile(n, [10, 50, 90]))
    say(f"{folder}: {len(n)} rays, {n.sum()} crossings, {per_ray}", flush=True)


def rays_from_field(folder, path, lines, umbilicus, readings):
    """The store of one arm: the lines, counted in the solved field of the file `path`"""
    field = Field(path, umbilicus, "cpu", aligned=False)  # as in our tests, which came before the alignment step
    angle = field.angle(0, int(field.n[0]), "cpu")
    store_rays(folder, lines, lambda *s: count_from_field(field, angle, *s), umbilicus, readings)


def rays_from_model(folder, lines, umbilicus, readings):
    """The store of the other arm: the same lines, counted in the network's phases. They are sorted by blocks of 192 slices,
    because the fitter draws rays by their place in the store and this is the order that we used."""
    phases, order = TilePhases(readings, umbilicus), np.argsort(lines.origin[:, 0] // SIDE, kind="stable")
    store_rays(folder, Lines(*(v[order] for v in lines)), lambda *s: count_from_tiles(phases, *s), umbilicus, readings)
    broken = 100 * phases.broken / max(1, phases.changes)
    print(f"{phases.changes} changes of tile, {broken:.1f} % of them broke the line", flush=True)


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = q.add_subparsers(dest="command", required=True)
    for name in ("edge", "normals", "rays"):
        p = commands.add_parser(name)
        p.add_argument("reading", help="folder written by `pelurus read`")
        p.add_argument("--z", type=int, nargs=2, required=True, metavar=("Z0", "Z1"), help="the window, in slices")
        p.add_argument("--out", required=True, help="a new folder" if name == "rays" else "a .npz file")
        if name != "normals":
            p.add_argument("--umbilicus", required=True, help="umbilicus.json, in voxels of the level that was read")
        if name == "normals":
            p.add_argument("--threads", type=int, default=4)
        if name == "rays":
            p.add_argument("--field", help="written by `pelurus solve`; without it only the rays from the model are made")
            p.add_argument("--only-field", action="store_true", help="leave out the rays from the model")
            p.add_argument("--flat", type=int, default=132000, help="lines that stay in their slice (default 132000)")
            p.add_argument("--tilted", type=int, default=116000, help="lines that leave their slice (default 116000)")
            p.add_argument("--seed", type=int, default=1, help="of the random lines (default 1)")
    a = q.parse_args()
    if a.command == "normals":
        lo, normal, coherence = sheet_normals(*ct_tiles(a.reading, a.z), threads=a.threads)
        np.savez_compressed(a.out, lo=lo, cell=8, normal=normal, coherence=coherence)
        known = coherence[normal.any(0)]
        spread = "%.2f / %.2f / %.2f (10, 50, 90 %%)" % tuple(np.percentile(known, [10, 50, 90]) / 255)
        print(f"{a.out}: {len(known)} nodes with papyrus, coherence {spread}")
        return
    umbilicus = CentreLine(a.umbilicus)
    if a.command == "edge":
        middle, theta, r = outer_edge(papyrus_points(a.reading, a.z), umbilicus, a.z)
        np.savez(a.out, z=middle, theta=theta, r=r)
        print(f"{a.out}: {len(middle)} blocks of slices, papyrus up to {r.min():.0f}-{r.max():.0f} voxels from the axis")
        return
    if a.only_field and not a.field:
        q.error("--only-field needs --field")
    readings = Readings(a.reading, umbilicus, whole_tiles(a.z))
    if readings.side != SIDE:
        raise SystemExit(f"{a.reading} is a reading of an enlarged CT; the rays need one at the scan's own size")
    lines = random_lines(readings.origins, umbilicus, a.z, a.flat, a.tilted, a.seed)
    print(f"{len(readings)} tiles, {len(lines.origin)} lines", flush=True)
    if a.field:  # first, because a file that does not fit is refused at once
        rays_from_field(f"{a.out}/field", a.field, lines, umbilicus, readings)
    if not a.only_field:
        rays_from_model(f"{a.out}/model", lines, umbilicus, readings)


if __name__ == "__main__":
    main()
