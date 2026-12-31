"""Score a winding field on the team's hand-drawn sheet lines of PHerc. 0332.

    python lines_332.py field.npz [more.npz ..] --lines FOLDER [--out result.json]
    python lines_332.py field.npz --self-test

A line follows one sheet in a CT slice, so the winding number along it should stay constant. The reading is that of the
team's slice_eval.py: every 8th point, broken lines (less than one turn, or a radius that grows by more than 60 voxels per
turn) left out, lines under 200 points skipped, the median of the line taken off. One thing is stricter: slice_eval.py drops
points without a value or more than 3 windings off, here they count as wrong.

    in 1/4, in 1/2     share of all points within a quarter (a half) of a winding of the median of their line
    jumps              places per 1,000 points where the number changes by more than a half
"""
import argparse
import glob
import json
import os

import numpy as np

from pelurus.field import open_field
from pelurus.umbilicus import Umbilicus

TURN = 2 * np.pi


def lines(folder, umbilicus):
    good, broken = {}, []
    for f in sorted(glob.glob(os.path.join(folder, "*.json"))):
        p = json.load(open(f))["line_points"]
        x = np.array([q["position"] if isinstance(q, dict) else q for q in p], float)[::8, ::-1] / 4       # z, y, x at 9.6 um
        name = os.path.basename(f)[:-5].rsplit("_", 1)[-1]
        d = x[:, 1:] - umbilicus(x[:, 0])
        t = np.unwrap(np.arctan2(d[:, 0], d[:, 1])) / TURN
        turns = np.ptp(t)
        slope = abs(np.polyfit(t, np.hypot(d[:, 0], d[:, 1]), 1)[0]) if turns > .1 else np.inf
        if turns < 1 or slope > 60:
            broken.append(name)
        else:
            good[name] = x
    return good, broken


def along(field, x):
    """winding number along a line, counted on across the cut of the angle"""
    t = field.umbilicus.angle(x)
    return field(x) - field.sense * np.round((np.unwrap(t) - t) / TURN)


def score(values):
    n = quarter = half = jumps = filled = 0
    for w in values.values():
        if len(w) < 200:
            continue
        r = w[np.isfinite(w)]
        n, filled = n + len(w), filled + len(r)
        if len(r) >= 20:
            e = np.abs(r - np.median(r))
            quarter, half = quarter + (e < .25).sum(), half + (e < .5).sum()
            jumps += (np.abs(np.diff(r)) > .5).sum()
    counted = dict(in_quarter=100 * quarter, in_half=100 * half, jumps_per_1000=1000 * jumps, filled=100 * filled)
    return dict(points=n, **{k: float(v / n) for k, v in counted.items()})


def shown(result):
    return " ".join("%s %.1f" % v for v in result.items())


def artificial(field, turns=3):
    """lines cut from the field itself: they must score 100, and must not when the turns are not counted on"""
    from pelurus.surfaces import radii

    z = np.linspace(field.z_range[0] + 40, field.z_range[1] - 40, 5)
    R, _, t, c = radii(field, z)
    out = {}
    for i in range(len(z)):
        for w in (12, 24, 36):
            p = []
            for u in range(turns):
                k = w + field.sense * u
                if 0 <= k < len(R):
                    p.append(np.c_[np.full(len(t), z[i]), c[i, 0] + np.sin(t) * R[k, i], c[i, 1] + np.cos(t) * R[k, i]])
            p = np.concatenate(p)
            p = p[np.isfinite(p).all(1)][::4]
            if len(p) > 200:
                out["%d_%d" % (i, w)] = p
    return out


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("fields", nargs="+")
    q.add_argument("--umbilicus", help="in voxels of the field's level (default: the one that is stored in the field)")
    q.add_argument("--lines")
    q.add_argument("--out")
    q.add_argument("--self-test", action="store_true")
    q.add_argument("--not-aligned", action="store_true", help="leave the drift of the count against the sheets in")
    a = q.parse_args()
    field = open_field(a.fields, Umbilicus(a.umbilicus) if a.umbilicus else None, aligned=not a.not_aligned)
    if a.self_test:
        L = artificial(field)
        print(f"{len(L)} artificial lines:", shown(score({n: along(field, x) for n, x in L.items()})))
        print("the same, turns not counted:", shown(score({n: field(x) for n, x in L.items()})))
        return
    L, broken = lines(a.lines, field.umbilicus)
    result = score({n: along(field, x) for n, x in L.items()})
    print("%d lines, left out: %s" % (len(L), " ".join(broken)))
    print(shown(result))
    if a.out:
        json.dump(result, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
