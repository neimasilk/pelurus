"""Do neighbouring sheets get different numbers? A measure of our own, for any set of finished windings.

    python neighbouring_sheets.py count PHerc1545 ATLAS_15K ATLAS_30K --z 8000 9500 --axis umbilicus.json --sheetvote sheetvote \\
        --out PHerc1545_z8000-9500.csv --windings pelurus=OUR_SURFACES sheetwalk=WINDINGS maxunroll=WINDINGS
    python neighbouring_sheets.py compare PHerc1545_z8000-9500.csv PHerc1203_z6000-7500.csv

ATLAS_15K and ATLAS_30K are the folders that sheetvote's bench/atlas15k.py writes for the scroll; one of them is enough. Where two
patches face each other through the papyrus, 8 to 40 voxels apart and with parallel normals, their vertices lie on two sheets for
certain, and the outer one should have the larger winding number. A vertex gets its number from the windings as in sheetvote's
judge, whose functions are used unchanged: a winding within 6 voxels along the normal.

`count` writes one row per block of 1,500 voxels: the vertices that have a partner, and per method how many of them have the larger
number on the outer sheet (right), the same on both (same) or the larger one on the inner (reversed). The rest has no surface at one
end or at both. `compare` prints the shares, and the first method minus each other one with the 95 % interval of 4,000 draws of the
blocks: the right ones among all, and the same or reversed ones among those with two numbers. With several files also the mean of
the windows, equal weight each."""
import argparse
import csv
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

BLOCK, NEAREST, FARTHEST = 1500, 8, 40


def partners(points, outwards, patch):
    """For every vertex the nearest one of another patch straight outwards of it, 8 to 40 voxels away; -1 where there is none"""
    from scipy.spatial import cKDTree

    tree = cKDTree(points)
    apart = np.median(tree.query(points[::50], k=2)[0][:, 1])  # of neighbouring vertices of a patch
    aside = 0.75 * apart * np.sqrt(2) + 1
    best, partner = np.full(len(points), np.inf), np.full(len(points), -1)
    for reach in range(6, 43, 4):
        far, index = tree.query(points + reach * outwards, k=8, distance_upper_bound=aside + 4, workers=-1)
        for k in range(8):
            there = np.isfinite(far[:, k])
            i = np.where(there, index[:, k], 0)
            parallel = (outwards * outwards[i]).sum(1)
            step = points[i] - points
            through = (step * outwards[i]).sum(1) / np.where(np.abs(parallel) > 0.1, parallel, np.nan)
            off = np.linalg.norm(step - through[:, None] * outwards, axis=1)
            take = there & (patch[i] != patch) & (parallel > 0.8) & (off <= aside)
            take &= (through >= NEAREST) & (through <= FARTHEST) & (through < best)
            best[take], partner[take] = through[take], i[take]
    return partner


def count(a):
    sys.path[:0] = [str(Path(a.sheetvote) / "bench"), a.sheetvote]
    import windings_judge as official
    from scipy.ndimage import binary_erosion
    from scipy.spatial import cKDTree
    from sheetvote import scrolls, tifxyz

    windings = [v.split("=", 1) for v in a.windings]
    scroll, (low, high) = scrolls.find(a.scroll), a.z
    patches = []
    for f in (f for folder in a.atlas for f in sorted(Path(folder).glob("*/meta.json"))):
        p = tifxyz.read_tifxyz(f.parent)[0]
        inside = binary_erosion(np.isfinite(p[..., 0]), np.ones((3, 3))) & (p[..., 0] >= low) & (p[..., 0] < high)
        p = np.dstack([p, official.normals(p)])[inside]
        if len(p) >= official.LEAST:
            patches.append(p)
    all_of_them = np.concatenate(patches)
    points, outwards = all_of_them[:, :3], all_of_them[:, 3:].copy()
    patch = np.repeat(np.arange(len(patches)), [len(p) for p in patches])
    counts = {}
    with tempfile.TemporaryDirectory() as d:
        axis = Path(d) / "axis.json"
        official.middle_line(scroll, a.axis, axis)
        angle, radius = official.polar(axis, points)[:2]
        side = np.sign(official.polar(axis, points + 2 * outwards)[1] - radius)
        outwards *= np.where(side == 0, 1, side)[:, None]
        partner = partners(points, outwards, patch)
        inner = np.flatnonzero(partner >= 0)
        outer = partner[inner]
        block, of = np.unique(np.floor(points[inner].astype(np.float32) / BLOCK).astype(int), axis=0, return_inverse=True)
        per = lambda v: np.bincount(of.ravel(), v, len(block)).astype(int)
        tree = cKDTree(points)
        for name, folder in windings:
            sense = {True: -1, False: 1, None: 0}[scroll.top_down]
            place, number, s = official.numbers_of(folder, low, high, axis, scroll.volume, sense, os.cpu_count())
            near = np.isfinite(tree.query(place, distance_upper_bound=2 * official.NEAR, workers=-1)[0])
            place, number = place[near], number[near]
            far, i = cKDTree(place).query(points, distance_upper_bound=official.NEAR + official.APART, workers=-1)
            met = np.isfinite(far)
            met[met] = np.abs(((place[i[met]] - points[met]) * outwards[met]).sum(1)) <= official.NEAR
            i = np.where(met, i, 0)
            at = official.polar(axis, place)[0]

            def number_at(vertex):  # carried to the angle of the inner vertex, so that a turn which begins between the two does not count
                b = at[i[vertex]]
                return number[i[vertex]] - s * np.rint((official._near(b, angle[inner]) - b) / official.TURN).astype(int)

            both, more = met[inner] & met[outer], number_at(outer) - number_at(inner)
            counts[name] = [per(both & (more >= 1)), per(both & (more == 0)), per(both & (more < 0))]
        size = per(np.ones(len(inner)))
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["z", "y", "x", "vertices"] + [f"{n}_{k}" for n in counts for k in ("right", "same", "reversed")])
        for j, corner in enumerate(block * BLOCK):
            w.writerow([*corner, size[j], *(v[j] for c in counts.values() for v in c)])
    print(f"{len(patches)} patches, {len(points)} vertices, {len(inner)} with a partner, {len(block)} blocks")


def compare(a):
    draw, windows = np.random.default_rng(0), []
    for name in a.tables:
        with open(name) as f:
            rows = list(csv.DictReader(f))
        get = lambda k: np.array([float(r[k]) for r in rows])
        methods = [k[: -len("_right")] for k in rows[0] if k.endswith("_right")]
        # per block: right, same or reversed, with two numbers, all
        table = {}
        for m in methods:
            right, wrong = get(f"{m}_right"), get(f"{m}_same") + get(f"{m}_reversed")
            table[m] = np.stack([right, wrong, right + wrong, get("vertices")], 1)
        windows.append((table, draw.integers(0, len(rows), (4000, len(rows)))))
    methods = [m for m in windows[0][0] if all(m in t for t, _ in windows)]
    shares = lambda s: np.stack([100 * s[..., 0] / s[..., 3], 100 * s[..., 1] / np.maximum(s[..., 2], 1)])

    def show(title, group):
        print(title)
        value = {m: np.mean([shares(t[m].sum(0)) for t, _ in group], 0) for m in methods}
        drawn = {m: np.mean([shares(t[m][d].sum(1)) for t, d in group], 0) for m in methods}
        for m in methods:
            line = "  %-12s right %5.1f   same or reversed %4.1f" % (m, *value[m])
            for k, label in enumerate(("right", "same or reversed")):
                if m != methods[0]:
                    low, high = np.percentile(drawn[methods[0]][k] - drawn[m][k], [2.5, 97.5])
                    line += "   | %s minus this, %s: %+.1f [%+.1f, %+.1f]" % (methods[0], label, value[methods[0]][k] - value[m][k], low, high)
            print(line)

    for name, window in zip(a.tables, windows):
        table, d = window
        show(f"{os.path.basename(name)}: {int(table[methods[0]][:, 3].sum())} vertices in {d.shape[1]} blocks", [window])
    if len(windows) > 1:
        show(f"mean of the {len(windows)} windows", windows)


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = q.add_subparsers(dest="what", required=True)
    c = s.add_parser("count")
    c.add_argument("scroll")
    c.add_argument("atlas", nargs="+")
    c.add_argument("--windings", nargs="+", metavar="NAME=FOLDER", required=True)
    c.add_argument("--z", type=int, nargs=2, required=True)
    c.add_argument("--axis", required=True)
    c.add_argument("--sheetvote", required=True, help="folder of the repository")
    c.add_argument("--out", required=True)
    k = s.add_parser("compare")
    k.add_argument("tables", nargs="+")
    a = q.parse_args()
    globals()[a.what](a)
