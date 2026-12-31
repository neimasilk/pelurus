"""One surface per winding, cut out of the field where W = k: along the sheets (contours.py), or along rays from the axis.

Rays are quicker and give radii at equal angles, but they lose a sheet where it folds back or runs almost straight away from
the axis. The winding numbers are set with them, and `write_windings(columns=...)` uses them.
"""
import json
import os
import re

import numpy as np
import torch

from .contours import evenly, follow

TAU = 2 * np.pi


@torch.no_grad()
def radii(field, z, columns=2880, dr=2.0, bridge=24.0, near=6.0):
    """radius[k, slice, column] (NaN where there is no papyrus), the first k, the angles of the columns, the centres.

    Along each ray W is read every `dr` voxels, joined straight across gaps up to `bridge` voxels, and made
    non-decreasing (midway between the running maximum from inside and the running minimum from outside). Points more
    than `near` voxels from papyrus are dropped.
    """
    device, z = field.device, np.asarray(z, float)
    c, hi = field.umbilicus(z), field.lo + field.n * field.h
    reach = np.maximum(c - field.lo[1:], hi[1:] - c).max(0)  # to the farther side of the block, in y and in x
    r = np.arange(0, max(np.hypot(*reach), 100), dr)
    theta = -np.pi + (np.arange(columns) + 0.5) * TAU / columns
    i = torch.arange(len(r), device=device).expand(columns, -1)
    slices = []
    for a in range(len(z)):
        x = np.stack(
            [np.full((columns, len(r)), z[a]), c[a, 0] + np.sin(theta)[:, None] * r, c[a, 1] + np.cos(theta)[:, None] * r], -1
        ).reshape(-1, 3)
        q = (x[:, 1:] >= field.lo[1:]).all(1) & (x[:, 1:] < hi[1:]).all(1)
        W = np.full(len(x), np.nan, np.float32)
        W[q] = field(x[q])
        W = torch.from_numpy(W.reshape(columns, len(r))).to(device)
        there = torch.isfinite(W)
        left = torch.where(there, i, torch.full_like(i, -1)).cummax(1).values
        right = torch.where(there, i, torch.full_like(i, len(r))).flip(1).cummin(1).values.flip(1)
        between = (left >= 0) & (right < len(r))
        l, m = left.clamp(min=0), right.clamp(max=len(r) - 1)
        t = (i - l).float() / (m - l).clamp(min=1)
        V = torch.nan_to_num(torch.where(there, W, W.gather(1, l) * (1 - t) + W.gather(1, m) * t))
        up = torch.where(between, V, torch.full_like(V, -1e9)).cummax(1).values
        down = torch.where(between, V, torch.full_like(V, 1e9)).flip(1).cummin(1).values.flip(1)
        V = torch.where(between, (up + down) / 2, torch.full_like(V, 1e9))
        first = torch.where(between.any(1), between.float().argmax(1), torch.zeros(columns, device=device, dtype=torch.long))
        V = torch.where(i < first[:, None], torch.full_like(V, -1e9), V)
        known = V[between]
        if not len(known):
            slices.append((0, np.zeros((columns, 0), np.float32)))
            continue
        k0, k1 = int(known.min()), int(known.max()) + 1
        k = torch.arange(k0, k1 + 1, device=device).float()[None].expand(columns, -1)
        j = torch.searchsorted(V.contiguous(), k.contiguous())
        good = (j > 0) & (j < len(r))
        j = j.clamp(1, len(r) - 1)
        va, vb = V.gather(1, j - 1), V.gather(1, j)
        good &= (va > -1e8) & (vb < 1e8)
        radius = (j - 1 + ((k - va) / (vb - va).clamp(min=1e-6)).clamp(0, 1)) * dr
        none = torch.zeros_like(i)
        away = torch.minimum(torch.where(there, none, i - left), torch.where(there, none, right - i)).float() * dr
        good &= torch.minimum(away.gather(1, j - 1), away.gather(1, j)) <= near
        good &= ((between & ((m - l) * dr <= bridge)) | there).gather(1, j)
        slices.append((k0, torch.where(good, radius, torch.full_like(radius, float("nan"))).cpu().numpy().astype(np.float32)))
    k0 = min((k for k, v in slices if v.shape[1]), default=0)
    k1 = max((k + v.shape[1] for k, v in slices if v.shape[1]), default=0)
    out = np.full((k1 - k0, len(z), columns), np.nan, np.float32)
    for a, (k, v) in enumerate(slices):
        out[k - k0 : k - k0 + v.shape[1], a] = v.T
    return out, k0, theta, c


def turns(field, z, columns=2880):
    """radii(), cut where villa's fitter begins a turn, so that every R[k] carries a single winding number.

    The field is cut at theta = +-pi. The fitter begins its turns there too on an ACW scroll, which it mirrors in x first.
    On a CW scroll it begins them at theta = 0, so the half with theta < 0 belongs to the turn before.
    """
    R, k0, theta, c = radii(field, z, columns)
    if field.sense < 0:
        return R, k0, theta, c
    below = columns // 2  # columns with theta < 0
    T = np.full((len(R) + 1, len(c), columns), np.nan, np.float32)
    T[1:, :, : columns - below] = R[:, :, below:]
    T[:-1, :, columns - below :] = R[:, :, :below]
    return T, k0 - 1, np.r_[theta[below:], theta[:below] + TAU], c


def fitters_turn(field, theta):
    """How far villa's fitter is into a turn at the angle theta, 0 to 1. It draws winding N at the radius pitch * (N + this)."""
    return np.mod(theta if field.sense > 0 else np.pi - theta, TAU) / TAU


def to_xyz(z, centre, angle, radius):
    """Points (slices, columns, 3) in x, y, z of the radii (slices, columns)"""
    x, y = centre[:, 1:] + np.cos(angle) * radius, centre[:, :1] + np.sin(angle) * radius
    return np.stack([x, y, np.broadcast_to(z[:, None], radius.shape)], -1)


def sample_slices(field, count=24):
    """Slices spread evenly over the whole field, so that every command finds the same winding numbers"""
    lo, hi = field.z_range
    edge = min(100, (hi - lo) / 4)
    return np.linspace(lo + edge, hi - edge, count)


def windings_below(field, z=None, core=230.0, columns=720, say=print):
    """The integer that turns W into the winding number, and the 10-50-90 % spread of what single places say.

    The windings near the axis are often unreadable. So they are not counted: the windings between the radii core and
    2.5 core are taken to go on inwards at the spacing they have there. As in villa's fitter, winding 0 begins at the axis.
    """
    z = sample_slices(field) if z is None else z
    R, k0, theta, _ = turns(field, z, columns)
    k, turn, found = np.arange(k0, k0 + len(R)), fitters_turn(field, theta), []
    for i in range(len(z)):
        for j in range(0, columns, 8):
            r = R[:, i, j]
            g = np.isfinite(r) & (r >= core) & (r <= 2.5 * core)
            if g.sum() >= 6:
                slope, at_axis = np.polyfit(r[g], k[g], 1)
                if slope > 0:
                    found.append(-at_axis - turn[j])
    if not found:
        raise ValueError(
            f"nowhere do 6 windings lie between {core:.0f} and {2.5 * core:.0f} voxels from the axis, so the innermost ones "
            "cannot be numbered: give a smaller --core, or the number itself with --shift"
        )
    shift, spread = int(np.round(np.median(found))), np.percentile(found, [10, 50, 90]).round(1).tolist()
    say(
        f"winding number = W + {shift}: the windings from {core:.0f} to {2.5 * core:.0f} voxels from the axis, continued inwards "
        f"to it (10, 50 and 90 % of the places say {spread}). --shift sets another number",
        flush=True,
    )
    if spread[2] - spread[0] > 2:
        say("these places disagree, so all numbers may be wrong by the same amount", flush=True)
    return shift, spread


def windings_from_start(field, z=None, core=230.0, spacing=16.0, columns=720, say=print):
    """The integer that brings the winding numbers closest to the spiral that villa's fitter starts from, and the 10-50-90 %
    spread of what single places say.

    That spiral has winding N at the radius `spacing` x (N + fitters_turn), with `spacing` villa's
    model_initial_dr_per_winding. A fit that is given absolute numbers deforms it until they agree; the count near the axis
    is a guess anyway, so take the one that asks the least.
    """
    R, k0, theta, _ = turns(field, sample_slices(field) if z is None else z, columns)
    r = R[:, :, ::8]
    k = np.arange(k0, k0 + len(R))[:, None, None] + np.broadcast_to(fitters_turn(field, theta[::8]), r.shape)
    outside = np.isfinite(r) & (np.nan_to_num(r) >= core)
    if not outside.any():
        raise ValueError(f"no winding lies more than {core:.0f} voxels from the axis: give a smaller --core")
    found = r[outside] / spacing - k[outside]
    shift, spread = int(np.round(np.median(found))), np.percentile(found, [10, 50, 90]).round(1).tolist()
    say(
        f"winding number = W + {shift}: closest to a spiral of {spacing:.0f} voxels per winding, which villa's fitter starts "
        f"from (10, 50 and 90 % of the places say {spread})",
        flush=True,
    )
    return shift, spread


def number_shift(field, shift, core, say=print):
    """What --shift means: an integer, "start" for windings_from_start(), or None for windings_below()"""
    if shift is None:
        return windings_below(field, core=core, say=say)[0]
    return windings_from_start(field, core=core, say=say)[0] if shift == "start" else int(shift)


def new_folder(path):
    """Make an output folder. It must be empty: files of an earlier run would pass for new ones."""
    if os.path.isdir(path) and os.listdir(path):
        raise FileExistsError(f"{path} is not empty, and old files would be mixed with the new ones: choose a new folder")
    os.makedirs(path, exist_ok=True)


def covered(field, z0, z1, least):
    """The part of z0..z1 that the field covers, without its 4 outermost slices"""
    lo, hi = field.z_range
    a, b = max(z0, lo + 4), min(z1, hi - 4)
    if b - a < least:
        raise ValueError(f"z {z0:.0f}-{z1:.0f} has fewer than {least:.0f} slices of the field, which covers z {lo:.0f}-{hi:.0f}")
    return a, b


def write_tifxyz(folder, xyz, name, scale, source="pelurus", **more):
    """xyz (rows, columns, 3), -1 where there is no surface: the format of the team's tools. scale: nodes per voxel, one
    number or (along the columns, along the rows). `more` goes into meta.json as it is."""
    import tifffile

    os.makedirs(folder, exist_ok=True)
    ok = xyz[..., 2] > 0
    for i, axis in enumerate("xyz"):
        tifffile.imwrite(f"{folder}/{axis}.tif", xyz[..., i].astype(np.float32), compression="zlib")
    scale = [float(v) for v in np.broadcast_to(scale, 2)]
    meta = dict(format="tifxyz", type="seg", uuid=name, name=name, scale=scale, source=source, **more)
    scan = re.findall(r"\d{14}", str(more.get("volume")))  # scans are named by a time stamp: sheetvote compares it
    if scan:
        meta["volume_uuid"] = scan[-1]
    if ok.any():
        meta["bbox"] = [xyz[ok].min(0).tolist(), xyz[ok].max(0).tolist()]
    json.dump(meta, open(f"{folder}/meta.json", "w"))


def to_other_scan(path, volume, level):
    """How to go from `level` of `volume` to another scan of the scroll, from that scan's transform.json: a function for
    points in x, y, z, and the factor by which distances grow.

    The file holds a 3 x 4 matrix from level-0 voxels of its own scan to level-0 voxels of `fixed_volume`.
    """
    q = json.load(open(path))
    here, there = (re.findall(r"\d{14}", str(v)) for v in (volume, q.get("fixed_volume")))  # scans are named by a time stamp
    if here and there and here[-1] != there[-1]:
        raise ValueError(f"{path} leads to the scan {q['fixed_volume']}, but the field was made on {volume}")
    if level is None:
        raise ValueError("the field file does not say which level it was made on: give --level")
    if q.get("deformation"):
        print(f"note: {path} also holds a deformation; only its matrix is used", flush=True)
    matrix = np.array(q["transformation_matrix"], float)[:3]
    back = np.linalg.inv(matrix[:, :3])
    # voxel x of a level is the block of 2**level base voxels with its middle at (x + 0.5) * 2**level - 0.5
    move = lambda xyz: ((xyz + 0.5) * 2**level - 0.5 - matrix[:, 3]) @ back.T
    return move, 2**level * abs(np.linalg.det(back)) ** (1 / 3)


def write_windings(
    field, folder, z0, z1, step=4.0, columns=None, shift=None, core=230.0, transform=None, level=None,
    scan=None, least=400, say=print, level0=False,
):
    """One tifxyz per winding, named by its number: w012 is the winding that `inputs` numbers 12 (W + shift).

    Slices are `step` voxels apart, and so are the nodes along the sheet, which is followed through its folds. With `columns`
    every winding has that many nodes at equal angles instead, found along rays from the axis. `transform`: path of the
    transform.json of another scan of the scroll; the surfaces are then written in level-0 voxels of that scan. `level0`: write
    level-0 voxels of the scan itself, whatever level the field was made on; that is what VC3D reads. `scan`: the
    Volume that the field was made on; every node is then moved onto the middle of its sheet (settle.py). A winding with
    fewer than `least` nodes 4 voxels apart, or the same area of wider ones, is not written. Returns the number of windings.
    """
    if columns and scan is not None:
        raise ValueError("--settle works on nodes at equal steps along the sheets, so leave --columns out")
    if None not in (level, field.level) and level != field.level:
        raise ValueError(f"the field was made on level {field.level}, not {level}")
    level = field.level if level is None else level
    frame, move, grow = dict(volume=field.volume, level=level), None, 1.0
    if transform:
        move, grow = to_other_scan(transform, field.volume, level)
        frame = dict(volume=f"the scan of {transform}", level=0)
    elif level0:
        if level is None:
            raise ValueError("the field file does not say which level it was made on: give --level")
        move, grow = (lambda xyz: (xyz + 0.5) * 2**level - 0.5), 2**level
        frame = dict(volume=field.volume, level=0)
    z = np.arange(*covered(field, z0, z1, 2 * step), step)
    new_folder(folder)
    shift = number_shift(field, shift, core, say)
    if columns:
        R, k0, theta, c = turns(field, z, columns)
        found = ((k0 + i, to_xyz(z, c, theta, rows)) for i, rows in enumerate(R))
    else:
        sheets = follow(field, z, step, say=say, add=True)
        even = ((k, evenly(yx, np.isfinite(yx).all(2), step, 0.9)) for k, yx in sheets.items())
        found = ((k, np.stack([yx[..., 1], yx[..., 0], np.broadcast_to(z[:, None], yx.shape[:2])], -1)) for k, yx in even)
    if scan is not None:
        from .settle import settle

        found = {k: xyz.astype(np.float32) for k, xyz in found}
        moved = settle(found, field, scan, step, say=say)
        far = np.concatenate([np.zeros(0), *(np.abs(d[np.isfinite(d)]) for d in moved.values())])
        if len(far):
            half, most = np.quantile(far, [0.5, 0.9])
            say(f"moved onto the sheets: half of the nodes by up to {half:.1f} voxels, nine out of ten by up to {most:.1f}", flush=True)
        else:
            say("warning: no node was moved onto a sheet; a window needs at least five rows of nodes", flush=True)
        found = found.items()
    count, small = 0, []
    for k, xyz in found:
        there = np.isfinite(xyz).all(2)
        if there.sum() < least * min(1, 4 / step) ** 2:
            small.append(k + shift)
            continue
        xyz, number = xyz.astype(float), k + shift
        # as measured: a node slides along the sheet from slice to slice, so rows are a little more than one step apart, and columns
        # are less than one step apart in the slices in which the sheet is shorter
        apart = [np.linalg.norm(np.diff(xyz, axis=a), axis=2) for a in (1, 0)]
        usual = np.mean if columns else np.median
        steps = np.array([usual(v[np.isfinite(v)]) if np.isfinite(v).any() else step for v in apart], float)
        if move:
            xyz = move(xyz)
        xyz[~there] = -1
        name = f"w{number:03d}"
        write_tifxyz(f"{folder}/{name}", xyz, name, 1 / (steps * grow), winding=number, **frame)
        count += 1
    if small:
        say(f"too small to write: winding {', '.join(map(str, small))}", flush=True)
    return count
