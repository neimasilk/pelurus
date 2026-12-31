"""Rays with counted crossings, in the format the official spiral fitter reads (`winding_inference_crossings`, version 1).

The team's own store is made by running a network along rays. Here a ray is only a way of asking the solved field:
its crossings are the places where W passes an integer.
"""
import hashlib
import json
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d

from .contours import TAU, along_line, lines


def along(field, lines):
    """W along lines (n, m, 3), each on the branch of its middle point"""
    n, m = lines.shape[:2]
    flat = lines.reshape(-1, 3)
    W, theta = field(flat).reshape(n, m), field.umbilicus.angle(flat).reshape(n, m)
    return W + field.sense * np.round((theta - theta[:, m // 2][:, None]) / TAU)


def direction_of_growth(field, points, step=8.0):
    """Unit vector in which the count grows, and windings per voxel, by central differences over +-step voxels"""
    G = np.zeros((len(points), 3))
    for k in range(3):
        e = np.zeros(3)
        e[k] = step
        a, b, c = along(field, np.stack([points - e, points, points + e], 1)).T
        up, down = np.isfinite(c) & np.isfinite(b), np.isfinite(a) & np.isfinite(b)
        rise, run = np.where(up, c - b, 0) + np.where(down, b - a, 0), step * (up.astype(float) + down)
        G[:, k] = np.where(run > 0, rise / np.maximum(run, 1e-9), np.nan)
    size = np.linalg.norm(G, axis=1)
    return G / np.maximum(size, 1e-9)[:, None], size


def crossings(t, v):
    """Where the count v(t) of one run of papyrus passes an integer: positions and integers"""
    v = gaussian_filter1d(v, 1.5, mode="nearest")
    f = np.floor(v)
    j = np.flatnonzero(np.abs(f[1:] - f[:-1]) == 1)
    level = np.maximum(f[j], f[j + 1])
    at = t[j] + (level - v[j]) / (v[j + 1] - v[j]) * (t[j + 1] - t[j])
    keep = np.ones(len(j), bool)
    keep[1:] = ~((np.diff(level) == 0) & (np.diff(at) < 4))  # a wiggle about one integer
    return at[keep], level[keep].astype(int)


def run_around(ok, middle, gap=3):
    """First and last sample of the run of papyrus that holds the middle; gaps up to `gap` samples are crossed"""
    a = b = middle
    while a > 0:
        near = np.flatnonzero(ok[max(0, a - 1 - gap) : a])
        if not len(near):
            break
        a = max(0, a - 1 - gap) + int(near[-1])
    while b < len(ok) - 1:
        near = np.flatnonzero(ok[b + 1 : b + 2 + gap])
        if not len(near):
            break
        b = b + 1 + int(near[0])
    return a, b


def sure_parts(ray, sure, level, least):
    """Crossings listed ray by ray, cut wherever one is not sure, and wherever the number does not go up by one. Between two sheets
    that got the same number W comes back down through it, and that crossing lies on no sheet. Returns the first crossing of every
    part that has at least `least` of them, the number in each, and which crossings lie in such a part"""
    first = np.flatnonzero(np.r_[True, (ray[1:] != ray[:-1]) | ~sure[1:] | ~sure[:-1] | (np.diff(level) != 1)])
    many = np.diff(np.r_[first, len(ray)])
    keep = sure[first] & (many >= least)
    return first[keep], many[keep], np.repeat(keep, many)


def normal_rays(
    field, z, core=230.0, every=8, spacing=32.0, length=384, least=4, confidence=0.1, batch=60000, say=print
):
    """Rays across the sheets, laid out as in the published stores: they start on every `every`-th winding, `spacing`
    voxels apart along the sheet, on the slices z, and run length / 2 voxels to either side. Crossings closer than
    `core` voxels to the axis are left out. A ray is cut at every crossing where the CT coherence is below `confidence`,
    because the count is most often wrong there, and the fitter compares all crossings of one ray with each other.
    Returns origins, steps, t, levels, start windings and offsets."""
    points, start = [], []
    phase = {}  # how far the next start lies along the winding, so that the starts of one slice do not line up with the last
    for i, slice_ in enumerate(z):
        found, close = lines(field, slice_, -np.pi)
        for k, (y, x, _) in found.items():
            if k % every:
                continue
            s, before = along_line(y, x), phase.get(k, i * 0.618 % 1.0)
            at = (np.arange(1, int(s[-1] / spacing + before) + 1) - before) * spacing
            phase[k] = (s[-1] / spacing + before) % 1.0
            y, x = np.interp(at, s, y), np.interp(at, s, x)
            ok = close(y, x)
            points.append(np.c_[np.full(ok.sum(), slice_), y[ok], x[ok]])
            start.append(np.full(ok.sum(), k))
    if not sum(map(len, points)):
        raise ValueError("the field has no papyrus on these slices, so no ray can start")
    points, start = np.concatenate(points), np.concatenate(start)
    step, density = direction_of_growth(field, points)
    out = points[:, 1:] - field.umbilicus(points[:, 0])
    out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
    good = np.isfinite(step).all(1) & (density > 1 / 60) & (density < 1 / 4) & ((step[:, 1:] * out).sum(1) > 0)
    points, start, step = points[good], start[good], step[good]
    say(f"{len(good)} places, {len(points)} rays", flush=True)
    t = np.arange(-length // 2, length // 2 + 1).astype(float)
    half, rows = len(t) // 2, []
    for a in range(0, len(points), batch):
        x, d = points[a : a + batch], step[a : a + batch]
        P = x[:, None] + t[None, :, None] * d[:, None]
        V = along(field, P)
        c = field.umbilicus(P[..., 0].reshape(-1)).reshape(len(x), len(t), 2)
        radius = np.hypot(P[..., 1] - c[..., 0], P[..., 2] - c[..., 1])
        for i in range(len(x)):
            ok = np.isfinite(V[i])
            near = np.flatnonzero(ok[half - 6 : half + 7])
            if not len(near):
                continue
            first, last = run_around(ok, half if ok[half] else half - 6 + int(near[0]))
            q = np.arange(first, last + 1)
            q = q[ok[q]]
            if len(q) < 40:
                continue
            at, level = crossings(t[q], V[i][q])
            outside = np.interp(at, t[q], radius[i][q]) >= core
            at, level = at[outside], level[outside]
            if len(at) >= least:
                rows.append((x[i], d[i], at, level, start[a + i]))
    if not rows:
        raise ValueError(f"no ray crosses {least} windings more than {core:.0f} voxels from the axis: give a smaller --core")
    o, d, at, level, s = zip(*rows)
    ray = np.repeat(np.arange(len(o)), [len(v) for v in at])
    o, d, at, level, s = np.array(o), np.array(d), np.concatenate(at), np.concatenate(level), np.array(s)
    sure = np.concatenate([
        field.confidence(o[ray[a : a + 2000000]] + at[a : a + 2000000, None] * d[ray[a : a + 2000000]]) >= confidence
        for a in range(0, len(ray), 2000000)
    ])
    first, many, inside = sure_parts(ray, sure, level, least)
    if not len(first):
        raise ValueError(f"no ray has {least} crossings in a row with a CT coherence of {confidence}: give a smaller --confidence")
    return o[ray[first]], d[ray[first]], at[inside], level[inside], s[ray[first]], np.r_[0, np.cumsum(many)]


def write_store(folder, origins, steps, t, levels, start, offsets, volume=None, level=None):
    """The store villa's `WindingInferenceStore` loads and verifies; coordinates are voxels of `level` of `volume`."""
    shard = f"{folder}/shard_0"
    os.makedirs(shard, exist_ok=True)
    arrays = dict(
        ray_origin_zyx=np.asarray(origins, np.float32),
        ray_step_zyx=np.asarray(steps, np.float32),
        seed_winding=np.asarray(start, np.int16),
        crossing_t=np.asarray(t, np.float32),
        crossing_level=np.asarray(levels, np.int16),
        crossing_offsets=np.asarray(offsets, np.int64),
    )
    listed = {}
    for name, v in arrays.items():
        path = f"{shard}/{name}.npy"
        np.save(path, v)
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        listed[name] = dict(file=name + ".npy", shape=list(v.shape), dtype=v.dtype.str, bytes=os.path.getsize(path), sha256=digest)
    sizes = dict(num_rays=len(origins), num_crossings=int(offsets[-1]))
    manifest = dict(
        artifact_type="winding_inference_crossings",
        format_version=1,
        coordinate_order="zyx",
        coordinate_space="voxels of the level the winding field was made on",
        shards=[dict(name="shard_0", arrays=listed, num_retained_rays=len(origins), **sizes)],
        source=dict(program="pelurus", volume=volume, level=level),
        **sizes,
    )
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    manifest["fingerprint"] = hashlib.sha256(canonical).hexdigest()
    with open(f"{folder}/manifest.json", "w") as f:
        f.write(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
