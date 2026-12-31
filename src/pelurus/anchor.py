"""Anchor: the whole numbers of W are put onto the sheets that a published surface prediction shows. No labels are used.

solve.py uses only the gradient of the network's phase. The zero of every tile is thrown away, because it is arbitrary, and
align.py finds one back from the CT, for blocks of 32 voxels. Where a scan is too soft for that, the count is right but lies up
to a quarter of a winding beside the sheets. For most scans the Challenge publishes where its surface model sees a sheet, and
that gives the zero of every single tile back:

    1. on the predicted sheets the phase of a tile should be a whole number. Minus its mean there is the zero of the tile
    2. phase + zero - W says in every cell how far W is off, up to whole windings: the fraction r of the correction
    3. the correction N + r needs a whole number N for every place. They are chosen in the scroll's own coordinates, z, the
       place along the spiral, and W in quarters: there a sheet is a plane of the grid. N + r may hardly ever jump along a sheet
       (ALONG is the price of one winding), and seldom from one sheet to the next (ACROSS: a winding that the network missed or saw
       twice). TOTAL only breaks ties: of two answers that cost the same the smaller correction is taken

Step 3 is a linear program whose solution is whole without asking for it. It is solved like the field itself, with ADMM and the
FFT. Two neighbouring sheets can still get the same number, where a winding is missing. Tying tiles to predicted sheets, and
whole numbers from a minimum cut, are in villa's sheet graph too: docs/METHOD.md says what comes from where.
"""
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torch.nn.functional as F

from .solve import TAU, fft_size, free_memory, resample
from .tiles import cut

SHEET, WEAK = 0.45, 0.15  # a prediction above this is a sheet; a tile whose phase agrees less on the sheets gets no zero
ENOUGH = 0.5, 0.25  # share of tiles with a zero, and median agreement: with less than this the field is not anchored
LAYER, TURN, QUARTER = 16.0, 720, 4  # a box: voxels along z, parts of a turn, parts of a winding
ALONG, ACROSS = 16.0, 1.0
TOTAL = 0.002  # paid in every box, the others only where something jumps. At 0.2 a scroll whose W drifts outwards by more than half a
# winding got a ring of two sheets with the same number instead of the right numbers beyond it. ACROSS / (4 * windings) is safe
OWN = 0.5  # weight of the correction of its box in the correction of a cell


def level_of(prediction, level):
    """The level of a published prediction whose voxels are twice as wide as those of level `level` of the scan. Its level 0 is the
    level of the scan that it was made on. The name says which: ...-surface-m7-L2-th0.2.zarr begins at level 2"""
    made_on = re.search(r"-L(\d+)-", prediction.rstrip("/").split("/")[-1])
    wanted = level + 1 - (int(made_on[1]) if made_on else 0)
    if wanted < 0:
        raise ValueError(f"{prediction} was made on level {made_on[1]} of the scan: too coarse for a reading at level {level}")
    return wanted


def stamp(path):
    """The date and time in the name of a scan, or of something made from it: the 14 digits by which the Challenge tells scans apart"""
    names = [v for v in (path or "").split("/") if v.endswith(".zarr")]
    found = re.search(r"\d{14}", names[-1] if names else "")
    return found[0] if found else None


def zeros_from(readings, prediction, say=print):
    """tile_zeros, or None if the prediction shows too little to go by. This comes before the field is solved: whatever can go wrong
    with a prediction must not cost a solved field"""
    ours, theirs = stamp(readings.volume), stamp(prediction.root)
    if ours and theirs and ours != theirs:
        raise ValueError(f"{prediction.root} is not a prediction for the scan that was read, {readings.volume}")
    if not (ours and theirs):
        say("the names do not tell whether the prediction belongs to the scan that was read: make sure that it does", flush=True)
    if (readings.origins.max(0) // 2 >= prediction.shape).any():
        raise ValueError(f"{prediction.root} has {prediction.shape} voxels. It should have half as many as the scan along each axis: tiles lie beyond")
    zeros = tile_zeros(readings, prediction)
    share, agree = float((zeros[:, 1] >= WEAK).mean()), float(np.median(zeros[:, 1]))
    say(f"{100 * share:.0f} % of the tiles have a zero on the predicted sheets; median agreement {agree:.2f}, on a scale of 0 to 1", flush=True)
    if share >= ENOUGH[0] and agree >= ENOUGH[1]:
        return zeros
    say("warning: that is too little. The field will not be anchored but aligned to the CT", flush=True)
    return None


def tile_zeros(readings, prediction, threads=6):
    """(n, 2): what to add to the phase of every tile, in windings, and how well its phase agrees on the predicted sheets, 0 to
    1. The phase is the one that the network gave, without the sign: that is judged anew when `solve` drops the air around the
    roll, after this. `prediction` has voxels twice as wide as those of the readings. In the published ones the lower levels are
    not means, as in the scans: each keeps every second voxel of the one above. So voxel j of level 1 lies at 2 j of the readings,
    not at 2 j + 1/2"""
    side, out = readings.side // 2, np.zeros((len(readings), 2))
    rim = round(side * 5 / 96)  # the rim of a tile is read less well
    inner = (slice(rim, side - rim),) * 3
    at = [(2 * np.arange(rim, side - rim) + 0.5**prediction.level) / c - 0.5 for c in readings.cell]  # in cells of the phase

    def one(i):
        sheet = torch.from_numpy(cut(box, corner, readings.origins[i] // 2, side)[inner].astype(np.float32) / 255)
        phase = torch.from_numpy(resample(readings.phase(i), at).astype(np.float32))
        on = (sheet > SHEET) & torch.isfinite(phase)
        if on.sum() >= 80:
            w, p = sheet[on] ** 2, TAU * phase[on]
            mean = complex((w * torch.cos(p)).sum(), (w * torch.sin(p)).sum()) / float(w.sum())
            out[i] = -np.angle(mean) / TAU, abs(mean)

    with ThreadPoolExecutor(threads) as pool:
        for z in np.unique(readings.origins[:, 0]):
            those = np.flatnonzero(readings.origins[:, 0] == z)
            corner = readings.origins[those].min(0) // 2
            box = prediction.read(corner, readings.origins[those].max(0) // 2 + side)
            list(pool.map(one, those))
    return out


def mismatch(solver, readings, zeros, threads=6):
    """re, im: phase + zero - W as a phasor for every cell of papyrus, int8 in 1/127, 0 where no tile says anything. Where tiles
    overlap it is their mean: the middle of a tile counts more than its rim, and a tile that agrees well more than others"""
    grid = solver.grid
    re_, im, total = (np.zeros(tuple(grid.n), np.float32) for _ in range(3))

    def one(i):
        phase = (readings.phase(i) + np.float32(zeros[i, 0])) * np.float32(readings.sign[i])
        box, at, weight = [], [], np.float32(zeros[i, 1] ** 2)
        for k in range(3):
            q = (grid.axis[k] - readings.origins[i][k] + 0.5) / readings.cell[k] - 0.5
            inside = np.flatnonzero((q > -1e-6) & (q < phase.shape[k] - 1 + 1e-6))
            if not len(inside):
                return None
            box.append(slice(inside[0], inside[-1] + 1))
            at.append(q[inside])
            window = np.sin(np.pi * (at[k] + 0.5) / phase.shape[k]) ** 2
            weight = weight * window.astype(np.float32).reshape([-1 if d == k else 1 for d in range(3)])
        if all(np.abs(q - np.round(q)).max() < 1e-6 for q in at):  # cell on cell
            phase = phase[np.ix_(*[np.round(q).astype(int) for q in at])]
        else:
            phase = resample(phase, at).astype(np.float32)
        box = tuple(box)
        on = np.isfinite(phase) & mask[box]
        off = np.where(on, TAU * (phase - W[(slice(box[0].start - first, box[0].stop - first), *box[1:])]), 0)
        weight = np.where(on, weight, 0)
        return box, weight * np.cos(off), weight * np.sin(off), weight

    mask = solver.mask.cpu().numpy()
    with ThreadPoolExecutor(threads) as pool:
        for z in np.unique(readings.origins[:, 0]):
            those = np.flatnonzero((readings.origins[:, 0] == z) & (zeros[:, 1] >= WEAK))
            layers = np.flatnonzero((grid.axis[0] > z - 1) & (grid.axis[0] < z + readings.side))
            first = layers[0]
            W = solver.W[first : layers[-1] + 1].cpu().numpy()
            for found in pool.map(one, those):
                if found:
                    for whole, v in zip((re_, im, total), found[1:]):
                        whole[found[0]] += v
    for a, b, t in zip(re_, im, total):
        for v in (a, b):
            v /= np.maximum(t, 1e-6)
            np.round(v * 127, out=v)
    return re_.astype(np.int8), im.astype(np.int8)


def after(v, step, times=1):
    """The neighbour of every box one step on: along z, along the sheet, or across it"""
    return torch.roll(v, tuple(times * s for s in step), (0, 1, 2))


def steps(across):
    """Boxes (layer, quarter, place): the next one along z, along the sheet and across it, with the price of a jump and the weight
    that ADMM gives it. One quarter of a winding out, at the same angle, is one quarter and `across` places on, also when a whole
    winding is full: so the grid is periodic, as the FFT wants it."""
    return ((-1, 0, 0), ALONG, ALONG / 4), ((0, 0, -1), ALONG, ALONG / 4), ((0, -1, -across), ACROSS, 1.0)


def nearest_cost(y, r, tau):
    """argmin over x of |x - y|^2 / 2 + tau * c(x), where c is |x + r| at whole numbers x and linear in between"""
    low = torch.where(r >= 0, -1.0, 0.0)
    slope = torch.where(r >= 0, 2 * r - 1, 2 * r + 1)
    left, middle, right = y + tau, y - tau * slope, y - tau
    inner = torch.where(middle < low + 1, middle, torch.where(right < low + 1, low + 1, right))
    return torch.where(left < low, left, torch.where(middle < low, low, inner))


@torch.no_grad()
def whole_numbers(r, q, across, iterations=1200, relax=1.6, rho=0.0025, loose=0.002):
    """The whole number N of every box for which the corrections N + r cost least; q weighs the boxes, 0 = empty.

        sum over neighbours  price * min(q, q') * |N' - N + round(r' - r)|   +   sum  TOTAL * q * |N + r|

    Returns N, its cost and the share of the boxes where ADMM had not come to a whole number by itself; it stops once that is below
    `loose`. rho sets how fast the numbers can move as a whole, not what they end at: with 0.25 and 400 rounds they were still on their
    way where the count drifts by 2.5 windings, and a third of the boxes got a wrong one."""
    n, links = r.shape, []
    for step, price, weight in steps(across):
        price = price * torch.minimum(q, after(q, step))
        if step[0]:
            price[-1] = 0  # the last layer has no next one
        links.append((step, price, torch.round(after(r, step) - r), weight))
    f = [TAU * torch.fft.fftfreq(k, device=r.device) for k in n[:2]] + [TAU * torch.fft.rfftfreq(n[2], device=r.device)]
    z, u, j = f[0][:, None, None], f[1][None, :, None], f[2][None, None, :]
    bend = lambda w: 2 - 2 * torch.cos(w)
    inverse = 1 / (links[0][3] * bend(z) + links[1][3] * bend(j) + links[2][3] * bend(u + across * j) + rho)
    not_whole = lambda N: float((((N - torch.round(N)).abs() > 0.1) & (q > 0)).sum() / (q > 0).sum().clamp(min=1))
    near, dual = torch.zeros_like(r), torch.zeros_like(r)
    jumps, duals = ([torch.zeros_like(r) for _ in links] for _ in range(2))
    for k in range(iterations):
        right = rho * (near - dual)
        for (step, _, _, weight), v, y in zip(links, jumps, duals):
            e = v - y
            right += weight * (after(e, step, -1) - e)
        N = torch.fft.irfftn(torch.fft.rfftn(right) * inverse, s=n)
        for i, (step, price, whole, weight) in enumerate(links):
            x = relax * (after(N, step) - N) + (1 - relax) * jumps[i] + duals[i]
            e, t = x + whole, price / weight
            jumps[i] = torch.where(price > 0, (e - t).clamp(min=0) - (-e - t).clamp(min=0) - whole, x)
            duals[i] = x - jumps[i]
        x = relax * N + (1 - relax) * near + dual
        near = torch.where(q > 0, nearest_cost(x, r, TOTAL * q / rho), x)
        dual = x - near
        if k % 100 == 99 and not_whole(N) < loose:
            break
    cost = lambda N: float(sum((p * (after(N, s) - N + w).abs()).sum() for s, p, w, _ in links) + (TOTAL * q * (N + r).abs()).sum())
    rounded = [torch.floor(N + t) for t in (0.5, 0.35, 0.65, 0.2, 0.8)]
    costs = [cost(v) for v in rounded]
    best = int(np.argmin(costs))
    return rounded[best], costs[best], not_whole(N)


def smoothed(o, q, across, rounds=2):
    """The corrections averaged with those of the neighbouring boxes that differ by less than half a winding"""
    for _ in range(rounds):
        above, below = q * o, q.clone()
        for (step, _, _), share in zip(steps(across), (0.5, 0.5, 0.25)):
            for way in (1, -1):
                there, weight = after(o, step, way), share * after(q, step, way)
                if step[0]:
                    weight[-1 if way > 0 else 0] = 0
                weight = torch.where((there - o).abs() < 0.5, weight, 0)
                above += weight * there
                below += weight
        o = torch.where(below > 1e-6, above / below.clamp(min=1e-6), o)
    return o


def carried_on(o, known, rounds=TURN // 2):
    """The corrections of empty boxes, from the nearest boxes along the sheet: the cells there have no phase to go by"""
    o, known = torch.where(known, o, 0), known.float()
    for _ in range(rounds):  # half a turn is as far as it can be along the sheet
        above, count = torch.zeros_like(o), torch.zeros_like(o)
        for step in ((-1, 0, 0), (1, 0, 0), (0, 0, -1), (0, 0, 1)):
            there = after(known, step)
            if step[0]:
                there[-1 if step[0] < 0 else 0] = 0
            above += there * after(o, step)
            count += there
        fresh = (known == 0) & (count > 0)
        if not fresh.any():
            break
        o, known = torch.where(fresh, above / count.clamp(min=1), o), torch.where(fresh, 1.0, known)
    return o


class Boxes:
    """The papyrus in boxes of the scroll's own coordinates, and the box of every cell"""

    def __init__(self, solver, turn=TURN):
        if turn % QUARTER:
            raise ValueError(f"a turn cannot have {turn} parts: they must make whole quarters")
        self.solver, self.turn, self.across, grid = solver, turn, turn // QUARTER, solver.grid
        ends = [torch.aminmax(solver.W[a:b].cpu()[solver.mask[a:b]]) for a, b in solver.slabs() if solver.mask[a:b].any()]
        self.first = int(np.floor(min(float(v[0]) for v in ends))) - 3
        windings = int(np.ceil(max(float(v[1]) for v in ends))) + 3 - self.first + 1
        self.layer = (np.arange(grid.n[0]) * grid.h[0] / LAYER).astype(int)
        self.shape = int(self.layer[-1]) + 1, QUARTER, fft_size((windings + 2) * turn)

    def of(self, a, b):
        """The box of every cell of the layers a..b-1, as an index into the flat array of boxes (outside the papyrus: some box)"""
        s = self.solver
        t = ((s.grid.sense * s.grid.angle(a, b, s.device) + np.pi) / TAU * self.turn).long().clamp(0, self.turn - 1)
        v = torch.round(s.W[a:b] * QUARTER).long() - self.first * QUARTER
        u = v % QUARTER
        place = torch.div(v, QUARTER, rounding_mode="floor") * self.turn + t + u * self.across
        layer = torch.as_tensor(self.layer[a:b], device=s.device)[:, None, None]
        return (layer * QUARTER + u) * self.shape[2] + place.clamp(0, self.shape[2] - 1)

    def phasors(self, re_, im):
        """The mean phasor of every box, and how much papyrus says so (1: two cells or more). Near the axis boxes are narrower than
        cells: there a cell counts for every box that it covers, or the sheets would be full of holes"""
        s = self.solver
        reach = float(s.grid.h[2]) * self.turn / TAU / 2
        sums = torch.zeros((3, int(np.prod(self.shape))), dtype=torch.int32, device=s.device)  # whole numbers: the same on every card
        for a, b in s.slabs():
            x, y = (torch.from_numpy(v[a:b]).to(s.device).int() for v in (re_, im))
            on = s.mask[a:b].to(s.device) & ((x != 0) | (y != 0))
            if not on.any():
                continue
            box, values = self.of(a, b)[on], (x[on], y[on], torch.ones_like(x[on]))
            wide = (reach / s.grid.radius(a, b, s.device)[on].clamp(min=16)).long()
            for d in range(int(wide.max()) + 1):
                near = wide >= d
                for way in {d, -d}:
                    for total, v in zip(sums, values):
                        total.index_add_(0, box[near] + way, v[near])
        x, y, count = (v.view(self.shape).float() for v in sums)
        z = torch.complex(x / 127, y / 127)
        for v in (z, count):  # empty boxes take from their neighbours along the sheet
            v += sum(share * (v.roll(d, 2) + v.roll(-d, 2)) for d, share in ((1, 0.25), (2, 0.06)))
        return torch.where(count > 0.2, z / count.clamp(min=1e-3), 0), torch.where(count > 0.2, (count / 2).clamp(max=1), 0)


@torch.no_grad()
def corrections(solver, re_, im, turn=TURN, say=print):
    """What to add to W in every cell of papyrus so that whole numbers lie on the sheets (half, in main memory)"""
    boxes, device = Boxes(solver, turn), solver.device
    z, filled = boxes.phasors(re_, im)
    need = 150 * filled.numel()  # bytes
    if free_memory(device) < need:
        say(f"the card has less than the {need / 1e9:.1f} GB that the whole numbers take: the processor does them, which is slow", flush=True)
        z, filled = z.cpu(), filled.cpu()
    q, r = z.abs() ** 2 * filled, torch.angle(z) / TAU
    q = q / q[q > 0].mean()
    N, _, open_ = whole_numbers(r, q, boxes.across)
    o = carried_on(smoothed(N + r, q, boxes.across), q > 0)
    o, size, out = o.view(-1).to(device), z.abs().view(-1).to(device), torch.zeros(solver.mask.shape, dtype=torch.half)
    del z, filled, N
    say(f"whole numbers chosen for {int((q > 0).sum()) / 1e6:.1f} million boxes, {100 * open_:.1f} % of them only by rounding", flush=True)
    for a, b in solver.slabs():
        box = boxes.of(a, b)
        x, y = (torch.from_numpy(v[a:b]).to(device).float() / 127 for v in (re_, im))
        length = torch.hypot(x, y)
        own = size[box] * length.clamp(max=1) / length.clamp(min=1e-6)
        whole = o[box]
        d = torch.atan2(y * own + OWN * torch.sin(TAU * whole), x * own + OWN * torch.cos(TAU * whole)) / TAU
        d = torch.where(length > 0, d, whole - torch.round(whole))
        out[a:b] = ((d + torch.round(whole - d)) * solver.mask[a:b].to(device)).half().cpu()
    return out


@torch.no_grad()
def shift(solver, by):
    """Add the corrections to W. The cells just outside the papyrus follow it: the differences at its edge reach there"""
    n = len(solver.mask)
    for a, b in solver.slabs():
        a0, b0 = max(0, a - 2), min(n, b + 1)  # three layers at least, or avg_pool3d refuses the last one
        on, s = solver.mask[a0:b0].to(solver.device), by[a0:b0].to(solver.device).float()
        near = [F.avg_pool3d(v[None, None], 3, 1, 1)[0, 0] for v in (s, on.float())]
        out = near[0] / near[1].clamp(min=1e-6)
        for k in range(3):  # first of all the correction of the cell whose forward difference ends here
            there, known = s.roll(1, k), on.roll(1, k)
            if k == 0:
                known[0] = False
            out = torch.where(known, there, out)
        solver.W[a:b] += torch.where(on, s, out)[a - a0 : b - a0]


def anchor(solver, locked, readings, zeros, turn=TURN, say=print):
    """Correct solver.W as described above. `locked` is what `solve` returned with it, `zeros` what zeros_from returned. Returns the
    lock-in to `save` the field with: its coherence is that of the field as it was solved, and its phase is 0, since the whole numbers
    lie on the sheets by now"""
    shift(solver, corrections(solver, *mismatch(solver, readings, zeros), turn, say))
    (_, _, k), (_, _, wide) = locked
    return [None, None, k], [wide, torch.zeros_like(wide), wide]
