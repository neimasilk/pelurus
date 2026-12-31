"""Alignment: a slow drift of the count against the sheets, measured in the CT and taken out. No labels are used.

The integers of W are meant to lie on the sheets. One number for the whole block (`phase0`) puts them there on average, but
the solve can gain or lose a little with every winding, and over a hundred windings that adds up: in one part of the scroll
the integers lie on the sheets, in another between them. The phase of the lock-in at 48 voxels says how far they are off at
every place, up to whole windings. It is averaged over blocks of 32 voxels, made continuous from block to block, smoothed,
and added to W.

Only the fraction is measured: a sheet that was skipped or counted twice stays so. Around the end of such a sheet the phases
do not close, and somewhere the drift has to jump by a whole winding. `unwrap` puts these jumps where the phase was measured
badly and keeps them, and the drift itself, as small as it can.
"""
import numpy as np
import torch
import torch.nn.functional as F
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

TAU = 2 * np.pi
BLOCK = 32.0  # voxels, side of the blocks the phase is averaged over
FILLED = 0.1  # blocks with less papyrus than this are left out and filled in from their neighbours
STILL = 0.1  # what a winding of drift costs between two blocks; a winding of disagreement with their phases costs 1 on average
ROUNDS, SOFT = 30, 0.02  # of re-weighting; windings below which the cost is a square and no longer a straight line


def block_sums(read, n, block):
    """Sums over blocks of cells. read(a, b) gives the layers a..b-1 of an array of the shape n."""
    m = [-(-int(s) // k) for s, k in zip(n, block)]
    out = np.zeros(m, np.float32)
    for i in range(m[0]):
        layers = read(i * block[0], min((i + 1) * block[0], int(n[0]))).sum(0, dtype=np.float32)
        full = np.zeros((m[1] * block[1], m[2] * block[2]), np.float32)
        full[: layers.shape[0], : layers.shape[1]] = layers
        out[i] = full.reshape(m[1], block[1], m[2], block[2]).sum((1, 3))
    return out


def differences(v):
    """v[next block] - v[block] along the three axes, 0 at the far side"""
    out = torch.zeros((3, *v.shape), dtype=v.dtype, device=v.device)
    for k in range(3):
        m = v.shape[k] - 1
        out[k].narrow(k, 0, m).copy_(v.narrow(k, 1, m) - v.narrow(k, 0, m))
    return out


def gather(q):
    """The transpose of `differences`"""
    out = torch.zeros_like(q[0])
    for k in range(3):
        m = out.shape[k] - 1
        out.narrow(k, 1, m).add_(q[k].narrow(k, 0, m))
        out.narrow(k, 0, m).sub_(q[k].narrow(k, 0, m))
    return out


def least_jumps(phase, weight, still=STILL, rounds=ROUNDS, soft=SOFT, steps=400):
    """The d with the least sum over neighbouring blocks of w |difference of d - wrapped difference of the phase| +
    still |difference of d|. A convex problem, solved by re-weighted least squares with conjugate gradients."""
    w = torch.zeros((3, *phase.shape), dtype=torch.float64, device=phase.device)
    diagonal = lambda c: c.sum(0) + sum(torch.roll(c[k], 1, k) for k in range(3))
    for k in range(3):
        m = phase.shape[k] - 1
        w[k].narrow(k, 0, m).copy_(torch.minimum(weight.narrow(k, 0, m), weight.narrow(k, 1, m)))
    link = w > 0
    if not link.any():
        return torch.zeros_like(phase)
    w = w / w[link].mean()
    step = differences(phase)
    step = (step - torch.round(step)) * link
    fit, rest, d = w, still * link, torch.zeros_like(phase)
    for _ in range(rounds):
        cost = fit + rest
        scale = 1 / (diagonal(cost) + 1e-6)
        goal = gather(fit * step)
        r = goal - gather(cost * differences(d)) - 1e-6 * d
        p = scale * r
        rho, enough = (r * p).sum(), 1e-4 * goal.norm()
        for _ in range(steps):
            if r.norm() <= enough:
                break
            Ap = gather(cost * differences(p)) + 1e-6 * p
            alpha = rho / (p * Ap).sum()
            d, r = d + alpha * p, r - alpha * Ap
            q = scale * r
            rho, before = (r * q).sum(), rho
            p = q + rho / before * p
        e = differences(d)
        fit = w / torch.sqrt((e - step) ** 2 + soft**2)
        rest = still * link / torch.sqrt(e**2 + soft**2)
    return d


def unwrap(phasor, weight, device="cpu"):
    """The phase of the phasors in windings, continuous from block to block, with as few jumps and as little drift as the phases
    allow (`least_jumps`). Where the weight is less than STILL times its mean, the drift is held rather than followed. Blocks of
    weight 0 stay NaN. Every separate piece gets the whole number that brings its mean closest to 0."""
    phase, index, known = np.angle(phasor) / TAU, np.arange(phasor.size).reshape(phasor.shape), weight > 0
    d = least_jumps(torch.as_tensor(phase, device=device), torch.as_tensor(weight, dtype=torch.float64, device=device)).cpu().numpy()
    first, second = [], []
    for k in range(3):
        a, b = (tuple(s if m == k else slice(None) for m in range(3)) for s in (slice(0, -1), slice(1, None)))
        both = known[a] & known[b]
        first.append(index[a][both])
        second.append(index[b][both])
    first, second = np.concatenate(first), np.concatenate(second)
    links = coo_matrix((np.ones(len(first)), (first, second)), (phasor.size, phasor.size))
    piece = connected_components(links, directed=False)[1].reshape(phasor.shape)[known]
    phase, d, weight = phase[known], d[known], weight[known]
    total = lambda v: np.bincount(piece, weight * v)  # over the blocks of each piece
    off = np.exp(1j * TAU * (phase - d))
    d = d + (np.angle(total(off.real) + 1j * total(off.imag)) / TAU)[piece]
    d = phase - np.round(phase - d)  # the phase itself again, on the branch that lies next to d
    out = np.full(phasor.shape, np.nan)
    out[known] = d - np.round(total(d) / np.maximum(total(1.0), 1e-300))[piece]
    return out


def smooth(values, weight, sigma=1.0):
    """Weighted Gaussian mean; where nothing lies near, ever wider ones"""
    known = np.isfinite(values) & (weight > 0)
    w = np.where(known, weight, 0).astype(float)
    above, below = np.zeros(values.shape), np.zeros(values.shape)
    for wider, share in ((1, 1.0), (2, 1e-2), (4, 1e-4), (8, 1e-6), (16, 1e-8)):
        above += share * gaussian_filter(w * np.where(known, values, 0), wider * sigma, mode="constant")
        below += share * gaussian_filter(w, wider * sigma, mode="constant")
    return above / np.maximum(below, 1e-30)


def measure(re, im, mask, h, phase0=0.0, device="cpu"):
    """(drift, block): what has to be added to W + phase0 so that its integers lie on the sheets, one value for every block of
    `block` cells. re, im: the lock-in at 48 voxels, a unit phasor times the coherence, 0 outside the papyrus or masked."""
    n, block = mask.shape, [max(1, round(BLOCK / float(v))) for v in h]
    papyrus = block_sums(lambda a, b: mask[a:b].numpy().astype(np.float32), n, block)
    layers = lambda v: block_sums(lambda a, b: (v[a:b].float() * mask[a:b]).numpy(), n, block)
    phasor = (layers(re) + 1j * layers(im)) / np.maximum(papyrus, 1) * np.exp(-1j * TAU * phase0)
    share = papyrus / np.prod(block)
    weight = np.where(share > FILLED, np.abs(phasor) ** 2 * share, 0.0)
    if not (weight > 0).any():
        return np.zeros(papyrus.shape, np.float32), block
    return smooth(unwrap(phasor, weight, device), weight).astype(np.float32), block


def layers_of(drift, block, n, a, b, device="cpu"):
    """The drift at the cells of the layers a..b-1 of a grid of n cells, linear between the middles of the blocks"""
    z = ((torch.arange(a, b) + 0.5) / block[0] - 0.5).clamp(0, len(drift) - 1)
    low = z.floor().long()
    high = (low + 1).clamp(max=len(drift) - 1)
    first = int(low.min())
    near = torch.as_tensor(np.asarray(drift[first : int(high.max()) + 1], np.float32), device=device)[:, None]
    size = [near.shape[2] * block[1], near.shape[3] * block[2]]
    near = F.interpolate(near, size=size, mode="bilinear", align_corners=False)[:, 0, : int(n[1]), : int(n[2])]
    part = (z - low).float().to(device)[:, None, None]
    return near[low - first] * (1 - part) + near[high - first] * part
