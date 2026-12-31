"""The air that a masked scan still holds around the roll.

"Masked" scans are 0 outside a hull drawn around the scroll, and the hull holds air too: 5 to 19 % of a slice in the
windows we solved. The network reads a flat phase there, no windings at all, and the lock-in even calls it certain: the
coherence of a constant phase is high wherever the brightness drifts. Kept as readings, those cells hold the field at one
value all along the rim, where in truth one sheet after the other ends, and the outermost windings go missing.

So the readings in that air are dropped. Papyrus is what is brighter than Otsu's threshold in blocks of 8 voxels, closed
with a ball of 32 voxels, so that the gaps between neighbouring sheets stay papyrus. Air around the roll is the rest, as
far as it hangs together with the outside of the hull. Hollows inside the roll keep their readings.
"""
import numpy as np
from scipy import ndimage

BLOCK = 8  # voxels
CLOSE = 32  # voxels, the radius of the ball that closes gaps between sheets


def otsu(values):
    """The threshold that splits uint8 values above 0 into the two most different groups"""
    p = np.bincount(values, minlength=256).astype(float)
    p[0] = 0
    p /= max(p.sum(), 1)
    below, mean = p.cumsum(), (p * np.arange(256)).cumsum()
    return int(np.argmax((mean[-1] * below - mean) ** 2 / np.clip(below * (1 - below), 1e-12, None)))


def closed(m, r, slab=64):
    """m closed with a ball of r cells. Beyond its first and last layer the array goes on as it ends, beyond its sides it is empty"""
    out, rim, far = np.zeros_like(m), 2 * r + 1, r + 0.01
    for a in range(0, len(m), slab):
        b = min(a + slab, len(m))
        first = max(0, a - rim)
        part = np.pad(m[first : b + rim], ((r + 1, r + 1), (0, 0), (0, 0)), mode="edge")
        part = np.pad(part, ((0, 0), (r + 1, r + 1), (r + 1, r + 1)))
        if part.any():
            part = ndimage.distance_transform_edt(~part) <= far
            part = ndimage.distance_transform_edt(part) > far
            out[a:b] = part[r + 1 + a - first :, r + 1 : -r - 1, r + 1 : -r - 1][: b - a]
    return out


def around(grey, close=CLOSE // BLOCK):
    """uint8 blocks of a scan, 0 outside its hull -> (which of them are air around the roll, the threshold)"""
    level = otsu(grey[grey > 0])
    empty = ~closed(grey > level, close)
    parts, _ = ndimage.label(empty)
    outside = np.zeros(parts.max() + 1, bool)
    outside[parts[empty & (grey == 0)]] = True
    outside[0] = False
    return outside[parts], level


class Air:
    """Which cells of a tile lie in the air around the roll; made from the CT tiles that `read` stored."""

    def __init__(self, ct):
        side = 192 // BLOCK
        self.lo = ct.origins.min(0)
        at = np.round((ct.origins - self.lo) / BLOCK).astype(int)
        grey = np.zeros(at.max(0) + side, np.uint8)
        for i, a in enumerate(at):
            tile = ct[i]  # cells of 2 voxels
            f = tile.shape[0] // side
            box = tuple(slice(k, k + side) for k in a)
            grey[box] = np.round(tile.reshape(side, f, side, f, side, f).mean((1, 3, 5)))
        self.mask, self.level = around(grey)
        self.share = float((self.mask & (grey > 0)).sum() / max(1, (grey > 0).sum()))

    def cells(self, origin, shape, cell):
        """bool, for the cells (their sizes in voxels are `cell`) of the tile at `origin`"""
        at = []
        for k in range(3):
            i = np.floor((origin[k] + (np.arange(shape[k]) + 0.5) * cell[k] - 0.5 - self.lo[k]) / BLOCK).astype(int)
            at.append(i.clip(0, self.mask.shape[k] - 1))
        return self.mask[np.ix_(*at)]
