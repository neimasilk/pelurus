"""Finished windings next to ATLAS patches, with sheetvote's judge, unchanged, and one row per patch in the output.

    python judge_windows.py judge PHerc1218 ATLAS --z 11000 12500 --axis umbilicus.json --sheetvote sheetvote \\
        --out table.csv pelurus=OUR_SURFACES sheetwalk=WINDINGS
    python judge_windows.py compare window1.csv window2.csv pelurus sheetwalk

ATLAS is the folder that sheetvote's bench/atlas15k.py writes for the scroll. A patch vertex is met when a winding runs within
6 voxels of it, and right when that is the winding on which most of its patch lies. `compare` gives the difference between two
columns of a table: over the area of all patches, with the patches drawn again 4,000 times in blocks of 1,500 voxels, and with
several tables also the mean of the windows, equal weight each. Few blocks make that interval too narrow, so a second one stands
behind it, from a jackknife over the same blocks and the t distribution. The tables of villa's fitter in results/fitter can be read too."""
import argparse
import csv
import os
import sys
import tempfile
from pathlib import Path

import numpy as np


def judge(a):
    sys.path[:0] = [str(Path(a.sheetvote) / "bench"), a.sheetvote]
    import windings_judge as official
    from scipy.ndimage import binary_erosion
    from sheetvote import scrolls, tifxyz
    scroll = scrolls.find(a.scroll)
    low, high = a.z
    patches = []
    for f in sorted(Path(a.atlas).glob("*/meta.json")):
        p = tifxyz.read_tifxyz(f.parent)[0]
        inside = binary_erosion(np.isfinite(p[..., 0]), np.ones((3, 3))) & (p[..., 0] >= low) & (p[..., 0] < high)
        p = np.dstack([p, official.normals(p)])[inside]
        if len(p) >= official.LEAST:
            patches.append(p)
    columns = {}
    with tempfile.TemporaryDirectory() as d:
        axis = Path(d) / "axis.json"
        official.middle_line(scroll, a.axis, axis)
        sense = {True: -1, False: 1, None: 0}[scroll.top_down]
        for item in a.windings:
            name, folder = item.split("=", 1)
            place, number, s = official.numbers_of(folder, low, high, axis, scroll.volume, sense, os.cpu_count())
            columns[name] = official.judge(patches, place, number, s, axis)
    size = next(iter(columns.values()))[:, 0]
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["z", "y", "x", "vertices"] + [f"{n}_{k}" for n in columns for k in ("met", "right")])
        for i, p in enumerate(patches):
            w.writerow(["%.1f" % v for v in p[:, :3].mean(0)] + [size[i]] + [v for c in columns.values() for v in c[i, 1:]])


def one_window(table, first, second, random):
    """For each question its label, the shares of the two methods, their difference in 4,000 draws of the blocks and with one block left out"""
    with open(table) as f:
        rows = list(csv.DictReader(f))
    there = [k[: -len("_right")] for k in rows[0] if k.endswith("_right")]
    for m in (first, second):
        if m not in there:
            sys.exit(f"{m} is not in {table}. It has: {', '.join(there)}")
    both = [r for r in rows if r[f"{first}_right"] and r[f"{second}_right"]]
    if len(both) < len(rows):
        print(f"{len(rows) - len(both)} patches that villa's fitter dropped in one of its runs are left out")
    rows = both
    get = lambda k: np.array([float(r[k]) for r in rows])
    block = np.unique(np.floor(np.stack([get(k) for k in "zyx"], 1) / 1500), axis=0, return_inverse=True)[1].ravel()
    n = block.max() + 1
    per = lambda v: np.bincount(block, v, n)
    draw = random.integers(0, n, (4000, n))
    size = per(get("vertices" if "vertices" in rows[0] else "area"))
    right = [per(get(f"{m}_right")) for m in (first, second)]
    ask = [("right, of all the area", right, [size, size])]
    if f"{first}_met" in rows[0]:
        met = [per(get(f"{m}_met")) for m in (first, second)]
        ask.append(("on another winding, of what is met", [m - r for m, r in zip(met, right)], met))
    print(f"{os.path.basename(table)}: {len(rows)} patches in {n} blocks; {first}, {second}")
    found = []
    for label, top, bottom in ask:
        share = [100 * t.sum() / b.sum() for t, b in zip(top, bottom)]
        drawn = [100 * t[draw].sum(1) / b[draw].sum(1) for t, b in zip(top, bottom)]
        without = [100 * (t.sum() - t) / np.maximum(b.sum() - b, 1e-9) for t, b in zip(top, bottom)]
        found.append((label, share, drawn[0] - drawn[1], without[0] - without[1]))
        show(label, share, found[-1][2], [found[-1][3]])
    return found


def jackknife(difference, without):
    """95 % interval of the mean of independent windows; `without`: per window the differences with one block left out"""
    from scipy.stats import t
    sizes = np.array([len(w) for w in without])
    if (sizes < 2).any():
        return difference - np.inf, difference + np.inf
    each = np.array([(n - 1) / n * ((w - w.mean()) ** 2).sum() for n, w in zip(sizes, without)]) / len(without) ** 2
    if not each.sum():
        return difference, difference
    half = t.ppf(0.975, each.sum() ** 2 / (each**2 / (sizes - 1)).sum()) * np.sqrt(each.sum())
    return difference - half, difference + half


def show(label, share, drawn, without):
    difference = share[0] - share[1]
    print("%-36s %5.1f %5.1f   %+.1f [%+.1f, %+.1f]   jackknife [%+.1f, %+.1f]"
          % (label, *share, difference, *np.percentile(drawn, [2.5, 97.5]), *jackknife(difference, without)))


def compare(a):
    windows = [one_window(table, a.first, a.second, np.random.default_rng(j)) for j, table in enumerate(a.tables)]
    if len(windows) > 1:
        print(f"mean of the {len(windows)} windows, equal weight each")
        for same in zip(*windows):
            show(same[0][0], np.mean([w[1] for w in same], 0), np.mean([w[2] for w in same], 0), [w[3] for w in same])


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = q.add_subparsers(dest="what", required=True)
    j = s.add_parser("judge")
    j.add_argument("scroll")
    j.add_argument("atlas")
    j.add_argument("windings", nargs="+", metavar="NAME=FOLDER")
    j.add_argument("--z", type=int, nargs=2, required=True)
    j.add_argument("--axis", required=True)
    j.add_argument("--sheetvote", required=True, help="folder of the repository")
    j.add_argument("--out", required=True)
    c = s.add_parser("compare")
    c.add_argument("tables", nargs="+")
    c.add_argument("first")
    c.add_argument("second")
    a = q.parse_args()
    globals()[a.what](a)
