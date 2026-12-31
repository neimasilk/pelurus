"""The dense field of villa's own program, as a field of pelurus.

`infer_volume.py` and `sheet_graph_sync.py` of villa write one number per 2 x 2 x 2 voxels of the scan, `fields.zarr/phase`:
windings, 0 where nothing was read. It may grow outwards or inwards, and it jumps by one winding on a half plane through the
axis, at theta = 0 unless --branch-cut-angle-deg said otherwise. We found no program in villa that takes it on from there.

Here it gets the form that `solve` gives a field: growing outwards, cut at theta = +-pi, one number per cell of 8 x 4 x 4 voxels,
with the papyrus, the coherence and the drift from the scan. So `pelurus inputs` and `pelurus surfaces` work with it too.

The sheet graph cuts every slice at the axis of that slice. infer_volume.py cuts each of its tiles at the axis of the tile's middle
slice and then blends them, so beside the cut its numbers mix two turns: there we leave a slit without values.
"""
import json
import os

import numpy as np
import torch

from .lockin import ct_share, lock_in
from .solve import TAU, Grid, Settings, Solver, pick_device
from .umbilicus import Umbilicus
from .volume import Volume

CELL = np.array([8.0, 4.0, 4.0])


class Stored:
    """What lock_in and save want to know of a solver, for a field that was made elsewhere"""

    gradient, slab = Solver.gradient, 8

    def __init__(self, grid, W, mask, device):
        self.grid, self.W, self.mask, self.device = grid, W, mask, device


def open_phase(path):
    """The array, and what infer_volume.py noted about its run. `path` is its --out folder, the fields.zarr in it, or an array that
    the sheet graph wrote elsewhere; one that lies in the --out folder has the notes at hand too.

    Added to the notes: `tile`, the side of its tiles if the array is infer_volume.py's own and 0 for the sheet graph's, `sync`, the
    path of its phase_sync.json if that is there, and `graph`, whether the sheet graph was run on the folder: it writes its phase in
    the place of infer_volume.py's unless --out-phase-zarr names another, and nothing in the array tells the two apart."""
    for inner in ("fields.zarr/phase", "phase", "."):
        full = os.path.normpath(os.path.join(path, inner))
        if os.path.exists(f"{full}/.zarray"):
            folder, name = os.path.split(full)
            folder, notes = folder or ".", {}
            for file, run in ((f"{folder}/.zattrs", os.path.join(folder, "..")), (f"{folder}/fields.zarr/.zattrs", folder)):
                if not notes and os.path.exists(file):
                    sync = os.path.normpath(f"{run}/phase_sync.json")
                    notes = {**json.load(open(file)), "sync": sync if os.path.exists(sync) else None}
                    notes["tile"] = notes.get("tile_side", 192) if name == "phase" and run != folder else 0
                    notes["graph"] = os.path.exists(f"{run}/sheet_graph_sync_stats.json")
            if notes.get("q_phase_downsample", 2) != 2:
                raise ValueError(f"{full} was written with --no-q-phase-half-res; only the usual phase can be read")
            return Volume(folder, name), notes
    raise FileNotFoundError(f"{path} holds no fields.zarr/phase, and is no zarr v2 array")


def apart(sync, umbilicus, z):
    """How far, in voxels, the axis in villa's phase_sync.json lies from `umbilicus` at most in the slices z; 0 if it notes none"""
    if not sync or not json.load(open(sync)).get("umbilicus_curve"):
        return 0.0
    at = np.linspace(*z, 200)
    return float(np.linalg.norm(Umbilicus(sync)(at) - umbilicus(at), axis=1).max())


def look(phase, umbilicus, sense, z0, z1, cut, planes=5):
    """Whether the phase grows away from the axis, and the share of places along its cut (in radians) where the numbers on the two
    sides belong to one spiral of this sense; None if there is no place with a number on both sides."""
    grown, jumps, angle = 0.0, [], np.arange(0, TAU, TAU / 180)[:, None]
    for z in np.linspace(z0, z1, planes + 2)[1:-1]:
        plane = phase.read((int(z) // 2, 0, 0), (int(z) // 2 + 1, *phase.shape[1:]))[0]
        centre, r = umbilicus(np.array([z]))[0] / 2, np.arange(20, max(plane.shape), 1.0)

        def value(theta, aside=0.0):  # at the radii r, `aside` moved towards larger angles
            at = r * np.sin(theta) + aside * np.cos(theta), r * np.cos(theta) - aside * np.sin(theta)
            i, j = (np.rint(c + v).astype(int) for c, v in zip(centre, at))
            inside = (i >= 0) & (i < plane.shape[0]) & (j >= 0) & (j < plane.shape[1])
            return np.where(inside, plane[i * inside, j * inside], 0)

        v = value(angle)
        step = np.diff(v, axis=1)[(v[:, 1:] != 0) & (v[:, :-1] != 0)]
        grown += float(step[np.abs(step) < 0.45].sum())  # without the jumps of whole windings
        before, after = value(cut, -2.0), value(cut, 2.0)
        jumps.append(np.rint(before - after)[(before != 0) & (after != 0)])
    if grown == 0:
        raise ValueError(f"the phase is empty in slices {z0}-{z1}: give --z")
    jumps = np.concatenate(jumps)
    return grown > 0, float((jumps == (-sense if grown > 0 else sense)).mean()) if jumps.size else None


def cells_of(u, angle, middle, sense, cut, doubtful):
    """One number per cell from the 4 x 2 x 2 that lie in it, and whether all of them are there.

    u (4, 2 ny, 2 nx) grows outwards and is cut at theta = `cut`; `angle` is theta of its places, `middle` that of the cells. The
    cell takes the whole turns of the middle one of its numbers and the mean of what the others differ from it, turns left out:
    where two pieces of sheet that are a turn apart meet in one cell, nothing half-way between them comes out. The whole turns of
    `doubtful` places are not used: villa rounds the axis, so beside the cut a number can be on the other side of it than it says.
    """
    ny, nx = u.shape[1] // 2, u.shape[2] // 2
    own = middle.repeat_interleave(2, 0).repeat_interleave(2, 1)
    turned = u - sense * (angle >= cut).float() + sense * torch.round((angle - own) / TAU)
    parts = lambda v: v.view(4, ny, 2, nx, 2).permute(1, 3, 0, 2, 4).reshape(ny, nx, 16)
    turned, there = parts(turned), parts(u != 0).all(-1)
    centre = torch.nanmedian(turned.masked_fill(parts(doubtful.expand_as(u)), float("nan")), -1).values
    there = there & torch.isfinite(centre)
    away = turned - centre[..., None]
    return torch.where(there, centre + (away - torch.round(away)).mean(-1), torch.zeros_like(centre)), there


def papyrus(ct, grid):
    """Cells of which every mean of 2 x 2 x 2 voxels, as the CT is stored, rounds to more than 0"""
    out, m = torch.zeros(tuple(int(v) for v in grid.n), dtype=torch.bool), (grid.h / 2).round().astype(int)
    for i, origin in enumerate(ct.origins):
        full = ct[i] > 0
        full = full.reshape(full.shape[0] // m[0], m[0], full.shape[1] // m[1], m[1], -1, m[2]).all((1, 3, 5))
        at = np.round((origin - grid.lo) / grid.h).astype(int)
        first, last = np.maximum(-at, 0), np.minimum(full.shape, grid.n - at)
        if (last > first).all():
            box = tuple(slice(a + f, a + e) for a, f, e in zip(at, first, last))
            out[box] |= torch.from_numpy(full[tuple(slice(f, e) for f, e in zip(first, last))])
    return out


@torch.no_grad()
def convert(phase, ct, umbilicus, sense, z, cut=0.0, tile=0, device=None, thick=64, say=print):
    """phase (a Volume of villa's numbers), CT tiles -> Stored and the coherence at two scales, as `solve` returns them, and what
    `look` says. z: slices of the scan; cut: where the phase jumps, in degrees; tile: the side of the tiles if each has a cut of its
    own, as in infer_volume.py; `thick` planes are held in memory at once."""
    device, s, cut = pick_device(device), Settings(), np.radians(180 - (180 - cut) % 360)  # above -pi, up to pi
    z0, z1 = int(z[0]) // 8 * 8, min(-(-int(z[1]) // 8) * 8, 2 * phase.shape[0] // 8 * 8)
    if z0 < 0 or z1 <= z0:
        raise ValueError(f"slices {z[0]}-{z[1]} do not lie in villa's file, which ends at {2 * phase.shape[0]}")
    ny, nx = phase.shape[1] // 2, phase.shape[2] // 2
    grid = Grid((z0, 0, 0), (z1, 4 * ny, 4 * nx), CELL, umbilicus, sense)
    umbilicus.must_lie_in(grid.lo, np.array([z1, 4 * ny, 4 * nx], float))
    outwards, closed = look(phase, umbilicus, sense, z0, z1, cut)
    sign = 1.0 if outwards else -1.0
    W = torch.zeros(tuple(int(v) for v in grid.n), device=device)
    there, around = torch.zeros(W.shape, dtype=torch.bool), np.arange(-(tile // 2), tile // 2 + 1, 4.0) if tile else np.zeros(1)
    c, s_, turned_at = np.cos(cut), np.sin(cut), np.inf if cut >= np.pi - 1e-6 else cut  # at +-pi it is where pelurus has it
    y, x = (2 * torch.arange(2 * n, device=device) + 0.5 for n in (ny, nx))
    for a in range(z0 // 2, z1 // 2, thick):
        planes = phase.read((a, 0, 0), (min(a + thick, z1 // 2), 2 * ny, 2 * nx)).astype(np.float32, copy=False)
        for k in range(0, len(planes), 4):
            at = 2.0 * (a + k + np.arange(4)) + 0.5
            centre = torch.as_tensor(umbilicus(at), device=device).float()
            dy, dx = y[None, :, None] - centre[:, 0, None, None], x[None, None] - centre[:, 1, None, None]
            off = umbilicus(at[:, None] + around) - umbilicus(at)[:, None]  # the axes of the tiles that reach this slice
            across, along = off @ (c, -s_), off @ (s_, c)
            low, high, start = (torch.as_tensor(v, device=device).float()[:, None, None] for v in (across.min(1), across.max(1), along.min(1)))
            aside = dy * c - dx * s_
            beside = (aside > low - 1) & (aside < high + 1) & (dx * c + dy * s_ > start - 2)
            i = (2 * (a + k) - z0) // 8
            middle = grid.angle(i, i + 1, device)[0, :ny, :nx]
            u = sign * torch.from_numpy(planes[k : k + 4]).to(device)
            if tile:
                u = u.masked_fill(beside, 0)
            W[i, :ny, :nx], full = cells_of(u, torch.atan2(dy, dx), middle, sense, turned_at, beside)
            there[i, :ny, :nx] = full.cpu()
        say(f"slices to {2 * min(a + thick, z1 // 2)} of {z1} converted", flush=True)
    next_to = lambda v, k: torch.roll(v, -1, k)  # the slope of a cell needs its neighbours
    mask = papyrus(ct, grid) & there & next_to(there, 0) & next_to(there, 1) & next_to(there, 2)
    share = ct_share(Stored(grid, W, there, device), ct)
    if 0 < share < 0.98:
        say(f"warning: only {100 * share:.0f} % of the places with a phase have CT in the --ct folder; the others are left out of the field", flush=True)
    if not mask.any():
        raise ValueError(f"no papyrus with a phase in slices {z0}-{z1}: are --volume, --level and --z those of villa's run?")
    field = Stored(grid, W, mask, device)
    scales = [(s.weight_sigma, s.contrast_sigma), (s.lockin_sigma, s.contrast_sigma)]
    return field, lock_in(field, ct, scales, device), outwards, None if tile else closed
