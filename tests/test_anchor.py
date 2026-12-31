"""The anchor: a zero for every tile from predicted sheets, whole numbers that hold along the sheets, and a field put back on them."""
import numpy as np
import pytest
import torch
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from pelurus import anchor
from pelurus.field import Field, save
from pelurus.solve import TAU, Grid, Settings, Solver
from pelurus.umbilicus import Umbilicus

SIDE, SIZE, CENTRE, PITCH = 192, 576, 288.0, 13.0
radius = lambda y, x: np.hypot(y - CENTRE, x - CENTRE)
angle = lambda y, x: np.arctan2(y - CENTRE, x - CENTRE)


def bump(y, x):
    """How far the made-up field is off: up to 0.7 windings around one side of the scroll, and nothing on the other"""
    return 0.7 * np.exp(-((angle(y, x) / 0.9) ** 2)) * np.clip((radius(y, x) - 80) / 60, 0, 1)


def drift(y, x):
    """One and a half windings from the axis to the rim"""
    return 1.5 * radius(y, x) / 260


class Scroll:
    """The tiles of a made-up scroll and the prediction of its sheets. Every tile has its own zero and sign, and one in six
    a phase that has nothing to do with the sheets"""

    level, volume = 0, "somewhere/20250101000000-9um-masked.zarr"

    def __init__(self, sense, side=SIDE, seed=0, inner=60):
        self.sense, self.side, self.cell, self.inner = sense, side, np.array([8.0, 4.0, 4.0]) * side / 192, inner
        starts = lambda size: sorted({*range(0, size - side, side // 2), size - side})
        self.origins = np.array([(z, y, x) for z in starts(SIDE) for y in starts(SIZE) for x in starts(SIZE)])
        r = np.random.default_rng(seed)
        self.grows, self.zero = r.choice([-1.0, 1.0], len(self)), r.uniform(-5, 5, len(self))
        self.sign = self.grows.copy()
        self.lost = r.uniform(size=len(self)) < 1 / 6

    def __len__(self):
        return len(self.origins)

    def count(self, z, y, x):
        return radius(y, x) / PITCH - self.sense * angle(y, x) / TAU

    def inside(self, z, y, x):
        return (radius(y, x) > self.inner) & (radius(y, x) < 260) & (z < SIDE)

    def phase(self, i):
        axes = [o + (np.arange(n) + 0.5) * c - 0.5 for o, n, c in zip(self.origins[i], (24, 48, 48), self.cell)]
        z, y, x = np.meshgrid(*axes, indexing="ij")
        middle = self.origins[i][1:] + self.side / 2
        turns = np.round((angle(y, x) - angle(*(middle + 0.1))) / TAU)  # one branch inside a tile
        W = self.count(z, y, x) + self.sense * turns
        if self.lost[i]:
            W = 0.6 * W + 0.01 * (y + z)
        return np.where(self.inside(z, y, x), self.grows[i] * W + self.zero[i], np.nan).astype(np.float32)


class Sheets:
    """Level 1 of a prediction of the sheets of a made-up scroll: every second voxel, as in the published ones"""

    root, level, shape = "somewhere/20250101000000-surface-m7.zarr/1/", 1, (SIDE // 2, SIZE // 2, SIZE // 2)

    def __init__(self, scroll):
        self.scroll = scroll

    def read(self, lo, hi):
        z, y, x = np.meshgrid(*[2.0 * np.arange(a, b) for a, b in zip(lo, hi)], indexing="ij")
        W = self.scroll.count(z, y, x)
        return np.where((np.abs(W - np.round(W)) < 0.12) & self.scroll.inside(z, y, x), 230, 20).astype(np.uint8)


def tied(solver, locked, scroll):
    return anchor.anchor(solver, locked, scroll, anchor.zeros_from(scroll, Sheets(scroll)), turn=144)


def wrong_field(scroll, by=bump):
    """A field that is off by as much as `by` says"""
    s = Settings(cell=(16, 8, 8))
    grid = Grid([0, 0, 0], [SIDE, SIZE, SIZE], s.cell, Umbilicus([[0, CENTRE, CENTRE], [300, CENTRE, CENTRE]]), scroll.sense)
    n = tuple(int(v) for v in grid.n)
    solver = Solver(grid, torch.zeros((3, *n)), torch.zeros((3, *n), dtype=torch.int8), torch.ones(n, dtype=torch.bool), s, "cpu")
    z, y, x = np.meshgrid(*grid.axis, indexing="ij")
    solver.W.copy_(torch.from_numpy(scroll.count(z, y, x) - by(y, x)))
    solver.mask.copy_(torch.from_numpy(scroll.inside(z, y, x)))
    k = solver.mask.half() / 2
    return solver, ([None, None, k], [k * 0, k, k]), s  # a lock-in that asks for a quarter of a winding everywhere


@pytest.mark.parametrize("sense,side", [(1, 192), (-1, 192), (-1, 128)], ids=["CW", "ACW", "enlarged"])
def test_a_field_is_put_onto_the_sheets(sense, side, tmp_path):
    scroll = Scroll(sense, side)
    solver, locked, s = wrong_field(scroll)
    r = np.random.default_rng(1)
    far, theta = r.uniform(70, 250, 20000), r.uniform(-np.pi, np.pi, 20000)
    x = np.c_[r.uniform(20, 170, 20000), CENTRE + far * np.sin(theta), CENTRE + far * np.cos(theta)]
    before = solver.W.clone()
    done = tied(solver, locked, scroll)
    save(tmp_path / "f.npz", solver, done, s)
    for aligned in (False, True):  # there is no drift left to take out
        f = Field(tmp_path / "f.npz", device="cpu", aligned=aligned)
        d = f(x) - scroll.count(*x.T)
        off = np.abs(d - np.round(np.median(d)))
        assert np.isfinite(d).all() and np.quantile(off, 0.99) < 0.1, "also where the field was off by more than half a winding"
    assert float((solver.W - before)[solver.mask].max()) > 0.6
    edge = np.abs(np.linalg.norm(f.R[1:].float().numpy(), axis=0)[f.mask.numpy()] * PITCH - 1)
    assert np.quantile(edge, 0.99) < 0.25  # the gradient, also at the edge of the papyrus


@pytest.mark.parametrize("by", [drift, lambda y, x: 0.35 + 1.1 * bump(y, x)], ids=["outwards", "one side"])
def test_a_field_that_drifts_by_more_than_a_winding(by):
    """The numbers follow it everywhere, from close to the axis on, instead of saving corrections with a ring of double numbers"""
    scroll = Scroll(1, inner=20)
    solver, locked, _ = wrong_field(scroll, by)
    z, y, x = np.meshgrid(*solver.grid.axis, indexing="ij")
    tied(solver, locked, scroll)
    m = solver.mask.numpy() & (radius(y, x) > 30) & (radius(y, x) < 250)
    d = (solver.W.numpy() - scroll.count(z, y, x))[m]
    assert (np.abs(d - np.round(np.median(d))) < 0.25).mean() > 0.995


def test_zeros():
    scroll = Scroll(1)
    zeros = anchor.tile_zeros(scroll, Sheets(scroll))
    good = ~scroll.lost & (zeros[:, 1] > 0)
    d = zeros[good, 0] + scroll.zero[good]
    assert good.sum() > 15 and np.abs(d - np.round(d)).max() < 0.015 and zeros[good, 1].min() > 0.8
    assert np.median(zeros[scroll.lost, 1]) < 0.3
    scroll.sign[::2] *= -1  # `solve` judges the signs anew when it has dropped the air, and the zeros are measured before that
    assert np.array_equal(zeros, anchor.tile_zeros(scroll, Sheets(scroll)))


def test_the_level_of_a_prediction():
    """Published predictions of the 2.4 um scans begin at level 2 of the scan"""
    name = "PHercX/representations/predictions/surfaces/20250101000000-surface-20260413222639-surface-m7-L{}-th0.2.zarr"
    assert [anchor.level_of(name.format(0), k) for k in (0, 2)] == [1, 3]
    assert [anchor.level_of(name.format(2) + "/", k) for k in (1, 2)] == [0, 1]
    assert anchor.level_of("my/prediction.zarr", 0) == 1
    with pytest.raises(ValueError, match="too coarse"):
        anchor.level_of(name.format(2), 0)


def test_a_last_slab_of_one_layer():
    solver, *_ = wrong_field(Scroll(1))
    before, by = solver.W.clone(), solver.W.half() / 100
    n = len(solver.mask)
    solver.slabs = lambda: [(0, n)]
    anchor.shift(solver, by)
    whole = solver.W.clone()
    solver.W.copy_(before)
    solver.slabs = lambda: [(0, n - 1), (n - 1, n)]
    anchor.shift(solver, by)
    assert torch.equal(whole, solver.W)


def test_too_little_to_go_by(capsys):
    scroll = Scroll(1)
    empty = Sheets(scroll)
    empty.read = lambda lo, hi: np.zeros([b - a for a, b in zip(lo, hi)], np.uint8)
    assert anchor.zeros_from(scroll, empty) is None
    assert "aligned to the CT" in capsys.readouterr().out


def test_another_scan(capsys):
    scroll = Scroll(1)
    other = Sheets(scroll)
    other.root = "somewhere/20240202000000-surface-m7.zarr/1/"
    with pytest.raises(ValueError, match="not a prediction for the scan"):
        anchor.zeros_from(scroll, other)
    other.root, other.shape = Sheets.root, (10, 10, 10)
    with pytest.raises(ValueError, match="tiles lie beyond"):
        anchor.zeros_from(scroll, other)
    assert "make sure" not in capsys.readouterr().out
    own = Sheets(scroll)
    own.root = "20991231235959/my-sheets.zarr/1/"  # only the name of the file counts, not that of a folder
    assert anchor.zeros_from(scroll, own) is not None
    assert "make sure" in capsys.readouterr().out


def test_parts_of_a_turn():
    solver, *_ = wrong_field(Scroll(1))
    with pytest.raises(ValueError, match="whole quarters"):
        anchor.Boxes(solver, turn=50)


def test_empty_boxes_far_from_a_reading():
    """They take the correction of the nearest box along the sheet, however far away it is"""
    o, known = torch.zeros((1, 4, 720)), torch.zeros((1, 4, 720), dtype=torch.bool)
    o[0, :, 100], known[0, :, 100] = torch.tensor([0.1, 0.2, 0.3, 0.4]), True
    assert torch.allclose(anchor.carried_on(o, known), o[:, :, 100:101].expand(o.shape))


def test_a_card_that_is_too_small(monkeypatch, capsys):
    scroll = Scroll(1)
    fields = [wrong_field(scroll) for _ in range(2)]
    tied(*fields[0][:2], scroll)
    monkeypatch.setattr(anchor, "free_memory", lambda device: 0)
    tied(*fields[1][:2], scroll)
    assert "the processor does them" in capsys.readouterr().out and torch.equal(fields[0][0].W, fields[1][0].W)


@pytest.mark.parametrize("off", [2.5, 4.0])
def test_whole_numbers_follow_a_long_drift(off):
    """A perfect scroll of 35 windings whose count slides off by several windings from the axis to the rim: every box keeps the same number"""
    windings, turn, across = 35, 720, 180
    place = np.arange(anchor.fft_size((windings + 9) * turn))
    true, q = (np.zeros((1, 4, len(place)), np.float32) for _ in range(2))
    for u in range(4):
        true[:, u] = 0.2 + off * (place / turn - 3) / windings
        q[:, u] = ((place - u * across) // turn >= 3) & ((place - u * across) // turn < windings + 3)
    whole = np.round(true)
    N, _, _ = anchor.whole_numbers(torch.from_numpy(true - whole), torch.from_numpy(q), across)
    d = (N.numpy() - whole)[q > 0]
    assert (d == np.median(d)).mean() > 0.999


def test_whole_numbers_cost_least():
    """Against a linear program solver, on random fractions with a plane of missing windings and empty boxes"""
    shape, across, rng = (3, 4, 60), 3, np.random.default_rng(3)
    true = 0.35 * np.sin(np.arange(60) / 9)[None, None] + 0.8 * (np.arange(60) > 33)[None, None] + rng.normal(0, 0.12, shape)
    r, q = true - np.round(true), rng.uniform(0.2, 2, shape) * (rng.uniform(size=shape) > 0.1)
    as_tensor = lambda v: torch.from_numpy(v).float()
    N, cost, _ = anchor.whole_numbers(as_tensor(r), as_tensor(q), across)
    size, index = r.size, np.arange(r.size).reshape(shape)
    rows, prices, wholes = [], [], []
    for step, price, _ in anchor.steps(across):
        there = np.roll(index, step, (0, 1, 2))
        p = price * np.minimum(q, q.ravel()[there])
        if step[0]:
            p[-1] = 0
        rows.append(there.ravel())
        prices.append(p.ravel())
        wholes.append(np.round(r.ravel()[there] - r).ravel())
    there, p, whole = map(np.concatenate, (rows, prices, wholes))
    links = len(there)
    here = np.tile(np.arange(size), 3)
    row, one = np.arange(links), np.ones(links)
    jump = coo_matrix((np.r_[one, -one, -one, one], (np.r_[row, row, row, row], np.r_[there, here, size + row, size + links + row])), (links, size + 2 * links))
    # the cost of the correction itself, linear between whole numbers: three straight pieces, the largest of them counts
    low, slope = np.where(r >= 0, -1, 0).ravel(), np.where(r >= 0, 2 * r - 1, 2 * r + 1).ravel()
    r, w = r.ravel(), anchor.TOTAL * q.ravel()
    level = np.abs(low + r) - slope * low
    pieces = [(-np.ones(size), -r), (slope, level), (np.ones(size), r)]  # t >= a N + b
    eye = np.arange(size)
    at = size + 2 * links + eye
    above = coo_matrix(
        (np.concatenate([np.r_[a, -np.ones(size)] for a, _ in pieces]),
         (np.concatenate([np.r_[eye, eye] + i * size for i in range(3)]), np.concatenate([np.r_[eye, at]] * 3))),
        (3 * size, 2 * size + 2 * links),
    )  # fmt: skip
    jump.resize(links, 2 * size + 2 * links)
    c = np.r_[np.zeros(size), p, p, w]
    bounds = [(-3, 3)] * size + [(0, None)] * (2 * links + size)
    best = linprog(c, A_ub=above.tocsr(), b_ub=-np.concatenate([b for _, b in pieces]), A_eq=jump.tocsr(), b_eq=-whole, bounds=bounds)
    assert best.success and cost <= best.fun * 1.002 + 1e-3
    assert np.abs(N.numpy()).max() >= 1
