"""Answer key for a slab of PHerc. 0139 from the 37 published, hand-corrected surfaces (w023 .. w059).

    python make_key.py --z 5904 6096 --umbilicus umbilicus.json --out key_z5904.npz [--meshes FOLDER]

The surfaces are the tifxyz meshes `*-on-20250728140407-9.362um-t2.tifxyz` of the public bucket (downloaded into FOLDER when
they are missing). Rays leave the axis every degree in every eighth slice. Where a ray meets a surface we store the place and
the winding number N: the number of the surface, plus one for a full turn (the seam lies at theta = pi, the scroll turns
against theta). Two marks go with each point:

    unsure   a surface with another number passes within 4 voxels on the same ray, so one of the two is on the wrong sheet
    ray      index of the ray, -1 for the mesh nodes themselves (they are not scored)

No output of any model is read here.
"""
import argparse
import json
import os
import urllib.request

import numpy as np

BUCKET = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
TURN = 2 * np.pi
CLOSE = 4.0                                        # voxels


def axis(path):
    g = json.load(open(path))
    g = g.get("control_points", g) if isinstance(g, dict) else g
    g = np.array([[p["z"], p["y"], p["x"]] for p in g], float)
    g = g[g[:, 0].argsort()]
    return lambda z: np.stack([np.interp(z, g[:, 0], g[:, 1]), np.interp(z, g[:, 0], g[:, 2])], -1)


def fetch(folder, listing):
    """x.tif, y.tif, z.tif of every surface named in the list {winding: path in the bucket}"""
    for w, path in listing.items():
        d = os.path.join(folder, "w%03d" % int(w))
        os.makedirs(d, exist_ok=True)
        for k in "xyz":
            f = os.path.join(d, k + ".tif")
            if not os.path.exists(f):
                urllib.request.urlretrieve(BUCKET + path + k + ".tif", f + ".part")
                os.replace(f + ".part", f)


def unwrap(t):
    """angle of every mesh node without jumps along a row, then between rows"""
    u, last = np.full_like(t, np.nan), None
    for j in range(len(t)):
        b = np.flatnonzero(np.isfinite(t[j]))
        if len(b) < 2:
            continue
        u[j, b] = np.unwrap(t[j, b])
        if last is not None:
            both = np.isfinite(u[j]) & np.isfinite(u[last])
            if both.any():
                u[j] -= TURN * np.round(np.median(u[j, both] - u[last, both]) / TURN)
        last = j
    return u


def load(folder, centre):
    """all surfaces, with the branch of the angle shared by neighbouring surfaces"""
    import tifffile

    out = []
    for name in sorted(os.listdir(folder)):
        x, y, z = (tifffile.imread(os.path.join(folder, name, k + ".tif")).astype(float) for k in "xyz")
        p = np.stack([z, y, x], -1)
        ok = np.isfinite(p).all(-1) & (p[..., 0] > 0)
        d = np.full(p.shape[:2] + (2,), np.nan)
        d[ok] = p[ok][:, 1:] - centre(p[ok][:, 0])
        out.append(dict(w=int(name[1:]), p=p, ok=ok, t=unwrap(np.arctan2(d[..., 0], d[..., 1]))))
    out.sort(key=lambda m: m["w"])

    def cells(m):
        a = m["ok"] & np.isfinite(m["t"])
        t = np.mod(m["t"][a], TURN)
        return set(zip(np.floor(m["p"][..., 0][a] / 40).astype(int).tolist(), np.floor(t / np.radians(2)).astype(int).tolist(),
                       np.round((m["t"][a] - t) / TURN).astype(int).tolist()))

    before = None
    for m in out:
        now = cells(m)
        if before is not None:
            seen, votes = {}, {}
            for z, t, k in before:
                seen.setdefault((z, t), []).append(k)
            for z, t, k in now:
                for q in seen.get((z, t), ()):
                    votes[q - k] = votes.get(q - k, 0) + 1
            s = max(votes, key=votes.get) if votes else 0
            m["t"] = m["t"] + TURN * s
            now = {(z, t, k + s) for z, t, k in now}
        before = now
    return out


def number(w, t):
    """winding number on a surface: Phi = w - t / 2 pi + 1/2 grows smoothly, N counts from the seam at theta = pi"""
    return np.round(w - t / TURN + .5 - np.mod(np.pi - t, TURN) / TURN).astype(int)


def cut(m, z0, centre):
    """surface cut by the plane z0: one point per column (column, yx from the axis, angle)"""
    p, t, ok = m["p"], m["t"], m["ok"] & np.isfinite(m["t"])
    a, b = p[:-1, :, 0], p[1:, :, 0]
    with np.errstate(invalid="ignore"):
        hit = ok[:-1] & ok[1:] & ((a <= z0) != (b <= z0))
    c = np.flatnonzero(hit.any(0))
    if not len(c):
        return c, np.zeros((0, 2)), np.zeros(0)
    j = hit[:, c].argmax(0)
    g = (z0 - a[j, c]) / (b[j, c] - a[j, c])
    d = p[j, c, 1:] + g[:, None] * (p[j + 1, c, 1:] - p[j, c, 1:]) - centre(np.array([z0], float))[0]
    s, tt = np.arctan2(d[:, 0], d[:, 1]), t[j, c] + g * (t[j + 1, c] - t[j, c])
    return c, d, s + TURN * np.round((tt - s) / TURN)


def rays(m, z0, centre, t0, n):
    """crossings of the cut surface with n rays t0 + k * 2 pi / n: ray, radius, angle"""
    c, d, t = cut(m, z0, centre)
    if len(c) < 2:
        return np.zeros(0, int), np.zeros(0), np.zeros(0)
    s = np.flatnonzero((np.diff(c) == 1) & (np.abs(np.diff(t)) < .5) & (np.diff(t) != 0))
    step = TURN / n
    k0 = np.ceil((np.minimum(t[s], t[s + 1]) - t0) / step).astype(int)
    k1 = np.ceil((np.maximum(t[s], t[s + 1]) - t0) / step).astype(int)
    many = np.maximum(k1 - k0, 0)
    seg = np.repeat(s, many)
    k = np.repeat(k0, many) + np.arange(many.sum()) - np.repeat(np.cumsum(many) - many, many)
    th = t0 + k * step
    u, a = np.stack([np.sin(th), np.cos(th)], -1), d[seg]
    e = d[seg + 1] - a
    cross = lambda p, q: p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]
    return np.mod(k, n), ((a - (cross(a, u) / cross(e, u))[:, None] * e) * u).sum(-1), th


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("--z", type=int, nargs=2, required=True)
    q.add_argument("--umbilicus", required=True)
    q.add_argument("--out", required=True)
    q.add_argument("--meshes", default="pherc139_surfaces")
    q.add_argument("--list", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pherc139_surfaces.json"))
    q.add_argument("--n", type=int, default=360, help="rays per slice")
    a = q.parse_args()
    fetch(a.meshes, json.load(open(a.list)))
    centre = axis(a.umbilicus)
    zs = np.arange(a.z[0], a.z[1], 8.)[1:]
    rows = []
    for m in load(a.meshes, centre):
        for i, z0 in enumerate(zs):
            k, r, t = rays(m, z0, centre, np.pi / a.n, a.n)
            rows.append(np.stack([np.full(len(k), i), k, r, np.full(len(k), m["w"]), t, number(m["w"], t)], -1))
    rows = np.concatenate(rows)
    rows = rows[np.lexsort([rows[:, 2], rows[:, 1], rows[:, 0]])]
    i, r, t, n = rows[:, 0].astype(int), rows[:, 2], rows[:, 4], rows[:, 5].astype(int)
    ray = i * a.n + rows[:, 1].astype(int)
    near = (np.diff(ray) == 0) & (np.abs(np.diff(r)) < CLOSE) & (np.diff(n) != 0)
    unsure = np.r_[False, near] | np.r_[near, False]
    c = centre(zs)[i]
    zyx = np.stack([zs[i], c[:, 0] + r * np.sin(t), c[:, 1] + r * np.cos(t)], -1)
    np.savez_compressed(a.out, zyx=zyx.astype(np.float32), N=n.astype(np.int16), surface=rows[:, 3].astype(np.int16),
                        ray=ray.astype(np.int32), unsure=unsure, theta=t.astype(np.float32), rays_per_slice=a.n, z=np.array(a.z))
    print("%s: %d crossings, %.1f %% unsure" % (a.out, len(n), 100 * unsure.mean()))


if __name__ == "__main__":
    main()
