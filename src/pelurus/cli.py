"""pelurus read | solve | import | choose | inputs | surfaces"""
import argparse
import json
import os
import re

import numpy as np


def compare(fields):
    """Mean CT coherence (sigma 48 voxels) of several fields of one block, over the places where all have papyrus."""
    A = fields[0]
    cells = np.flatnonzero(A.mask.cpu().numpy())  # argwhere needs four times the memory, 11 GB for the whole of PHerc. 332
    cells = cells[np.random.default_rng(0).permutation(len(cells))[:2000000]]
    x = A.lo + A.offset + np.stack(np.unravel_index(cells, A.n), 1) * A.h
    k = np.stack([f.confidence(x, wide=True) for f in fields])

    def papyrus(f):  # the wide coherence reaches further than the papyrus
        i = np.floor((x - f.lo + 0.5) / f.h).astype(int)
        there = ((i >= 0) & (i < f.n)).all(1)
        there[there] = f.mask.cpu().numpy()[tuple(i[there].T)]
        return there

    common = (k > 0).all(0) & np.all([papyrus(f) for f in fields], 0)
    if not common.any():
        raise ValueError("these fields have no papyrus in common: they must be of the same slices, read at the same level")
    return k[:, common].mean(1)


def rank(paths, umbilicus):
    """The files of several fields of one block, the one that fits the CT best first. Prints the coherence of each."""
    from .field import Field

    fields = []
    for path in paths:
        fields.append(Field(path, umbilicus, "cpu"))
        fields[-1].W = fields[-1].R = None  # not needed here, and all fields are held at once
    order = sorted(zip(paths, compare(fields)), key=lambda v: -v[1])
    for path, k in order:
        print(f"{k:.4f}  {path}")
    return [path for path, _ in order]


def part(text):
    """1/2 -> (1, 2)"""
    found = re.fullmatch(r"(\d+)/(\d+)", text)
    i, n = map(int, found.groups()) if found else (0, 0)
    if not 1 <= i <= n:
        raise argparse.ArgumentTypeError(f"{text} is not one of 1/n, 2/n ... n/n (two cards take 1/2 and 2/2)")
    return i, n


def arguments():
    p = argparse.ArgumentParser(
        prog="pelurus",
        description="One continuous winding field from many small readings.",
        epilog="All coordinates and lengths are in voxels of the pyramid level that was read. docs/USAGE.md has an example.",
    )
    commands = p.add_subparsers(dest="command", required=True)

    def command(name, text, more=""):
        a = commands.add_parser(name, help=text, description=f"{text[0].upper()}{text[1:]}.{more}")
        a.add_argument("--device", help="cuda, cuda:1 ... or cpu (default: the graphics card if there is one)")
        return a

    def slices(a, text, required=False):
        a.add_argument("--z", type=int, nargs=2, required=required, metavar=("Z0", "Z1"), help=text)

    def axis(a, stored=True, more=""):
        text = "umbilicus.json, the centre line of the scroll, in voxels" + more
        text += " (default: the one stored in the field)" if stored else ""
        a.add_argument("--umbilicus", required=not stored, help=text)
        text = "factor for the coordinates in that file: 0.25 takes level-0 voxels to level 2 (default 1)"
        a.add_argument("--umbilicus-scale", type=float, default=1.0, help=text)

    def turning(a):
        text = "CW: along a sheet the radius grows with the angle atan2(y - yc, x - xc); ACW: it shrinks"
        a.add_argument("--sense", required=True, choices=["CW", "ACW"], help=text)

    def raw(a):
        text = "take the count as it was solved, without the correction of its slow drift against the sheets"
        a.add_argument("--not-aligned", action="store_true", help=text)

    def numbers(a):
        text = "voxels from the axis: the windings from here to 2.5 times as far out set the winding numbers, and `inputs` "
        text += "leaves out what lies further in (default 230, which suits voxels of 9 microns)"
        a.add_argument("--core", type=float, default=230.0, help=text)
        text = "winding number = W + SHIFT, instead of the estimate from --core. `start` takes the number that lies closest to the "
        text += "spiral villa's fitter starts from, 16 voxels per winding"
        a.add_argument("--shift", type=lambda v: v if v == "start" else int(v), help=text)

    def settled(a, what):
        text = f"read the scan once more and move every node of a {what} along its normal onto the middle of its sheet: closer to the "
        text += "papyrus where the scroll is wound loosely, and the same numbers"
        a.add_argument("--settle", action="store_true", help=text)
        a.add_argument("--volume", help="the scan for --settle (default: the one the field was made on)")

    a = command(
        "read",
        "run the winding surface model over a block of a scan, tile by tile",
        " The scan must be masked: every voxel above 0 counts as papyrus. Tiles with less than 30 % papyrus are skipped."
        " If the command was stopped, the same command goes on where it ended.",
    )
    a.add_argument("volume", help="zarr v2 with 8 bit values: a URL, a folder, or a path in the open data bucket")
    a.add_argument("out", help="folder for the readings")
    a.add_argument("--level", type=int, default=0, help="pyramid level: 2 for 2.4 micron scans, 0 for 9 micron ones (default 0)")
    slices(a, "slices to read, in voxels of that level", required=True)
    a.add_argument("--villa", required=True, help="folder with a checkout of ScrollPrize/villa")
    a.add_argument("--weights", required=True, help="winding_surface_model_v3.pt")
    a.add_argument("--enlarge", type=float, default=1.0, help="1.5 shows the network a CT enlarged 1.5 times (default 1)")
    a.add_argument("--part", type=part, default=(1, 1), help="i/n, counted from 1: do the i-th of n shares, one for each card")

    a = command("solve", "readings -> winding field")
    a.add_argument("reading", help="folder written by `read`")
    a.add_argument("out", help="the field, a .npz file")
    axis(a, stored=False)
    turning(a)
    slices(a, "use only the tiles that lie wholly in these slices, in voxels (default: all)")
    a.add_argument("--ct", help="take the CT from this reading of the same slices (default: from the reading itself)")
    text = "cost of one winding more than read; one fewer costs 1 (default 0.5). With several, each is solved, and the field that fits the"
    text += " CT best, as `choose` measures it (before --anchor moves it), becomes OUT"
    a.add_argument("--price", type=float, nargs="+", default=[0.5], help=text)
    a.add_argument("--stiffness", type=float, default=16.0, help="cost of a change along a sheet, on the same scale (default 16)")
    a.add_argument("--keep-air", action="store_true", help="also use what the network reads in the air around the roll")
    text = "degrees: a reading that leans more than this from the normal of the sheets counts only along that normal (default 20)"
    a.add_argument("--max-tilt", type=float, default=20.0, help=text)
    text = "a surface prediction of the same scan, a zarr with levels as the Challenge publishes them (URL, folder, or path in the open"
    text += " data bucket): put the whole numbers of W onto the sheets that it shows, instead of aligning them to the CT"
    a.add_argument("--anchor", metavar="PREDICTION", help=text)

    a = command(
        "import",
        "the dense field of villa's own program -> winding field",
        " For the phase that infer_volume.py writes, or sheet_graph_sync.py after it. The scan is read as well, for the papyrus, the"
        " coherence and the drift.",
    )
    a.add_argument("phase", help="the --out folder of infer_volume.py, or the array that the sheet graph wrote elsewhere")
    a.add_argument("out", help="the field, a .npz file")
    axis(a, stored=False, more=", best the phase_sync.json of villa's run, which holds the one it used")
    turning(a)
    slices(a, "slices of the scan, in voxels (default: those of villa's run)")
    text = "folder for the CT of these slices. It is filled from the scan, unless it is a reading of the same slices by `read`"
    a.add_argument("--ct", required=True, help=text)
    text = "degrees: the angle at which the phase jumps, --branch-cut-angle-deg of infer_volume.py; always 0 in the sheet graph (default 0)"
    a.add_argument("--cut", type=float, default=0.0, help=text)
    text = "the phase in this --out folder is the sheet graph's: sheet_graph_sync.py was run on it without --out-phase-zarr"
    a.add_argument("--graph", action="store_true", help=text)
    a.add_argument("--volume", help="the scan that villa's program read (default: the one in its notes, fields.zarr/.zattrs)")
    a.add_argument("--level", type=int, help="its --volume-scale (default: the one in its notes)")

    a = command("choose", "which of several fields of the same slices fits the CT best, without labels")
    a.add_argument("fields", nargs="+", help="for example of the scan as it is and enlarged, each with --price 0.5 and 1")
    axis(a)

    a = command("inputs", "field(s) -> rays, patches and winding numbers for villa's spiral fitter")
    a.add_argument("fields", nargs="+", help="one field, or several whose slices overlap")
    axis(a)
    slices(a, "slices to write, in voxels", required=True)
    a.add_argument("--out", required=True, help="new folder")
    raw(a)
    numbers(a)
    text = "0 to 1: patches leave out places where the CT coherence is lower, and rays are cut there (default 0.1)"
    a.add_argument("--confidence", type=float, default=0.1, help=text)
    settled(a, "patch")

    a = command("surfaces", "field(s) -> one tifxyz per winding, named by its number")
    a.add_argument("fields", nargs="+", help="one field, or several whose slices overlap")
    axis(a)
    slices(a, "slices to write, in voxels (default: all)")
    a.add_argument("--out", required=True, help="new folder")
    raw(a)
    numbers(a)
    a.add_argument("--step", type=float, default=4.0, help="voxels between nodes, along z and along the winding (default 4)")
    a.add_argument("--columns", type=int, help="this many nodes per winding, at equal angles instead of equal steps")
    settled(a, "surface")
    a.add_argument("--level0", action="store_true", help="write level-0 voxels of the scan, which VC3D reads, and not those of the level that was read")
    a.add_argument("--transform", help="transform.json of another scan of the scroll: write level-0 voxels of that scan")
    text = "level the field was made on, for --settle, --level0 and --transform, if the field file does not say"
    a.add_argument("--level", type=int, help=text)
    return p


def main(argv=None):
    a = arguments().parse_args(argv)

    from .solve import pick_device
    from .umbilicus import Umbilicus, sense_sign

    device = pick_device(a.device)
    if a.command in ("solve", "import"):  # they write their file last: a folder that is missing must not cost a solved field
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.command == "read":
        from .model import WindingModel
        from .tiles import read
        from .volume import Volume

        n = read(Volume(a.volume, a.level), WindingModel(a.weights, a.villa, device), a.out, *a.z, a.enlarge, part=a.part)
        print(n, "tiles read")
        return
    umbilicus = Umbilicus(a.umbilicus, a.umbilicus_scale) if a.umbilicus else None
    if a.command == "solve":
        from .field import save
        from .solve import Settings, solve
        from .tiles import CtTiles, Readings

        readings = Readings(a.reading, umbilicus, a.z)
        ct = CtTiles(a.ct or a.reading)
        if a.z and readings.side == 192:  # the CT of the same tiles; an enlarged reading uses every CT tile that it touches
            ct.within(*a.z)
        out, paths, zeros = str(a.out).removesuffix(".npz"), [], None
        if a.anchor:
            from .anchor import anchor, level_of, zeros_from
            from .volume import Volume

            if readings.level is None:
                raise ValueError(f"{a.reading} does not say which level it was read at: read the scan again")
            prediction = Volume(a.anchor, level_of(a.anchor, readings.level))  # voxels as wide as those of the network's phase
            zeros = zeros_from(readings, prediction)
        for price in a.price:
            s = Settings(price=price, stiffness=a.stiffness, max_tilt=a.max_tilt, keep_air=a.keep_air)
            solver, locked = solve(readings, ct, umbilicus, sense_sign(a.sense), s, device)
            if zeros is not None:
                s, locked = f"{s}, anchored on {prediction.root}", anchor(solver, locked, readings, zeros)
            name = out if len(a.price) == 1 else f"{out}_price{price:g}"
            paths.append(save(name, solver, locked, s, readings.volume, readings.level))
            coherence = float(locked[0][2].float()[solver.mask.cpu()].mean())
            before = "" if zeros is None else ", measured before the field was anchored"
            print(f"{paths[-1]}: mean CT coherence {coherence:.3f}, on a scale of 0 to 1{before}")
            del solver, locked  # the next one needs the memory
        if len(paths) > 1:
            best = rank(paths, umbilicus)[0]
            os.replace(best, out + ".npz")
            print(f"{best} fits the scan best and is now {out}.npz")
        print("If you are not sure of --sense, solve a short block with both and keep the one with the higher coherence.")
        return

    if a.command == "import":
        from .field import save
        from .tiles import CtTiles, same_scan, store_ct
        from .villa_field import apart, convert, open_phase
        from .volume import Volume

        phase, notes = open_phase(a.phase)
        volume, level = a.volume or notes.get("source_volume"), notes.get("volume_scale") if a.level is None else a.level
        z = a.z or notes.get("bbox_zyx", [])[0:4:3]
        if not (z and volume) or level is None:
            raise ValueError(f"there are no notes of infer_volume.py beside {phase.root}: give --z, --volume and --level")
        far = apart(notes.get("sync"), umbilicus, z)
        if far > 1:
            raise ValueError(f"villa's run had its axis up to {far:.0f} voxels from this one: give --umbilicus {notes['sync']}")
        if not same_scan(a.ct, volume, level):
            store_ct(Volume(volume, level), a.ct, *z)
        sense, tile = sense_sign(a.sense), 0 if a.graph else notes.get("tile", 0)
        solver, locked, outwards, closed = convert(phase, CtTiles(a.ct), umbilicus, sense, z, a.cut, tile, device)
        path = save(a.out, solver, locked, f"imported from {phase.root}, cut at {a.cut:g} degrees", volume, level)
        coherence = float(locked[0][2].float()[solver.mask].mean())
        print(f"{path}: mean CT coherence {coherence:.3f}, on a scale of 0 to 1")
        print(f"In villa's file the phase grows {'outwards' if outwards else 'inwards'}.")
        if tile:
            print("This is the phase of infer_volume.py itself, which cuts every tile elsewhere: a slit along the cut is left empty, and")
            print("whether the whole turns close around the axis was not checked. On two blocks of PHerc. 139 they did not. The sheet graph is")
            print("better (docs/USAGE.md).")
            if notes.get("graph"):
                print("Warning: the sheet graph was run on this folder. Without --out-phase-zarr it wrote its own phase here: then import once more, with --graph")
        elif closed is None:
            print("Whether the whole turns close around the axis was not checked: no place has a number on both sides of the cut.")
        else:
            print(f"The count goes on across its cut, as a {a.sense} spiral must, at {100 * closed:.0f} % of the places.")
        if closed is not None and closed < 0.5:
            print("Warning: the whole turns do not close around the axis. Are --sense and --cut right? If they are, run the sheet graph")
            print("once more with every sign turned, with evaluation/turn_signs.py of the repository, and keep the run whose last E= is lower (docs/USAGE.md).")
        return

    from .field import open_field

    if a.command == "choose":
        rank(a.fields, umbilicus)
        return
    field = open_field(a.fields, umbilicus, device, aligned=not a.not_aligned)
    scan = None
    if a.settle:
        from .volume import Volume

        source, level = a.volume or field.volume, getattr(a, "level", None) if field.level is None else field.level
        if source is None or level is None:
            raise ValueError("the field file does not say which scan it was made on: solve the readings again")
        scan = Volume(source, level)
    if a.command == "inputs":
        from .fit_inputs import write_inputs

        done = write_inputs(field, a.out, *a.z, a.core, a.confidence, a.shift, scan)
        json.dump(done, open(f"{a.out}/pelurus.json", "w"), indent=1)
    else:
        from .surfaces import write_windings

        options = dict(step=a.step, columns=a.columns, shift=a.shift, core=a.core, transform=a.transform, level=a.level, scan=scan, level0=a.level0)
        print(write_windings(field, a.out, *(a.z or field.z_range), **options), "windings")


if __name__ == "__main__":
    main()
