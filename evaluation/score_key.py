"""Score winding numbers against the answer key of make_key.py.

    python score_key.py --key "key_z{z}.npz" --z 5904 6528 --field "ours=ours_z{z}.npz" --field "fit=fit_z{z}.npz"

Every field file holds one array `W` (or name another one: `file.npz::Wk`) with a winding number for each point of the key,
NaN where the method says nothing. Printed per method, as the mean over the slabs:

    pairs      two crossings on one ray, k windings apart in the key: right if the method also counts k (rounded).
               Groups k = 1, 2-5, 6-9, 10-15. No constant is fitted.
    in 1/4     share of the points within a quarter (a half) of a winding of the key, after one constant per slice
    in 1/2

Points marked unsure and the surfaces 45-47 (46 changes sheet) are left out; --drop leaves out more. The first field is
compared with every other one on the points that both fill. The interval is a jackknife over sectors of the scroll (60
degrees by default, the same sectors left out of all slabs at once, t distribution). `--empty-is-wrong` counts NaN as an
error instead.
"""
import argparse

import numpy as np
from scipy.stats import t as student

T95 = {5: 2.571, 11: 2.201, 29: 2.045}  # as in the published intervals (sectors of 60, 30 and 12 degrees)
GROUPS = ((1, 1), (2, 5), (6, 9), (10, 15))
NAMES = ("pairs 1", "2-5", "6-9", "10-15", "in 1/4", "in 1/2")


def read(spec, n):
    f, _, k = spec.partition("::")
    w = np.load(f)[k or "W"].astype(float)
    if len(w) != n:
        raise SystemExit("%s holds %d numbers, the key %d points" % (spec, len(w), n))
    return w


def residual(w, key, slice_, use):
    """w - N per slice, less one constant: the median inside the window of one winding that holds most points"""
    out = np.full(len(w), np.nan)
    for i in np.unique(slice_[use]):
        m = use & (slice_ == i)
        e = w[m] - key[m]
        s = np.sort(e)
        a = s[(np.searchsorted(s, s + 1) - np.arange(len(s))).argmax()]
        out[m] = e - np.median(e[(e >= a) & (e < a + 1)])
    return out


def count(K, fields, use, sectors):
    """array (measure, sector, field) of right answers and (measure, sector) of questions"""
    n, ray, per = K["N"].astype(int), K["ray"].astype(int), int(K["rays_per_slice"])
    t = np.mod(K["theta"].astype(float), 2 * np.pi)
    along = K["zyx"][:, 1] * np.sin(t) + K["zyx"][:, 2] * np.cos(t)
    sector = ray % per * sectors // per
    right, asked = np.zeros((6, sectors, len(fields))), np.zeros((6, sectors))
    p = np.flatnonzero(use)
    p = p[np.lexsort([along[p], ray[p]])]
    for d in range(1, 40):
        a, b = p[:-d], p[d:]
        same = ray[a] == ray[b]
        a, b = a[same], b[same]
        k, sign = np.abs(n[b] - n[a]), np.sign(n[b] - n[a])
        ok = [np.round(np.nan_to_num((w[b] - w[a]) * sign, nan=-99)) == k for w in fields]
        for g, (lo, hi) in enumerate(GROUPS):
            m = (k >= lo) & (k <= hi)
            asked[g] += np.bincount(sector[a[m]], minlength=sectors)
            for j, o in enumerate(ok):
                right[g, :, j] += np.bincount(sector[a[m]], weights=o[m], minlength=sectors)
    for j, w in enumerate(fields):
        r = np.abs(np.nan_to_num(residual(w, n, ray // per, use & np.isfinite(w)), nan=9))
        for g, lim in ((4, .25), (5, .5)):
            right[g, :, j] = np.bincount(sector[p], weights=r[p] < lim, minlength=sectors)
    asked[4:] = np.bincount(sector[p], minlength=sectors)
    return right, asked


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("--key", required=True, help="pattern with {z}")
    q.add_argument("--z", nargs="+", required=True)
    q.add_argument("--field", action="append", required=True, metavar="NAME=FILE[::ARRAY]", help="pattern with {z}")
    q.add_argument("--drop", type=int, nargs="*", default=[], help="more surfaces to leave out")
    q.add_argument("--sector", type=int, default=60, help="degrees")
    q.add_argument("--empty-is-wrong", action="store_true")
    a = q.parse_args()
    names, files = zip(*(f.split("=", 1) for f in a.field))
    nb = 360 // a.sector

    def score(cols):
        R, Q = [], []
        for z in a.z:
            K = np.load(a.key.replace("{z}", z))
            W = [read(files[j].replace("{z}", z), len(K["N"])) for j in cols]
            use = ~K["unsure"] & ~np.isin(K["surface"], [45, 46, 47] + a.drop)
            if not a.empty_is_wrong:
                use &= np.isfinite(W).all(0)
            r, n = count(K, W, use, nb)
            R.append(r), Q.append(n)
        return np.array(R), np.array(Q)                # slab, measure, sector[, field]

    print("%-26s" % "" + "".join("%9s" % n for n in NAMES))
    for j, n in enumerate(names):
        r, t = score([j])
        print("%-26s" % n[:26] + "".join("%9.1f" % v for v in 100 * (r[..., 0].sum(2) / t.sum(2)).mean(0)))
    for j in range(1, len(names)):
        r, t = score([0, j])
        gain = lambda keep: 100 * ((r[:, :, keep, 0] - r[:, :, keep, 1]).sum(2) / t[:, :, keep].sum(2)).mean(0)
        d = gain(np.arange(nb))
        left = np.array([gain(np.delete(np.arange(nb), b)) for b in range(nb)])
        e = (T95.get(nb - 1) or student.ppf(0.975, nb - 1)) * np.sqrt((nb - 1) / nb * ((left - left.mean(0)) ** 2).sum(0))
        print("%s - %s" % (names[0], names[j]))
        print("   " + "   ".join("%s %+.1f [%+.1f, %+.1f]" % (n, v, v - w, v + w) for n, v, w in zip(NAMES, d, e)))


if __name__ == "__main__":
    main()
