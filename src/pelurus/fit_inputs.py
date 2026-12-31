"""The three inputs of villa's spiral fitter that carry winding numbers, and the outer shell, all from one solved field:

    winding_inference/    rays with counted crossings
    verified_patches/     the surfaces of the windings, cut into patches
    abs_winding.json      one point with its absolute winding number per patch
    outer_shell/          where the papyrus ends. The fitter takes no rays without one

The layout follows the published inputs of scrollturns' annotation-free fit of PHerc. 332. At villa commit
b2949598152da3426a36666df0556503deed3b29 the fitter reads all of them from the dataset folder. At later commits it reads only
the rays from there: patches and numbers must first go through `vc_object_ingest` (docs/USAGE.md has the command).
"""
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import ndimage

from .contours import evenly, follow
from .rays import normal_rays, write_store
from .settle import settle
from .solve import TAU
from .surfaces import covered, new_folder, number_shift, write_tifxyz


def anchor(valid, allowed):
    """The node (row, column) of a patch that gets its number, or None. villa's fitter takes one node off every edge of a patch
    (`patch_erode_patches`), keeps the largest connected part, and drops a number that lies anywhere else. So the number goes well
    inside that part, on an `allowed` node, as near its middle as possible."""
    inner = ndimage.binary_erosion(valid)
    cells = inner[:-1, :-1] & inner[1:, :-1] & inner[:-1, 1:] & inner[1:, 1:]
    label, parts = ndimage.label(cells, np.ones((3, 3)))
    if not parts:
        return None
    kept = np.pad(label == np.bincount(label.ravel())[1:].argmax() + 1, 1)
    around = np.stack([kept[:-1, :-1], kept[:-1, 1:], kept[1:, :-1], kept[1:, 1:]])  # the four cells that meet in a node
    for nodes in (around.all(0), around.any(0)):
        free = np.argwhere(nodes & allowed)
        if len(free):
            return tuple(free[((free - np.argwhere(nodes).mean(0)) ** 2).sum(1).argmin()])
    return None


def close_gaps(there, rows, columns):
    """`there`, with holes and cracks filled that are at most `rows` rows or `columns` columns wide"""
    r, c = 2 * (rows // 2), 2 * (columns // 2)
    box, wide = np.ones((r + 1, c + 1), bool), np.pad(there, ((r + 1, r + 1), (c + 1, c + 1)))
    return there | ndimage.binary_closing(wide, box)[r + 1 : -r - 1, c + 1 : -c - 1]


def patches(
    field, folder, z0, z1, shift, core=230.0, confidence=0.1, scan=None, pitch=8, size=(64, 96), fill=0.25, gap=32, name="pelurus", say=None
):
    """Every winding as patches of size[0] x size[1] nodes, pitch voxels apart, in two sets offset by half a patch.
    Nodes without papyrus and nodes with a CT coherence below `confidence` are left out, but holes and cracks up to `gap` voxels
    wide are filled with the line W = k that runs on through them: villa's fitter uses only the largest connected part of a patch,
    and a crack one node wide would cost it all that lies beyond. With `scan`, the Volume the field was made on, the nodes are
    moved onto the middle of their sheets (see settle). Returns the number of patches and one numbered point (z, y, x, winding) per
    patch, at least 20 degrees from the place where the fitter begins a turn (see anchor)."""
    z = np.arange(z0, z1, pitch).astype(float)
    centre = field.umbilicus(z)
    fewest = fill * min(size[0], len(z)) * size[1]
    cut, windings, anchors = {}, {}, {}
    for k, (nodes, good) in follow(field, z, pitch / 2, say=say, gaps=True).items():
        i, j = np.nonzero(good)
        nodes, number = nodes.astype(float), k + shift
        good[i, j] = field.confidence(np.c_[z[i], nodes[i, j]]) >= confidence
        outside = np.hypot(*np.moveaxis(nodes - centre[:, None], 2, 0)) >= core  # False where the line does not exist
        good &= outside
        if good.sum() < 200:
            continue
        good = close_gaps(good, gap // pitch, 2 * gap // pitch) & outside
        for half in range(2):
            for i0 in range(-half * size[0] // 2, len(z), size[0]):
                a, b = max(i0, 0), min(i0 + size[0], len(z))
                if b - a < 4 or good[a:b].sum() < 100:
                    continue
                rows = evenly(nodes[a:b], good[a:b], pitch)
                for j0 in range(-half * size[1] // 2, rows.shape[1], size[1]):
                    p, q = max(j0, 0), min(j0 + size[1], rows.shape[1])
                    yx = rows[:, p:q]
                    v = np.isfinite(yx).all(2)
                    if v.sum() <= fewest:
                        continue
                    xyz = np.stack([yx[..., 1], yx[..., 0], np.broadcast_to(z[a:b, None], v.shape)], -1)
                    whole = np.full((*size, 3), np.nan, np.float32)
                    whole[a - i0 : b - i0, p - j0 : q - j0] = np.where(v[..., None], xyz, np.nan)
                    label = f"{name}_w{number:03d}_{'ab'[half]}{i0 // size[0] + half:03d}_{j0 // size[1] + half:03d}"
                    cut[label], windings[label] = whole, k
                    dy, dx = np.moveaxis(yx - centre[a:b, None], 2, 0)
                    to_cut = np.abs(np.arctan2(dy, dx if field.sense > 0 else -dx))  # CW: the cut lies on the +x side
                    u = anchor(v, np.nan_to_num(to_cut) >= np.radians(20))
                    if u is not None:
                        anchors[label] = u[0] + a - i0, u[1] + p - j0
    if scan is not None and cut:
        moved = settle(cut, field, scan, pitch, windings, say=say or (lambda *a, **b: None))
        middle, far = np.nanpercentile(np.abs(np.concatenate([d.ravel() for d in moved.values()])), [50, 95])
        if say:
            say(f"patches moved onto their sheets: half of the nodes by more than {middle:.1f} voxels, 5 % by more than {far:.1f}", flush=True)

    def write(label):
        frame = dict(winding=windings[label] + shift, volume=field.volume, level=field.level)
        write_tifxyz(f"{folder}/{label}", np.where(np.isfinite(cut[label]), cut[label], -1), label, 1 / pitch, **frame)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(write, cut))
    numbered = [(*cut[label][u][::-1], windings[label] + shift) for label, u in anchors.items()]
    return len(cut), np.array(numbered, float).reshape(-1, 4)


def write_numbers(path, numbered, group=8):
    """Points (z, y, x, winding) as a VC3D point collection file, in random groups; every point has its own id."""
    order, sets = np.random.default_rng(1).permutation(len(numbered)), {}
    for a in range(0, len(order), group):
        points = {
            str(a + i + 1): dict(creation_time=0, p=[float(v) for v in numbered[j, :3][::-1]], wind_a=int(numbered[j, 3]))
            for i, j in enumerate(order[a : a + group])
        }
        n = a // group + 1
        sets[str(n)] = dict(name=f"pelurus_{n:05d}", color=[0.2, 0.5, 0.9], metadata=dict(winding_is_absolute=True), points=points)
    json.dump(dict(vc_pointcollections_json_version="1", collections=sets), open(path, "w"))


def outer_shell(field, folder, z0, z1, step=4, angles=720, margin=20.0):
    """The outermost papyrus of the field at every angle, `margin` voxels further out, as one tifxyz.

    The fitter leaves out pairs of crossings that lie beyond the shell. This is the edge of the papyrus and not a winding, so
    loss_weight_shell_outer, which pulls one winding onto the shell, should be 0. The rows are 4 slices apart because the
    fitter's confidence in a shell fades between rows: at 20 slices it falls below the default shell_min_confidence.
    """
    z = np.arange(z0, z1 + step, step).clip(z0, z1).astype(float)
    centre, edge = field.umbilicus(z), np.zeros((len(z), angles))
    for part in getattr(field, "parts", [field]):
        for i in np.flatnonzero((z >= part.z_range[0]) & (z <= part.z_range[1])):
            layer = min(int((z[i] - part.lo[0]) // part.h[0]), len(part.mask) - 1)
            y, x = np.nonzero(part.mask[layer].cpu().numpy())
            dy, dx = part.axis[1][y] - centre[i, 0], part.axis[2][x] - centre[i, 1]
            column = ((np.arctan2(dy, dx) / TAU + 0.5) * angles).astype(int) % angles
            np.maximum.at(edge[i], column, np.hypot(dy, dx))
    edge = np.max([np.roll(edge, k, 1) for k in (-1, 0, 1)], 0)  # close to the axis a cell is wider than a column
    theta, r = (np.arange(angles) + 0.5) * TAU / angles - np.pi, edge + margin
    xyz = np.stack([centre[:, 1:] + r * np.cos(theta), centre[:, :1] + r * np.sin(theta), np.broadcast_to(z[:, None], r.shape)], -1)
    xyz[edge == 0] = -1
    write_tifxyz(folder, xyz, "outer_shell", 1 / step, volume=field.volume, level=field.level)


def write_inputs(field, folder, z0, z1, core=230.0, confidence=0.1, shift=None, scan=None, say=print):
    """Write all four into `folder`, which must be new or empty, and return what they hold. `scan`: see patches."""
    a, b = covered(field, z0, z1, 32)
    new_folder(folder)
    shift = number_shift(field, shift, core, say)
    frame = dict(volume=field.volume, level=field.level)
    origins, steps, t, levels, start, offsets = normal_rays(field, np.arange(a + 16, b, 32.0), core, confidence=confidence, say=say)
    write_store(f"{folder}/winding_inference", origins, steps, t, levels + shift, start + shift, offsets, **frame)
    say(f"{len(origins)} rays, {len(t)} crossings", flush=True)
    outer_shell(field, f"{folder}/outer_shell", a, b)
    count, numbered = patches(field, f"{folder}/verified_patches", a, b, shift, core, confidence, scan, say=say)
    low = numbered[:, 3] < 1
    if low.any():
        say(f"{low.sum()} of {len(low)} winding numbers are below 1 and left out: villa's fitter takes none of them. A larger --shift keeps them", flush=True)
        numbered = numbered[~low]
    write_numbers(f"{folder}/abs_winding.json", numbered)
    if len(numbered):
        found = f"windings {int(numbered[:, 3].min())}-{int(numbered[:, 3].max())}"
        say(f"{count} patches, {len(numbered)} of them numbered, {found}", flush=True)
    else:
        say(
            f"no numbered patch: no winding has enough papyrus with a coherence of {confidence} outside radius {core:.0f} in "
            f"z {a:.0f}-{b:.0f}. Try more slices (--z), or a smaller --core or --confidence",
            flush=True,
        )
    return dict(**frame, z=[a, b], shift=shift, rays=len(origins), crossings=len(t), patches=count, numbers=len(numbered), settled=scan is not None)
