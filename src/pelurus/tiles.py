"""Reading a scan in independent tiles, and the readings on disk.

Every tile is read once and kept as it comes: no offsets between tiles are estimated, no tiles are stitched. The
solver uses only the *gradient* of the phase inside a tile, which needs neither.

    OUT/reading.json        model, volume, level, enlargement, tile side and step, number of parts, the slices covered
    OUT/part{i}.done        an empty file, there once `read` has ended for part i
    OUT/phase/{z}_{i}.npz   origins (n, 3) int32 and phase (n, 24, 48, 48) float16, averaged over 8 x 4 x 4 voxels of
                            the network's input; NaN outside the papyrus
    OUT/ct/{z}_{y}_{x}.npy  tiles of 192 voxels of the CT at its own size, in cells of 2 voxels, uint8: the tiles that
                            were read, or touching ones when the network saw an enlarged CT
"""
import glob
import json
import os
import queue
import threading
import time
from collections import Counter, OrderedDict

import numpy as np
import torch
import torch.nn.functional as F
from scipy.ndimage import map_coordinates

SIDE = 192  # voxels of the network's input, and of a CT tile
BLOCK = np.array([8.0, 4.0, 4.0])  # voxels of the network's input that one stored phase value covers


def layers(a, b, side, step, size=None):
    """Where tiles start along one axis so that they cover a..b; `size` is the length of the scan along it.

    All starts are multiples of 8, so that every tile falls on whole cells of the solver. The last tile may therefore end
    up to 7 voxels before b.
    """
    first, last = a // 8 * 8, (b - side) // 8 * 8
    if size is not None:
        furthest = max(0, (size - side) // 8 * 8)
        first, last = min(first, furthest), min(last, furthest)
    last = max(first, last)
    if b - a < 4 * side:  # a thin block: no more tiles than needed, spread evenly
        n = int(np.ceil((last - first) / step))
        return [first + (last - first) * i // n // 8 * 8 for i in range(n)] + [last]
    return [*range(first, last, step), last]


def plan(shape, z0, z1, side, step, part=(1, 1)):
    """The tiles that cover the slices z0..z1 of a scan, in groups of neighbours that are downloaded together (about
    1000 x 1000 voxels): a list of (z, origins). part = (i, n), counted from 1, keeps every n-th group. Its share of a
    layer does not depend on the other layers: a finished layer is known by its z and the part alone."""
    size, groups = max(1, 1000 // step) * step, {}
    for z in layers(z0, z1, side, step, shape[0]):
        for y in layers(0, shape[1], side, step, shape[1]):
            for x in layers(0, shape[2], side, step, shape[2]):
                groups.setdefault((z, y // size, x // size), []).append((z, y, x))
    (i, n), wide = part, len({key[1:] for key in groups})  # groups in a layer; narrow scans have one: then the parts take turns
    return [(key[0], groups[key]) for j, key in enumerate(sorted(groups)) if (j % wide + key[0] // step) % n == i - 1]


def downloads(volume, groups, side, ahead=3):
    """(z, origins, corner, box of the scan) for every group of tiles; `ahead` boxes are fetched in the background."""
    boxes = queue.Queue(ahead)

    def fetch():
        try:
            for z, origins in groups:
                lo, hi = np.min(origins, 0), np.max(origins, 0) + side
                boxes.put((z, origins, lo, volume.read(lo, hi)))
            boxes.put(None)
        except Exception as error:  # passed on, because the main loop would wait for ever
            boxes.put(error)

    threading.Thread(target=fetch, daemon=True).start()
    while (item := boxes.get()) is not None:
        if isinstance(item, Exception):
            raise RuntimeError(f"reading the scan failed ({item}). Finished layers are kept: give the same command again") from item
        yield item


def write_whole(path, write):
    """Write a file under another name first, so that a killed run leaves no half file that looks finished."""
    temporary = f"{path}.{os.getpid()}.tmp"
    with open(temporary, "wb") as f:
        write(f)
    os.replace(temporary, path)


def save_ct(out, origin, x):
    """x: tensor (1, 1, SIDE, SIDE, SIDE)"""
    half = F.avg_pool3d(x, 2)[0, 0].round().byte().cpu().numpy()
    write_whole(f"{out}/ct/{'_'.join(map(str, origin))}.npy", lambda f: np.save(f, half))


def cut(box, corner, origin, side):
    """The tile at `origin` out of a box of the scan that starts at `corner`"""
    return box[tuple(slice(o - c, o - c + side) for o, c in zip(origin, corner))]


def with_level(info):
    """The address of a volume ends in its level: '.../scan.zarr/2/' becomes volume '.../scan.zarr' and level 2."""
    address, _, level = info.get("volume", "").rstrip("/").rpartition("/")
    return {**info, "volume": address, "level": int(level)} if "level" not in info and level.isdigit() else info


def check(volume, z0, z1):
    """Stop before anything is written if the scan is of another kind or does not reach z0"""
    if np.dtype(volume.dtype) != np.uint8:
        raise ValueError(f"the scan holds {np.dtype(volume.dtype)} values; only 8 bit scans (uint8) can be read")
    if not 0 <= z0 < min(z1, volume.shape[0]):
        raise ValueError(f"z {z0}-{z1} does not lie in the scan, which has {volume.shape[0]} slices at this level")


def begin(out, info):
    """Make the folder of a reading. If it is there already, it must have been begun with the same model and settings."""
    info = {"model": "v3", **info}
    os.makedirs(f"{out}/phase", exist_ok=True)
    os.makedirs(f"{out}/ct", exist_ok=True)
    path = f"{out}/reading.json"
    if os.path.exists(path):
        old = {"model": "v3", **with_level(json.load(open(path)))}  # the first readings do not name it
        for key, value in info.items():
            if key != "z" and old.get(key, value) != value:
                raise ValueError(f"{out} already holds a reading with {key} {old[key]}, not {value}: choose a new folder")
        z = list(old.get("z", info["z"]))
        info = {**info, "z": [min(z[0], info["z"][0]), max(z[1], info["z"][1])]}
        if info["z"] != z:  # slices that no part has read yet: that a part has ended says nothing about them
            for ended in glob.glob(f"{out}/part*.done"):
                os.remove(ended)
    write_whole(path, lambda f: f.write(json.dumps(info, indent=1).encode()))


def read(volume, model, out, z0, z1, enlarge=1.0, overlap=0.25, fill=0.3, part=(1, 1), prefetch=3, say=print):
    """Read the slices z0..z1 of `volume` with `model`. enlarge = 1.5 shows the network a CT enlarged 1.5 times.

    Every voxel above 0 counts as papyrus; tiles with less than `fill` of it are skipped. part = (i, n), counted from 1,
    does every n-th group of tiles, so that several cards can share the work.
    """
    check(volume, z0, z1)
    if not 1 <= part[0] <= part[1]:
        raise ValueError(f"part {part[0]}/{part[1]} does not exist: parts are counted from 1")
    side = int(round(SIDE / enlarge))
    step = int(round(side * (1 - overlap) / 8)) * 8
    if step > side - BLOCK[0]:
        raise ValueError("tiles must overlap by at least one cell: the field is free where no tile has a gradient")
    zs = layers(z0, z1, side, step, volume.shape[0])
    covered = [zs[0], zs[-1] + side]
    info = dict(volume=volume.root, enlarge=enlarge, side=side, step=step, parts=part[1], z=covered)
    begin(out, with_level(info))
    ended = f"{out}/part{part[0]}.done"
    if os.path.exists(ended):  # of an earlier call, perhaps for other slices
        os.remove(ended)
    path = lambda z: f"{out}/phase/{z}_{part[0] - 1}.npz"
    todo = [(z, origins) for z, origins in plan(volume.shape, z0, z1, side, step, part) if not os.path.exists(path(z))]
    left, total = Counter(z for z, _ in todo), sum(len(origins) for _, origins in todo)
    keep, seen, read_, papyrus, start = {}, 0, 0, 0.0, time.time()
    say(f"tiles of {side} voxels cover z {covered[0]}-{covered[1]} (asked for {z0}-{z1}); {total} places to look at", flush=True)
    for z, origins, corner, box in downloads(volume, todo, side, prefetch):
        for origin in origins:
            ct = cut(box, corner, origin, side)
            share = (ct > 0).mean()
            seen, papyrus = seen + 1, papyrus + share
            if share < fill:
                continue
            x = torch.from_numpy(ct.astype(np.float32)).to(model.device)[None, None]
            inside = (x > 0).float()
            if side != SIDE:
                inside = F.interpolate(inside, size=(SIDE,) * 3)
                x = F.interpolate(x, size=(SIDE,) * 3, mode="trilinear", align_corners=False)
                x = torch.where(inside > 0, x.clamp(min=1), torch.zeros_like(x))
            else:
                save_ct(out, origin, x)
            phase = model.phase(x[0, 0])
            phase[F.avg_pool3d(inside, 2)[0, 0] <= 0.5] = float("nan")
            keep[origin] = phase.view(24, 4, 48, 2, 48, 2).mean((1, 3, 5)).half().cpu().numpy()
            read_ += 1
            if read_ % 100 == 1:
                rate = (time.time() - start) / seen
                say(f"tile {read_}, {seen} of {total} places seen, about {rate * (total - seen) / 3600:.1f} h left", flush=True)
        left[z] -= 1
        if left[z]:
            continue
        origins = np.array(list(keep), np.int32).reshape(-1, 3)
        phase = np.stack(list(keep.values())) if keep else np.zeros((0, 24, 48, 48), np.float16)
        write_whole(path(z), lambda f: np.savez_compressed(f, origins=origins, phase=phase))
        keep = {}
        if z == todo[0][0] and part[1] == 1 and papyrus / seen > 0.99:  # one part may lie wholly inside the scroll
            say("warning: almost no voxel is 0. Is this a masked scan? Air above 0 is read as papyrus", flush=True)
    if seen and not read_:
        hint = "a small part may well have none" if part[1] > 1 else "are --level and --z right?"
        say(f"no place holds {100 * fill:.0f} % papyrus (voxels above 0): {hint}", flush=True)
    if side != SIDE:
        store_ct(volume, out, *covered, part=part, say=say)
    open(ended, "w").close()
    return read_


def store_ct(volume, out, z0, z1, part=(1, 1), fill=0.02, say=print):
    """The CT at its own size on touching tiles of SIDE voxels: an enlarged reading needs it for the coherence."""
    done = lambda z: f"{out}/ct/{z}_{part[0] - 1}.done"  # an empty file marks a finished layer
    todo = [(z, origins) for z, origins in plan(volume.shape, z0, z1, SIDE, SIDE, part) if not os.path.exists(done(z))]
    left = Counter(z for z, _ in todo)
    for z, origins, corner, box in downloads(volume, todo, SIDE):
        for origin in origins:
            ct = cut(box, corner, origin, SIDE)
            if (ct > 0).mean() >= fill:
                save_ct(out, origin, torch.from_numpy(ct.astype(np.float32))[None, None])
        left[z] -= 1
        if not left[z]:
            open(done(z), "w").close()
            say(f"CT of z {z}-{z + SIDE} stored", flush=True)


def same_scan(folder, volume, level):
    """Whether `folder` is a reading. Stops if its CT is of another scan, and notes in a new folder of which scan it will be."""
    noted = [f for f in (f"{folder}/reading.json", f"{folder}/ct/scan.json") if os.path.exists(f)]
    name = lambda info: (info["volume"].rstrip("/").rsplit("/", 1)[-1], int(info["level"]))
    info = dict(volume=volume, level=int(level))
    if noted:
        old = with_level(json.load(open(noted[0])))
        if name(old) != name(info):
            raise ValueError(f"the CT in {folder} is of {old['volume']}, level {old['level']}: choose a new folder")
        return noted[0].endswith("reading.json")
    os.makedirs(f"{folder}/ct", exist_ok=True)
    write_whole(f"{folder}/ct/scan.json", lambda f: f.write(json.dumps(info).encode()))
    return False


class Readings:
    """The tiles of one reading, or those that lie wholly in the slices z. `sign` makes every tile's phase grow outwards."""

    def __init__(self, folder, umbilicus, z=None):
        info = with_level(json.load(open(f"{folder}/reading.json")))
        self.folder, self.umbilicus, self.side = folder, umbilicus, info["side"]
        self.volume, self.level = info.get("volume"), info.get("level")
        self.cell = BLOCK * self.side / SIDE
        parts = info.get("parts", 1)
        if parts > 1 and (open_ := [str(i + 1) for i in range(parts) if not os.path.exists(f"{folder}/part{i + 1}.done")]):
            print(f"warning: `read --part` has not ended for part {', '.join(open_)} of {parts} of {folder}. Without its tiles the "
                  "rest does not hold together, and many windings get a wrong number", flush=True)  # fmt: skip
        origins, self._data, self._where = [], [], []
        for f in sorted(glob.glob(f"{folder}/phase/*[0-9].npz")):  # not a half-written *.tmp.npz of an earlier version
            q = np.load(f)
            o = q["origins"]
            use = np.ones(len(o), bool) if z is None else (o[:, 0] >= z[0]) & (o[:, 0] + self.side <= z[1])
            if use.any():
                self._where += [(len(self._data), i) for i in np.flatnonzero(use)]
                self._data.append(q["phase"])
                origins.append(o[use])
        if not origins:
            where = f"with all of its {self.side} slices in z {z[0]}-{z[1]}" if z else "with papyrus"
            raise ValueError(f"{folder} holds no tile {where}; it was read for z {info.get('z', 'unknown')}")
        self.origins = np.concatenate(origins).astype(int)
        rows = np.unique(self.origins[:, 0])
        for a, b in zip(rows, rows[1:]):
            if b - a > self.side - BLOCK[0]:  # more than `read` allows between the layers of one call
                print(
                    f"warning: no tile of {folder} reaches across z {b}, so nothing ties the count above it to the count below: they may be whole "
                    f"windings apart. If there is papyrus, `read` --z {a} {b + self.side} into the same folder closes the gap; if there is none, "
                    "solve the two parts one by one with --z",
                    flush=True,
                )
        # a cell that lies equally deep in two tiles takes the first one, so the order matters for exact repeats
        order = np.lexsort([[f"{o[k]}" for o in self.origins] for k in (2, 1, 0)])
        self.origins, self._where = self.origins[order], [self._where[i] for i in order]
        self.leave_out(None)

    def leave_out(self, air):
        """Drop the readings in `air` (see air.py). Which way the phase of a tile grows is then judged by its papyrus alone, and a
        tile with next to none gets no sign (NaN) and gives no reading"""
        self.air = air
        self.sign = np.array([self._sign(i) for i in range(len(self))])

    def __len__(self):
        return len(self.origins)

    def phase(self, i):
        f, j = self._where[i]
        p = self._data[f][j].astype(np.float32)
        if self.air is not None:
            p[self.air.cells(self.origins[i], p.shape, self.cell)] = np.nan
        return p

    def _sign(self, i, samples=np.random.default_rng(0).uniform(0, 1, (800, 3))):
        """The network does not know which way is out: compare the phase 3 cells further out and further in, or 1 cell, right up
        to the rim, where only a strip of papyrus is left."""
        phase = self.phase(i)
        at = lambda p: map_coordinates(phase, ((p - self.origins[i] + 0.5) / self.cell - 0.5).T, order=1, mode="constant", cval=np.nan)
        for reach, rim in ((3, 7), (1, 1)):
            x = self.origins[i] + samples * (self.side - 2 * rim * self.cell) + rim * self.cell
            out = np.c_[np.zeros(len(x)), x[:, 1:] - self.umbilicus(x[:, 0])]
            out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
            d = at(x + reach * self.cell * out) - at(x - reach * self.cell * out)
            d = d[np.isfinite(d)]
            if len(d) >= 20:
                return 1.0 if np.median(d) >= 0 else -1.0
        return np.nan


class CtTiles:
    """The CT of the tiles, in cells of 2 voxels, with the most recently used ones kept in memory."""

    def __init__(self, folder, keep=1500):
        names = [os.path.basename(f)[:-4] for f in sorted(glob.glob(f"{folder}/ct/*.npy"))]
        self.folder, self.names, self.keep, self.cache = folder, names, keep, OrderedDict()
        self.origins = np.array([[int(v) for v in n.split("_")] for n in names]).reshape(-1, 3)

    def within(self, z0, z1):
        """Only the tiles that lie wholly in these slices"""
        inside = (self.origins[:, 0] >= z0) & (self.origins[:, 0] + SIDE <= z1)
        self.names, self.origins = [n for n, ok in zip(self.names, inside) if ok], self.origins[inside]
        return self

    def __getitem__(self, i):
        if i in self.cache:
            self.cache.move_to_end(i)
            return self.cache[i]
        self.cache[i] = np.load(f"{self.folder}/ct/{self.names[i]}.npy")
        while len(self.cache) > self.keep:
            self.cache.popitem(False)
        return self.cache[i]
