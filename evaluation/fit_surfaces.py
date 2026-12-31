"""One surface per winding from a fit of fit_window.py, so that the ruler for hand fibres can read villa's fitter too.

    python fit_surfaces.py fit_field/transform.pt surfaces_field --villa villa --z 5908 6092 --edge edge.npz \\
        --transform transform.json

Winding w of the fit is the sheet where its winding number is w. Its points, at equal angles and heights in the spiral, are
carried back into the scan by villa's own inverse transform and written as a tifxyz folder `w001`, `w002` .. (x.tif, y.tif, z.tif,
meta.json). One row is one height, one column one angle. The windings run from 1 to one beyond the edge of the papyrus (--edge,
the file that the fit was given).

Nothing is cut away: the fitter has a number everywhere, so its surfaces also go on where there is no papyrus. The heights are
those of the straight spiral. They differ from the slices of the scan, in our fits by up to 84 voxels, so a surface written for the
heights of a window leaves some corners of it empty. That is what we did for test 2c, with 4 slices less at both ends, and it
cost both fits about 3 % of the papyrus. For a picture, or your own use, write 100 to 200 heights more at both ends.

--transform writes the surfaces in the voxels of another scan of the scroll. It is the transform.json of that scan. Its matrix
takes x, y, z of that scan to the scan of the fit; a deformation in the same file is not used. The hand fibres of PHerc. 139 were
drawn in another scan than ours, so they need it.

Needs numpy, torch, tifffile, and what fit_window.py needs of villa.
"""
import argparse
import json
import os

import numpy as np
import tifffile
import torch

from fit_window import TURN, FittedSpiral


def windings_inside(spiral, path, z0, z1):
    """winding numbers from 1 to one beyond the edge of the papyrus, where the edge file has blocks between z0 and z1"""
    q = np.load(path)
    z, theta = (v.ravel() for v in np.meshgrid(q["z"], q["theta"], indexing="ij"))
    c, r = spiral.centre(z), q["r"].ravel()
    p = np.stack([z, c[:, 0] + np.sin(theta) * r, c[:, 1] + np.cos(theta) * r], -1).astype(np.float32)
    p = p[np.isfinite(p).all(1) & (p[:, 0] > z0) & (p[:, 0] < z1)]
    if not len(p):
        raise SystemExit("%s says nothing about the slices between %g and %g" % (path, z0, z1))
    w = spiral.winding(p)
    last = int(np.ceil(np.nanpercentile(w, 99.9))) + 1
    print("the papyrus ends at winding %.1f in the middle and %.1f at the most: windings 1 to %d" % (
        np.nanmedian(w), np.nanpercentile(w, 99.9), last), flush=True)
    return range(1, last + 1)


def write_tifxyz(folder, xyz, w):
    """x, y and z of one winding as pictures, with a row per height and a column per angle"""
    os.makedirs(folder, exist_ok=True)
    for i, k in enumerate("xyz"):
        tifffile.imwrite(os.path.join(folder, k + ".tif"), xyz[..., i].astype(np.float32), compression="zlib")
    scale = [float(1 / np.linalg.norm(np.diff(xyz, axis=k), axis=2).mean()) for k in (1, 0)]        # nodes per voxel
    meta = dict(type="seg", format="tifxyz", uuid=os.path.basename(folder), scale=scale, winding=w)
    json.dump(meta, open(os.path.join(folder, "meta.json"), "w"))


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("fit", help="transform.pt of fit_window.py")
    q.add_argument("folder", help="new folder for the surfaces")
    q.add_argument("--villa", required=True, help="folder with the checkout of ScrollPrize/villa that made the fit")
    q.add_argument("--z", type=float, nargs=2, required=True, metavar=("Z0", "Z1"), help="heights to write")
    q.add_argument("--edge", help="outer edge of the papyrus (window_inputs.py edge)")
    q.add_argument("--windings", type=int, nargs=2, metavar=("FIRST", "LAST"), help="these, instead of all inside --edge")
    q.add_argument("--dz", type=float, default=4., help="voxels between two rows (default 4)")
    q.add_argument("--columns", type=int, default=2880, help="angles per turn (default 2880)")
    q.add_argument("--transform", help="transform.json of another scan of the scroll, see above")
    q.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = q.parse_args()
    if not (a.edge or a.windings):
        q.error("give --edge or --windings")
    if os.path.isdir(a.folder) and os.listdir(a.folder):
        raise SystemExit("%s is not empty, and old surfaces would be mixed with the new ones" % a.folder)
    heights, angles = np.arange(*a.z, a.dz), (np.arange(a.columns) + .5) * TURN / a.columns
    if len(heights) < 2:
        q.error("a surface needs at least two rows: more slices (--z) or a smaller --dz")
    matrix = np.array(json.load(open(a.transform))["transformation_matrix"])[:3] if a.transform else None
    spiral = FittedSpiral(a.fit, a.villa, a.device)
    windings = range(a.windings[0], a.windings[1] + 1) if a.windings else windings_inside(spiral, a.edge, *a.z)
    z, theta = (v.ravel() for v in np.meshgrid(heights, angles, indexing="ij"))
    off = 0.
    for w in windings:
        p = spiral.points(w, theta, z)
        if a.windings or w % 25 == 0:                  # there and back again: the winding number of the surface must be w
            d = spiral.winding(p[::997]) - w
            off = max(off, float(np.abs(d - np.round(d)).max()))
        xyz = p.astype(np.float64).reshape(len(heights), a.columns, 3)[..., ::-1]
        if matrix is not None:
            xyz = (xyz - matrix[:, 3]) @ np.linalg.inv(matrix[:, :3]).T
        write_tifxyz(os.path.join(a.folder, "w%03d" % w), xyz, w)
    print("%s: %d windings of %d x %d points; read back, they are at most %.4f windings off" % (
        a.folder, len(windings), len(heights), a.columns, off))


if __name__ == "__main__":
    main()
