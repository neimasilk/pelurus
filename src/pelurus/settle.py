"""Settling: every node of a surface goes along its normal to the middle of its own sheet in the scan.

W = k tells which sheet a surface belongs to. Where the scroll is wound loosely the field is no more than a smooth bridge from one
sheet to the next, and the surface runs some voxels beside the papyrus. So the scan is read along the normal of every node, and the
node moves to the centre of the grey values found there: the phase of their first Fourier term, summed over the neighbours on the
sheet. This is done twice: over half a winding to either side, which finds the sheet, and then over no more than 12 voxels to either
side, which finds its middle when splinters float beside it. Half a winding is as far as it can go, so the number stays what it was.

The step is not ours. scrollturns ends with one (`settle`), villa has `snap_to_sheet.py`, VOLUTA moved its PHerc. 332 this way.
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, uniform_filter

TAU = 2 * np.pi
REACH = 24  # voxels to either side of the surface that are looked at
APART = 8  # voxels between the nodes at which the scan is read; those between them move with their neighbours
WIDE = 2.0  # of these nodes: the blur over the sheet
FLOOR = 0.8  # share of the darkest grey value along the normal that counts as nothing
SHEET = 12.0  # voxels to either side in the second round; the window falls to half its height at half of this


def blur(v, there, sigma):
    """Gaussian mean over the nodes (rows, columns[, more]) that are there, 0 elsewhere"""
    more = v.ndim - 2
    total = gaussian_filter(np.where(there[(...,) + (None,) * more], v, 0), [sigma, sigma] + [0] * more, mode="constant")
    weight = gaussian_filter(there.astype(np.float32), sigma, mode="constant")
    return np.where(there[(...,) + (None,) * more], total / np.maximum(weight, 1e-6)[(...,) + (None,) * more], 0)


def normals(nodes, centre):
    """Unit normals (rows, columns, 3) that point away from the axis, of nodes in z, y, x; NaN where they are not known.
    `centre`: the axis (y, x) at every node. The nodes are first averaged over five by five."""
    there = np.isfinite(nodes).all(2)  # `surfaces` leaves z in the nodes that have no papyrus
    if min(there.shape) < 5 or not there.any():
        return np.full(nodes.shape, np.nan)
    middle = nodes[there].mean(0)
    weight = uniform_filter(there.astype(np.float32), 5, mode="constant")
    mean = [uniform_filter(np.where(there, nodes[..., i] - middle[i], 0), 5, mode="constant") for i in range(3)]
    mean = np.stack(mean, -1) / np.maximum(weight, 1e-6)[..., None]
    mean[weight < 0.2] = np.nan
    along = []
    for axis in (0, 1):
        v = np.moveaxis(mean, axis, 0)
        step = np.full(v.shape, np.nan)
        step[2:-2] = v[4:] - v[:-4]
        for part, one_side in ((slice(None, -2), v[2:] - v[:-2]), (slice(2, None), v[2:] - v[:-2])):  # at an edge
            step[part] = np.where(np.isfinite(step[part]), step[part], one_side)
        along.append(np.moveaxis(step, 0, axis))
    n = np.cross(*along)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    outwards = np.nansum(np.sign(((nodes[..., 1:] - centre) * n[..., 1:]).sum(2)))
    return n if outwards >= 0 else -n


def counted(field, p, n, k):
    """W - k at the 2 REACH + 1 voxels along the normals n (m, 3) of the points p, on the branch on which it is 0 at p itself.
    Gaps are crossed straight, and beyond the last papyrus it goes on at its mean slope."""
    t = np.arange(-REACH, REACH + 1, 3.0)
    x = (p[:, None] + t[None, :, None] * n[:, None]).reshape(-1, 3)
    turned = field.umbilicus.angle(x).reshape(len(p), -1) - field.umbilicus.angle(p)[:, None]
    v = np.asarray(field(x), np.float32).reshape(len(p), -1) - k + field.sense * np.round(turned / TAU).astype(np.float32)
    there, i, last = np.isfinite(v), np.arange(len(t)), len(t) - 1
    left = np.maximum.accumulate(np.where(there, i, -1), 1)
    right = np.minimum.accumulate(np.where(there, i, last + 1)[:, ::-1], 1)[:, ::-1]
    a, b = there.argmax(1), last - there[:, ::-1].argmax(1)
    row, some = np.arange(len(p)), there.any(1)
    first, final = np.where(some, v[row, a], 0), np.where(some, v[row, b], 0)
    slope = np.where(b > a, np.maximum((final - first) / np.maximum(t[b] - t[a], 1e-6), 0.01), 1 / 16)
    a = np.where(some, a, last // 2)
    b = np.where(some, b, last // 2)
    l, r = left.clip(0), right.clip(max=last)
    share = (i - l) / np.maximum(r - l, 1)
    inner = np.take_along_axis(np.nan_to_num(v), l, 1) * (1 - share) + np.take_along_axis(np.nan_to_num(v), r, 1) * share
    v = np.where(left < 0, first[:, None] + slope[:, None] * (t[None] - t[a][:, None]), inner)
    v = np.where(right > last, final[:, None] + slope[:, None] * (t[None] - t[b][:, None]), v)
    fine = np.arange(-REACH, REACH + 1)
    j = np.minimum((fine + REACH) // 3, last - 1)
    f = ((fine + REACH) / 3 - j).astype(np.float32)
    v = v[:, j] * (1 - f) + v[:, j + 1] * f
    past = (field.sense > 0) & (field.umbilicus.angle(p) < 0)
    if past.any() and np.median(v[past, REACH]) > 0.5:  # `follow` begins a CW winding at theta = 0: beyond pi its nodes lie at W = k + 1
        v[past] -= 1
    return v.astype(np.float32)


def displacement(grey, v, there):
    """How far to move, in voxels along the normal. grey and v (m, 2 REACH + 1) belong to the nodes `there` (rows, columns)."""

    def on_sheet(values):
        out = np.zeros((*there.shape, *values.shape[1:]), np.float32)
        out[there] = values
        return out

    def centre(u, window):
        """Where the grey values have their centre, on the scale u, on which the window is one wide"""
        mass = (grey - floor) * np.where(np.abs(u) < 0.5, np.cos(np.pi * u) ** 2, 0) * window
        term = np.stack([(mass * np.cos(TAU * u)).sum(1), (mass * np.sin(TAU * u)).sum(1)], 1)
        term = gaussian_filter(on_sheet(term), [WIDE, WIDE, 0], mode="constant")[there]
        return np.arctan2(term[:, 1], term[:, 0]) / TAU

    smooth = lambda values: blur(on_sheet(values.astype(np.float32)), there, 1.0)[there]
    t, row = np.arange(-REACH, REACH + 1, dtype=np.float32), np.arange(len(v))
    grey = grey.astype(np.float32)
    floor = FLOOR * blur(on_sheet(grey[:, ::3]), there, 3 * WIDE)[there].min(1, keepdims=True)
    e = v - smooth(centre(v, np.gradient(v, axis=1).clip(0, 0.3)).clip(-0.45, 0.45))[:, None]
    crossing = (e[:, :-1] <= 0) & (e[:, 1:] > 0)
    far = np.where(crossing, np.abs(t[:-1]), 1e3)
    j = far.argmin(1)
    a, b = e[row, j], e[row, j + 1]
    d = np.where(far[row, j] < 1e3, t[j] - a / np.where(b > a, b - a, 1), 0)
    winding = 12 / (v[:, REACH + 6] - v[:, REACH - 6]).clip(min=0.05)  # voxels
    wide = 2 * (winding / 2).clip(4, SHEET)
    return smooth(d + wide * centre((t - d[:, None]) / wide[:, None], 1.0))


def settle(sheets, field, scan, step=4.0, windings=None, thick=128, threads=4, say=print):
    """Moves the nodes of all `sheets`, {name: (rows, columns, 3) in x, y, z, NaN where there is none}, in place. `windings[name]` is
    the k of the winding W = k that a sheet follows; without it the names are these numbers.

    `scan` is the Volume that the field was made on, `step` the distance between nodes in voxels. The scan is read `thick`
    slices at a time. Returns {name: how far the nodes moved, outwards positive, NaN where there is none}.
    """
    every = max(1, int(round(APART / step)))
    pick = (slice(every // 2, None, every),) * 2
    coarse = {}
    for k, xyz in sheets.items():
        nodes = xyz[..., ::-1].astype(float)
        n = normals(nodes, np.stack([np.interp(np.nan_to_num(nodes[..., 0]), field.umbilicus.z, c) for c in field.umbilicus.yx.T], -1))
        there = np.isfinite(nodes[pick]).all(2) & np.isfinite(n[pick]).all(2)
        coarse[k] = nodes[pick][there].astype(np.float32), n[pick][there].astype(np.float32), there, n.astype(np.float32)
    grey = {k: np.zeros((len(p), 2 * REACH + 1), np.uint8) for k, (p, *_) in coarse.items()}
    lowest = min((p[:, 0].min() for p, *_ in coarse.values() if len(p)), default=0)
    highest = max((p[:, 0].max() for p, *_ in coarse.values() if len(p)), default=-1)
    t = np.arange(-REACH, REACH + 1)

    def look(job):
        k, i, box, corner = job
        p, n = coarse[k][:2]
        at = (p[i, None] + t[None, :, None] * n[i, None] - corner).reshape(-1, 3).T
        grey[k][i] = map_coordinates(box, at, order=1, output=np.float32, mode="constant").reshape(len(i), -1).round()

    with ThreadPoolExecutor(threads) as pool:
        for z in np.arange(np.floor(lowest), highest + 1, thick):
            inside = {k: np.flatnonzero((p[:, 0] >= z) & (p[:, 0] < z + thick)) for k, (p, *_) in coarse.items()}
            inside = {k: i for k, i in inside.items() if len(i)}
            if not inside:
                continue
            ends = np.concatenate([coarse[k][0][i] + s * REACH * coarse[k][1][i] for k, i in inside.items() for s in (-1, 1)])
            corner = np.floor(ends.min(0)).astype(int) - 1
            box = scan.read(corner, np.ceil(ends.max(0)).astype(int) + 2)
            jobs = [(k, j, box, corner) for k, i in inside.items() for j in np.array_split(i, len(i) // 50000 + 1)]
            list(pool.map(look, jobs))
            say(f"scan read along the normals up to slice {min(z + thick, highest):.0f} of {highest:.0f}", flush=True)

    def move(k):
        xyz, (p, n, there, whole) = sheets[k], coarse[k]
        far = np.full(xyz.shape[:2], np.nan)
        if len(p):
            d = np.zeros(there.shape, np.float32)
            winding = k if windings is None else windings[k]
            v = np.concatenate([counted(field, p[i : i + 200000], n[i : i + 200000], winding) for i in range(0, len(p), 200000)])
            d[there] = displacement(grey.pop(k), v, there)
            # the nodes in between take it from their neighbours, also those at an edge
            weight = gaussian_filter(there.astype(np.float32), 2.0, mode="constant")
            d = np.where(there, d, gaussian_filter(d, 2.0, mode="constant") / np.maximum(weight, 1e-6))
            at = np.meshgrid(*[(np.arange(m) - every // 2) / every for m in xyz.shape[:2]], indexing="ij")
            d = map_coordinates(d, at, order=1, mode="nearest")
            ok = np.isfinite(xyz).all(2) & np.isfinite(whole).all(2)
            xyz[ok] += (d[ok][:, None] * whole[ok][:, ::-1]).astype(xyz.dtype)
            far[ok] = d[ok]
        return far

    with ThreadPoolExecutor(threads) as pool:
        return dict(zip(sheets, pool.map(move, sheets)))
