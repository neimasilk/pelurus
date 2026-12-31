"""The sheets of a solved field: the lines W = k, followed through every slice.

A sheet may fold back, or run almost straight away from the axis. A ray from the axis then meets it several times, or hardly at
all, while the line W = k goes along it all the same. W itself jumps by one where the angle is cut, so the lines are drawn on
T = W + sense * theta / 2 pi, which does not jump.
"""
import numpy as np
import torch
import torch.nn.functional as F
from scipy.linalg import solveh_banded
from scipy.optimize import isotonic_regression
from scipy.spatial import cKDTree

TAU = 2 * np.pi
FAR = 1e4  # windings: no sheet passes this value, which keeps the lines inside the slice and off the axis


def fill(V, rounds=60):
    """V with smooth values where it was NaN, so that a line can cross a gap, and where V was known.

    A gap takes the mean of the smallest block around it that holds something, and is then smoothed.
    """
    known = torch.isfinite(V)
    blocks = [(torch.nan_to_num(V)[None, None], known.float()[None, None])]
    while (blocks[-1][1] == 0).any() and min(blocks[-1][0].shape[-2:]) > 1:
        blocks.append(tuple(F.avg_pool2d(v, 2, ceil_mode=True) for v in blocks[-1]))
    out = None
    for total, weight in reversed(blocks):
        mean = total / weight.clamp(min=1e-9)
        if out is not None:
            coarse = F.interpolate(out, size=total.shape[-2:], mode="bilinear", align_corners=False)
            mean = torch.where(weight > 0, mean, coarse)
        out = mean
    cross = torch.tensor([[0, 1, 0], [1, 0, 1], [0, 1, 0]], device=V.device, dtype=out.dtype)[None, None] / 4
    for _ in range(rounds):
        out = torch.where(known, out, F.conv2d(F.pad(out, (1, 1, 1, 1), mode="replicate"), cross))
    return out[0, 0], known


def carry_on(T, y, x, spacing=16.0, sectors=(720, 72)):
    """T continued beyond the outermost papyrus of every direction, and inside the innermost: one winding per `spacing` voxels.

    An outer winding often ends on one side of the scroll before it does on the other. With flat values outside, its line would
    turn round at the edge of the papyrus and close on itself. With growing ones it goes on around the axis. y and x are counted
    from the axis, `sectors` is the number of directions that are told apart outside and inside. Also returns where it did so.
    """
    known, radius, turn = torch.isfinite(T), torch.hypot(y, x), torch.atan2(y, x) / TAU + 0.5
    r, t, out, anywhere = radius[known], T[known], T.clone(), torch.zeros_like(known)
    if not len(r):
        return out, anywhere
    for sign, n in zip((1, -1), sectors):  # the outer end of the papyrus, then the inner end
        s = torch.floor(turn[known] * n).long().clamp(0, n - 1)
        end = torch.full((n,), -1e9, device=T.device, dtype=r.dtype).scatter_reduce(0, s, sign * r, "amax")
        near = sign * r >= end[s] - 6
        total = lambda v: np.bincount(s[near].cpu().numpy(), v[near].cpu().numpy(), n)
        count, ends = total(torch.ones_like(r)), []
        have = np.flatnonzero(count)
        left = torch.floor(turn * n - 0.5)
        share, left = (turn * n - 0.5 - left).float(), left.long()
        for v in (total(r), total(t)):
            mean = np.interp(np.arange(n), np.r_[have - n, have, have + n], np.tile(v[have] / count[have], 3))
            mean = np.median([np.roll(mean, k) for k in range(-3, 4)], 0)  # a splinter in one direction does not count
            mean = torch.as_tensor(mean, device=T.device, dtype=torch.float32)
            ends.append(mean[left % n] * (1 - share) + mean[(left + 1) % n] * share)
        beyond = ~known & (sign * (radius - ends[0]) > 4)
        out, anywhere = torch.where(beyond, ends[1] + (radius - ends[0]).float() / spacing, out), anywhere | beyond
    return out, anywhere


@torch.no_grad()
def slice_map(field, z, grid=2.0, near=6.0):
    """T on a square grid over slice z, whether a node counts as papyrus, the grid's y and x, the centre, and the first and last
    k that the papyrus of this slice can have.

    An empty node between papyrus counts too if there is papyrus within `near` voxels whose T is on average less than half a
    winding away."""
    low, high = field.lo[1:], (field.lo + field.n * field.h)[1:]
    y, x = (np.arange(a, b, grid) for a, b in zip(low, high))
    points = np.stack(np.broadcast_arrays(float(z), y[:, None], x[None]), -1).reshape(-1, 3)
    T = field(points) + field.sense * field.umbilicus.angle(points) / TAU
    T = torch.as_tensor(T, dtype=torch.float32, device=field.device).view(len(y), len(x))
    known, centre = torch.isfinite(T), field.umbilicus(np.array([float(z)]))[0]
    dy, dx = np.broadcast_arrays(y[:, None] - centre[0], x[None] - centre[1])
    T, beyond = carry_on(T, *(torch.as_tensor(v.copy(), device=T.device) for v in (dy, dx)))
    T, _ = fill(T)
    reach = int(near // grid)
    d = torch.arange(-reach, reach + 1, device=T.device).float() * grid
    disc = (d[:, None] ** 2 + d[None] ** 2 <= near**2 + 1e-3).float()[None, None]
    around = lambda v: F.conv2d(v.float()[None, None], disc, padding=reach)[0, 0]
    count = around(known)
    close = known | (~beyond & (count > 0) & ((T - around(T * known) / count.clamp(min=1)).abs() < 0.5))
    # near the block's edge and round the axis the lines are turned by FAR, below: there they follow no sheet
    close[:2] = close[-2:] = close[:, :2] = close[:, -2:] = False
    close &= torch.as_tensor(np.hypot(dy, dx) > 3.2 * grid, device=T.device)
    span = (int(torch.floor(T[known].min())) - 1, int(torch.ceil(T[known].max())) + 1) if known.any() else (0, -1)
    T[0] = T[-1] = T[:, 0] = T[:, -1] = FAR
    T[torch.as_tensor(np.hypot(dy, dx) < 1.6 * grid, device=T.device)] = -FAR
    return T, close.cpu().numpy(), y, x, centre, span


@torch.no_grad()
def trace(T, y, x, centre, sense, begin, first, last):
    """The lines T - sense * angle / 2 pi = k of one slice, for k = first..last and angles from `begin` once around.

    Marching squares, for all k at once: in every square of the grid a line makes one step, from edge to edge, with the smaller
    values always on the same side. The angle of a square's corners is taken next to that of its middle, so a line runs on from
    square to square and ends only where the angle is cut. Lines that do not come from one side of the cut and go to the other are
    left out: closed loops, and pieces that return to the side they came from. Of the others the longest is kept for every k.
    Returns {k: (y, x, angle)}, in the order of the line.
    """
    device, ny, nx, grid = T.device, *T.shape, float(y[1] - y[0])
    y, x = (torch.as_tensor(v - c, device=device) for v, c in zip((y, x), centre))
    node = torch.atan2(y[:, None], x[None])
    middle = begin + torch.remainder(torch.atan2(y[:-1, None] + grid / 2, x[None, :-1] + grid / 2) - begin, TAU)
    W = []
    for a, b in ((0, 0), (0, 1), (1, 1), (1, 0)):  # corners, going round the square; edge e runs from corner e to e + 1
        corner = (slice(a, ny - 1 + a), slice(b, nx - 1 + b))
        angle = node[corner] - TAU * torch.round((node[corner] - middle) / TAU)
        W.append(T[corner].double() - sense * angle / TAU)
    W = torch.stack(W)
    low = (torch.floor(W.min(0).values) + 1).clamp(min=first)
    high = torch.floor(W.max(0).values).clamp(max=last)
    count, found = last - first + 1, []
    for level in range(count):
        i, j = torch.nonzero(low + level <= high, as_tuple=True)
        if not len(i):
            break
        k, w = low[i, j] + level, W[:, i, j]
        below = w < k
        after, following = torch.roll(w, -1, 0), torch.roll(below, -1, 0)
        t = (k - w) / (after - w)
        # an edge has one name in both squares that share it: horizontal ones first, then vertical ones, for every k
        name = torch.stack([i * nx + j, nx * ny + i * nx + j + 1, (i + 1) * nx + j, nx * ny + i * nx + j])
        name = name * count + (k - first).long()
        at = torch.stack([torch.stack([i + 0 * t[0], i + t[1], i + 1 + 0 * t[2], i + 1 - t[3]]),
                          torch.stack([j + t[0], j + 1 + 0 * t[1], j + 1 - t[2], j + 0 * t[3]])], -1)  # fmt: skip
        enter, leave = below & ~following, ~below & following

        def step(which, a, b):
            n = torch.arange(len(i), device=device)[which]
            a, b = a[which], b[which]
            found.append((name[a, n], name[b, n], k[n].long(), at[a, n], at[b, n], middle[i[n], j[n]]))

        single = leave.sum(0) == 1
        step(single, enter.float().argmax(0), leave.float().argmax(0))
        saddle = leave.sum(0) == 2  # two lines in one square: the mean of the corners tells which two corners they cut off
        if saddle.any():
            smaller = w.mean(0) < k
            u, s = (~below).float().argmax(0), below.float().argmax(0)
            for turn in (0, 2):
                step(saddle & smaller, (u + turn - 1) % 4, (u + turn) % 4)
                step(saddle & ~smaller, (s + turn) % 4, (s + turn - 1) % 4)
    if not found:
        return {}
    source, target, k, start, end, angle = (torch.cat(v) for v in zip(*found))
    n, own = len(k), torch.arange(len(k), device=device)
    order = torch.argsort(source)
    q = order[torch.searchsorted(source[order], target).clamp(max=n - 1)]
    linked = (source[q] == target) & ((angle[q] - angle).abs() < np.pi)  # never across the cut
    follower, steps = torch.where(linked, q, own), linked.long()
    leads = torch.ones(n, dtype=torch.bool, device=device)
    leads[follower[linked]] = False
    for _ in range(int(np.ceil(np.log2(n + 1))) + 1):  # every step finds the end of its line, and how far it is
        steps, follower = steps + steps[follower], follower[follower]
    ends = ~linked[follower]  # not so in a closed loop
    half = begin + np.pi
    a = torch.nonzero(leads & ends & (angle < half) & (angle[follower] > half))[:, 0]
    if not len(a):
        return {}
    a = a[torch.argsort(steps[a], descending=True)]
    _, which = np.unique(k[a].cpu().numpy(), return_index=True)
    a = a[torch.as_tensor(which, device=device)]
    kept = torch.zeros(n, dtype=torch.bool, device=device)
    kept[follower[a]] = True
    s = torch.nonzero(kept[follower] & ends)[:, 0]
    s = s[torch.argsort(k[s] * (n + 1) - steps[s])]
    point = start[s] * grid + torch.stack([y[0], x[0]])
    last_point = end[follower[a]] * grid + torch.stack([y[0], x[0]])
    ks, out = k[s].cpu().numpy(), {}
    point, last_point = point.cpu().numpy(), last_point.cpu().numpy()
    around, last_around = angle[s].cpu().numpy(), angle[follower[a]].cpu().numpy()
    cuts = np.flatnonzero(np.diff(ks)) + 1
    for i, (p, m) in enumerate(zip(np.split(point, cuts), np.split(around, cuts))):
        p, m = np.concatenate([p, last_point[i : i + 1]]), np.r_[m, last_around[i]]
        v = np.arctan2(p[:, 0], p[:, 1])
        out[int(ks[0 if i == 0 else cuts[i - 1]])] = p[:, 0] + centre[0], p[:, 1] + centre[1], v - TAU * np.round((v - m) / TAU)
    return out


def lines(field, z, begin):
    """{k: (y, x, angle)} of slice z, and a function that tells whether points y, x count as papyrus"""
    T, close, y, x, centre, span = slice_map(field, z)
    grid = y[1] - y[0]
    row = lambda v: np.clip(np.rint((v - y[0]) / grid).astype(int), 0, len(y) - 1)
    column = lambda v: np.clip(np.rint((v - x[0]) / grid).astype(int), 0, len(x) - 1)
    return trace(T, y, x, centre, field.sense, begin, *span), lambda a, b: close[row(a), column(b)]


def along_line(py, px):
    """Distance of every point of a line from its first one, along the line"""
    return np.r_[0, np.cumsum(np.hypot(np.diff(py), np.diff(px)))]


def first_angle(field):
    """Where villa's fitter begins a turn: at theta = -pi on an ACW scroll, which it mirrors in x first, at 0 on a CW one"""
    return 0.0 if field.sense > 0 else -np.pi


def nearest(nodes, py, px, s):
    """The place on a line that is nearest to each node: its distance along the line, and how far away it is"""
    line = np.c_[py, px]
    vertex = cKDTree(line).query(nodes)[1]
    at, away = s[vertex], np.full(len(nodes), np.inf)
    for a in (np.maximum(vertex - 1, 0), np.minimum(vertex, len(line) - 2)):  # the pieces of the line before and after it
        piece, long = line[a + 1] - line[a], s[a + 1] - s[a]
        share = np.clip(((nodes - line[a]) * piece).sum(1) / np.maximum(long**2, 1e-12), 0, 1)
        far = np.linalg.norm(line[a] + share[:, None] * piece - nodes, axis=1)
        at, away = np.where(far < away, s[a] + share * long, at), np.minimum(far, away)
    return at, away


def carry(nodes, py, px, s, reach=10.0):
    """Where on the line of the next slice the nodes of this one go, as distances along it.

    Each goes to the place nearest to it, but they keep their order, and springs between neighbours pull them towards even
    distances. The spring to its own place is `reach`**2 times weaker, less if that place is far off, so an uneven spot is
    spread over about `reach` nodes at once, and more with every slice.
    """
    n, (at, away) = len(nodes), nearest(nodes, py, px, s)
    weight = 1 / (1 + (away / 4) ** 2)
    ordered = isotonic_regression(at, weights=weight).x
    weight = weight / (1 + ((ordered - at) / 4) ** 2) / reach**2
    band, right = np.stack([np.full(n, -1.0), weight + 2]), weight * ordered
    for end in (0, -1):  # half a distance from either end of the line
        band[1, end] += 1
    right[-1] += 2 * s[-1]
    return solveh_banded(band, right)


def between(at, step):
    """More places along a line where two neighbours are more than one and a half steps apart: all places in order, and where
    each stands among the old ones (2.5: halfway between the third and the fourth)"""
    apart = np.diff(at)
    parts = np.where(apart > 1.5 * step, np.ceil(apart / step), 1).astype(int)
    first = np.repeat(np.cumsum(parts) - parts, parts)
    old = np.r_[np.repeat(np.arange(len(parts)), parts) + (np.arange(parts.sum()) - first) / np.repeat(parts, parts), len(at) - 1]
    return np.interp(old, np.arange(len(at)), at), old


def follow(field, z, step=4.0, begin=None, samples=24, say=None, gaps=False, add=False):
    """{k: points (slices, columns, 2) in y, x}: every sheet from the angle `begin` once around, NaN where there is no papyrus.

    The columns are about `step` voxels apart along the sheet, rather less than more: enough for nine out of ten of the `samples`
    slices that are looked at first. In the first slice of a sheet they are spread evenly. From there each stays on its piece of
    papyrus from slice to slice (carry), also where the sheet folds, or moves sideways.

    With add=True columns are added on the way, wherever a sheet has grown so much longer that two of them are more than one and
    a half steps apart; in the slices before, they lie between their neighbours. With gaps=True the points run on through the
    gaps, and {k: (points, whether there is papyrus)} is returned.
    """
    begin, z = first_angle(field) if begin is None else begin, np.asarray(z, float)
    long, nodes, out, there, added, most = {}, {}, {}, {}, {}, {}
    for i in np.unique(np.linspace(0, len(z) - 1, samples).round().astype(int)):
        for k, line in lines(field, z[i], begin)[0].items():
            long.setdefault(k, []).append(along_line(*line[:2])[-1])
    for i in range(len(z)):
        here, close = lines(field, z[i], begin)
        for k, (py, px, _) in here.items():
            s = along_line(py, px)
            if k in nodes:
                at = carry(nodes[k], py, px, s)
                if add and len(at) < most[k]:
                    at, old = between(at, step)
                    if len(old) > len(nodes[k]):
                        added.setdefault(k, {})[i] = old
            else:
                columns = max(1, int(np.ceil(np.quantile(long.get(k, s[-1:]), 0.9) / step)))
                out[k], there[k], most[k] = [None] * len(z), [None] * len(z), 4 * columns + 100
                at = (np.arange(columns) + 0.5) * s[-1] / columns
            nodes[k] = np.c_[np.interp(at, s, py), np.interp(at, s, px)]
            out[k][i], there[k][i] = nodes[k].astype(np.float32), close(*nodes[k].T)
        if say and i % 100 == 0:
            say(f"slice {i + 1} of {len(z)}", flush=True)
    for k in out:  # one table per sheet, with all columns in every slice
        column = np.arange(len(nodes[k]), dtype=float)
        points, papyrus = np.full((len(z), len(column), 2), np.nan, np.float32), np.zeros((len(z), len(column)), bool)
        for i in range(len(z) - 1, -1, -1):
            if out[k][i] is None:
                continue
            left, share = np.floor(column).astype(int), (column % 1)[:, None].astype(np.float32)
            right = np.ceil(column).astype(int)
            points[i] = out[k][i][left] * (1 - share) + out[k][i][right] * share
            papyrus[i] = there[k][i][left] & there[k][i][right]
            out[k][i] = there[k][i] = None
            if i in added.get(k, {}):
                old = added[k][i]
                column = np.interp(column, np.arange(len(old)), old)
        out[k], there[k] = points, papyrus
    found = [k for k in sorted(out) if there[k].any()]
    if gaps:
        return {k: (out[k], there[k]) for k in found}
    for k in found:
        out[k][~there[k]] = np.nan
    return {k: out[k] for k in found}


def evenly(nodes, there, step, part=0.5):
    """Nodes (slices, columns, 2) of one sheet moved along it, to `step` voxels apart on the middle course of these slices, or, with
    another `part`, to at most that in this part of the slices. NaN where not `there`, and where a slice has less than one node in
    three steps."""
    apart = np.linalg.norm(np.diff(nodes, axis=1), axis=2)
    apart[~(there[:, 1:] & there[:, :-1])] = np.nan
    have = np.flatnonzero(np.isfinite(apart).any(0))
    if len(have) < 8:
        return nodes[:, :0]
    middle = np.interp(np.arange(apart.shape[1]), have, np.nanquantile(apart[:, have], part, 0))
    s = np.r_[0, np.cumsum(middle)]
    at = np.interp(np.arange(int(s[-1] // step) + 1) * step + s[-1] % step / 2, s, np.arange(len(s)))
    left = np.floor(at).astype(int).clip(0, len(s) - 2)
    t = (at - left)[None, :, None].astype(nodes.dtype)
    kept = np.where(there[..., None], nodes, np.nan)
    a, b = kept[:, left], kept[:, left + 1]
    return np.where(np.linalg.norm(b - a, axis=2, keepdims=True) <= 3 * step, a * (1 - t) + b * t, np.nan)
