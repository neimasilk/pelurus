"""Finished surfaces at marks that people drew (test 10): the hidden marks of OneSheet's benchmark on Scroll 1.

    python surfaces_at_marks.py points SPIRAL DATASET --z 9900 10900 --out marks.npz
    python surfaces_at_marks.py score marks.npz --z 9900 10900 --axis umbilicus.json --sheetvote sheetvote \\
        --out PHercParis4_z9900-10900.csv --windings pelurus=OUR_SURFACES sheetwalk=WINDINGS
    python surfaces_at_marks.py compare PHercParis4_z9900-10900.csv

`points` writes the points of the marks as villa's fitter thins them out before it scores a fit on them. SPIRAL is the folder
spiral-fitting of villa at commit 5a4388f, DATASET the folder from which the benchmark scores a fit:
spiral-scroll.json, relative_windings.json, same_windings.json with the 35 arcs that were held back, and the folder fibers.

`score` asks the same of every method. The windings get their numbers as in sheetvote's judge, whose functions are used unchanged. A
point of a mark is met if the nearest point of a surface lies within 9 voxels of it, and the surface within 6 across the sheet. It is
right if the number there, followed along the mark and less what the mark itself counts, is the one that most points of the mark have.
A point without a surface is wrong. All coordinates are voxels of the 9.6 µm scan. It writes one row per mark.

`compare` prints the mean over the three kinds of marks, and the first method minus each other one with the 95 % interval of 10,000
draws of whole marks."""
import argparse
import csv
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

KINDS = ("arc", "fibre", "winding marks")
NEAREST, ACROSS = 9.0, 6.0


def points(a):
    folder, data, out, (low, high) = os.path.abspath(a.spiral), os.path.abspath(a.dataset), os.path.abspath(a.out), a.z
    sys.path.insert(0, folder)
    os.chdir(folder)  # villa's scripts look for each other here
    import config
    import fit_spiral
    import point_collection

    named = lambda v: getattr(getattr(v, "__init__", None), "__code__", None)
    settings = next(v for v in vars(config).values() if isinstance(v, type) and named(v) and "pcl_fiber_min_point_spacing" in named(v).co_names)()
    get = lambda k: settings[k] if hasattr(settings, "__getitem__") else getattr(settings, k)
    margin, spacing = get("patch_loss_z_margin"), get("pcl_unattached_pcl_min_point_spacing")
    marks = []
    for kind, name in ((2, "relative_windings.json"), (0, "same_windings.json")):
        inside = {}
        for key, mark in point_collection.load_point_collection(f"{data}/{name}").items():
            items, best, start = sorted(mark["points"].items(), key=lambda kv: int(kv[0])), (0, 0), 0
            for i, (_, p) in enumerate(items):  # the longest run of points inside the window
                if "p" in p:
                    p.setdefault("zyx", np.asarray([p["p"][2], p["p"][1], p["p"][0]], np.float32))
                if not low - margin <= p["zyx"][0] < high + margin:
                    start = i + 1
                elif i + 1 - start > best[1] - best[0]:
                    best = (start, i + 1)
            if best[1] - best[0] >= 2:
                mark["points"] = dict(items[slice(*best)])
                inside[key] = mark
        point_collection.normalise_pcl_winding_annotations(inside)
        strips = [fit_spiral.regular_unattached_strip(key, mark, spacing) for key, mark in inside.items()]
        marks += [(kind, s) for s in strips if s is not None]
    with open(f"{data}/spiral-scroll.json") as f:
        shape = json.load(f)["base_shape_zyx"]
    owner = point_collection if hasattr(point_collection, "load_fiber_point_collections") else fit_spiral
    fibres, _ = owner.load_fiber_point_collections(
        f"{data}/fibers", 100000, min_point_spacing=get("pcl_fiber_min_point_spacing"), base_shape_zyx=shape
    )
    _, strips, *_ = fit_spiral.materialize_fiber_fit_inputs(
        {str(k): v for k, v in fibres.items()}, {}, z_begin=low, z_end=high, z_margin=margin, min_point_spacing=spacing,
        use_links=get("pcl_use_fiber_links"), use_pending_links=get("pcl_use_pending_fiber_links"),
        vertical_min_z_fraction=get("pcl_vertical_fiber_min_z_fraction"),
        vertical_min_auto_certainty=get("pcl_vertical_fiber_min_auto_certainty"), vertical_radial_offset=0.0,
    )
    marks += [(1, s) for s in strips]
    np.savez_compressed(
        out, zyx=np.concatenate([s["zyxs"] for _, s in marks]), winding=np.concatenate([s["windings"] for _, s in marks]),
        mark=np.repeat(np.arange(len(marks)), [len(s["zyxs"]) for _, s in marks]), kind=np.array([k for k, _ in marks]),
    )
    for k, name in enumerate(KINDS):
        print(f"{name}: {sum(j == k for j, _ in marks)} marks, {sum(len(s['zyxs']) for j, s in marks if j == k)} points")


def at_marks(q, angle_of, place, number, sense):
    """For every point of the marks: whether a surface is met there, and whether its number is the one of the mark"""
    from scipy.spatial import cKDTree

    zyx, mark = q["zyx"].astype(float), q["mark"]
    whole = angle_of(zyx)
    for k in range(len(q["kind"])):
        whole[mark == k] = np.unwrap(whole[mark == k])
    far, near = cKDTree(place).query(zyx, k=16, distance_upper_bound=NEAREST + 3, workers=-1)
    met, there = far[:, 0] <= NEAREST, np.full(len(zyx), np.nan)
    begin = angle_of(place[np.where(met, near[:, 0], 0)])
    for t in np.flatnonzero(met):
        i = near[t][np.isfinite(far[t])]
        first = i[0]
        sheet = place[i[number[i] == number[first]]].astype(float)
        middle, across = sheet.mean(0), far[t, 0]
        if len(sheet) >= 5:
            _, size, axes = np.linalg.svd(sheet - middle, full_matrices=False)
            if size[1] > 2:  # not all on one line: the distance to their plane
                across = abs((zyx[t] - middle) @ axes[2])
        met[t] = across <= ACROSS
        if met[t]:  # carried to the angle of the point, so that a turn which begins between the two does not count
            there[t] = number[first] - sense * np.rint((whole[t] - begin[t]) / (2 * np.pi)) - q["winding"][t]
    right = np.zeros(len(zyx), bool)
    for k in range(len(q["kind"])):
        on = np.flatnonzero((mark == k) & met)
        if len(on):
            values, times = np.unique(np.rint(there[on]), return_counts=True)
            right[on] = np.rint(there[on]) == values[times.argmax()]
    return met, right


def score(a):
    sys.path[:0] = [str(Path(a.sheetvote) / "bench"), a.sheetvote]
    import windings_judge as official
    from sheetvote import scrolls

    q, scroll = dict(np.load(a.marks)), scrolls.find(a.scroll)
    per = lambda v: np.bincount(q["mark"], v, len(q["kind"])).astype(int)
    columns = {}
    with tempfile.TemporaryDirectory() as d:
        axis = Path(d) / "axis.json"
        official.middle_line(scroll, a.axis, axis)
        for name, folder in (v.split("=", 1) for v in a.windings):
            sense = {True: -1, False: 1, None: 0}[scroll.top_down]
            place, number, sense = official.numbers_of(folder, *a.z, axis, scroll.volume, sense, os.cpu_count())
            met, right = at_marks(q, lambda p: official.polar(axis, p)[0].copy(), place, number, sense)
            columns[f"{name}_met"], columns[f"{name}_right"] = per(met), per(right)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "points", *columns])
        w.writerows(zip([KINDS[k] for k in q["kind"]], per(np.ones(len(q["mark"]))), *columns.values()))
    compare(argparse.Namespace(table=a.out))


def compare(a):
    with open(a.table) as f:
        rows = [r for r in csv.DictReader(f) if int(r["points"])]
    get = lambda k: np.array([float(r[k]) for r in rows])
    size, kinds = get("points"), [np.flatnonzero([r["kind"] == k for r in rows]) for k in KINDS]
    methods = [k[: -len("_right")] for k in rows[0] if k.endswith("_right")]
    share = lambda v: [100 * v[i].sum() / size[i].sum() for i in kinds]
    for m in methods:
        right, met = share(get(f"{m}_right")), share(get(f"{m}_met"))
        line = "%-28s %5.1f   %s" % (m, np.mean(right), " / ".join(f"{name} {v:.1f}" for name, v in zip(KINDS, right)))
        line += "   | met " + " / ".join("%.1f" % v for v in met)
        if m != methods[0]:
            apart, draw = get(f"{methods[0]}_right") - get(f"{m}_right"), np.random.default_rng(0)
            drawn = [i[draw.integers(0, len(i), (10000, len(i)))] for i in kinds]
            drawn = np.mean([100 * apart[d].sum(1) / size[d].sum(1) for d in drawn], 0)
            line += "   | %s minus this: %+.1f [%+.1f, %+.1f]" % (methods[0], np.mean(share(apart)), *np.percentile(drawn, [2.5, 97.5]))
        print(line)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="command", required=True)
    c = s.add_parser("points")
    c.add_argument("spiral")
    c.add_argument("dataset")
    c.add_argument("--z", type=float, nargs=2, required=True)
    c.add_argument("--out", required=True)
    c = s.add_parser("score")
    c.add_argument("marks")
    c.add_argument("--scroll", default="PHercParis4")
    c.add_argument("--z", type=int, nargs=2, required=True)
    c.add_argument("--axis", required=True)
    c.add_argument("--sheetvote", required=True, help="a checkout of sheetvote, commit e114c83")
    c.add_argument("--windings", nargs="+", required=True, metavar="NAME=FOLDER")
    c.add_argument("--out", required=True)
    c = s.add_parser("compare")
    c.add_argument("table")
    a = p.parse_args()
    {"points": points, "score": score, "compare": compare}[a.command](a)


if __name__ == "__main__":
    main()
