"""The centre line of a scroll: z -> (y, x), in voxels of the level the field lives on."""
import json
import os

import numpy as np


class Umbilicus:
    """Piecewise linear centre line from an `umbilicus.json` ({"control_points": [{"z", "y", "x"}, ...]}), or from an
    array of points (z, y, x). All coordinates are multiplied by `scale`: 0.25 takes level-0 voxels to level 2.

    Beyond the first and the last control point the end segments are extended, as the spiral fitter does. The axis in the
    phase_sync.json of villa's infer_volume.py is taken too; there the ends stand still, as in that program.
    """

    def __init__(self, source, scale=1.0):
        if isinstance(source, (str, os.PathLike)):
            with open(source) as f:
                data = json.load(f)
            if "control_points" in data:
                source = [(p["z"], p["y"], p["x"]) for p in data["control_points"]]
            elif data.get("umbilicus_curve"):
                line = sorted(data["umbilicus_curve"])
                source = [(line[0][0] - 1e6, *line[0][1:]), *line, (line[-1][0] + 1e6, *line[-1][1:])]
            else:
                raise ValueError(f"{source} holds no centre line")
        points = np.asarray(source, float).reshape(-1, 3) * scale
        points = points[np.argsort(points[:, 0], kind="stable")]
        while len(points) > 2 and points[-1, 0] == points[-2, 0]:  # an end segment of length 0 cannot be extended
            points = points[:-1]
        while len(points) > 2 and points[0, 0] == points[1, 0]:
            points = points[1:]
        if len(points) < 2 or points[0, 0] == points[-1, 0]:
            raise ValueError("an umbilicus needs at least two control points, on different slices")
        self.points, self.z, self.yx = points, points[:, 0], points[:, 1:]

    def __call__(self, z):
        z = np.asarray(z, float)
        i = np.clip(np.searchsorted(self.z, z, side="right") - 1, 0, len(self.z) - 2)
        t = (z - self.z[i]) / (self.z[i + 1] - self.z[i])
        return self.yx[i] + t[..., None] * (self.yx[i + 1] - self.yx[i])

    def angle(self, points):
        """atan2(y - yc, x - xc) of points (n, 3) in z, y, x; the cut lies at +-pi, on the -x side."""
        points = np.asarray(points, float)
        c = self(points[:, 0])
        return np.arctan2(points[:, 1] - c[:, 0], points[:, 2] - c[:, 1])

    def must_lie_in(self, lo, hi):
        """Stop when the line leaves the block lo..hi (z, y, x) in y or x: its units are then most likely wrong."""
        z = np.linspace(lo[0], hi[0], 50)
        yx = self(z)
        outside = ((yx < lo[1:]) | (yx > hi[1:])).any(1)
        if outside.any():
            i = int(outside.argmax())
            raise ValueError(
                f"the umbilicus (y {yx[i, 0]:.0f}, x {yx[i, 1]:.0f} at z {z[i]:.0f}) lies outside the block, which covers "
                f"y {lo[1]:.0f}-{hi[1]:.0f} and x {lo[2]:.0f}-{hi[2]:.0f}. It must be in voxels of the level that was read; "
                "--umbilicus-scale multiplies its coordinates"
            )


def sense_sign(sense):
    """+1 for "CW" (the radius grows with the angle), -1 for "ACW"; villa's `spiral_outward_sense`."""
    if sense not in ("CW", "ACW"):
        raise ValueError("the winding sense must be CW or ACW")
    return 1 if sense == "CW" else -1
