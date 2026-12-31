"""How far the count along the rays of a fitter input differs from the count of another winding field, for example of villa's sheet graph.

    python evaluation/compare_rays.py INPUTS/winding_inference FIELD.npz [--instead OTHER.npz] [--json OUT.json]

At every crossing of the rays it reads FIELD, on the branch of the ray's origin. For two crossings of one ray it then compares the
difference of their levels with the difference in FIELD. With --instead the levels are replaced by the count of a second field at the same
places. No label is used, and the numbers do not say which of the two counts is right.
"""
import argparse
import json

import numpy as np

from pelurus.field import open_field

NAMES = "ray_origin_zyx", "ray_step_zyx", "crossing_t", "crossing_level", "crossing_offsets"
BINS = (1, 4), (5, 9), (10, 14), (15, 19)


def counts(path, points, origins):
    """W at the points, each on the branch of its ray's origin"""
    field = open_field(path, aligned=False)
    turns = (field.umbilicus.angle(points) - field.umbilicus.angle(origins)) / (2 * np.pi)
    return np.asarray(field(points), float) + field.sense * np.round(turns)


def compare(level, count, ray):
    """Share of the pairs of crossings of one ray whose difference is another one by half a winding or more, by how far apart they are"""
    known = np.isfinite(level) & np.isfinite(count)
    d, ray, out = (count - level)[known], ray[known], {}
    for low, high in BINS:
        pairs = wrong = 0
        for k in range(low, high + 1):
            same = ray[k:] == ray[:-k]
            pairs += int(same.sum())
            wrong += int((np.abs(d[k:] - d[:-k])[same] >= 0.5).sum())
        out[f"{low}-{high} crossings apart"] = dict(pairs=pairs, differ_percent=round(100 * wrong / max(pairs, 1), 2))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("store", help="folder winding_inference of a fitter input")
    p.add_argument("field")
    p.add_argument("--instead")
    p.add_argument("--json")
    a = p.parse_args()
    origin, step, t, level, offsets = (np.load(f"{a.store}/shard_0/{n}.npy") for n in NAMES)
    ray = np.repeat(np.arange(len(origin)), np.diff(offsets))
    origins = origin[ray].astype(float)
    points = origins + t[:, None].astype(float) * step[ray]
    ours = counts(a.instead, points, origins) if a.instead else level.astype(float)
    result = dict(rays=len(origin), crossings=len(t), **compare(ours, counts(a.field, points, origins), ray))
    print(json.dumps(result, indent=1))
    if a.json:
        with open(a.json, "w", newline="\n") as f:
            f.write(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
