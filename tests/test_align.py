"""The drift of the count against the sheets: measured from phases that are known, and taken out again."""
import numpy as np
import pytest
import torch

from pelurus import align
from pelurus.field import Field, save
from pelurus.lockin import lock_in
from pelurus.solve import TAU, Grid, Settings, Solver
from pelurus.umbilicus import Umbilicus

SIDE, SIZE, CENTRE, PITCH = 192, 576, 288.0, 13.0


def drift_of(r):
    """In windings: none at the axis, one at the rim. In the real scrolls we saw the same over five times the distance."""
    return (r / 260.0) ** 2


def cells(n, h):
    return [(np.arange(k) + 0.5) * s - 0.5 for k, s in zip(n, h)]


def test_drift_is_found_beyond_half_a_winding():
    n, h, noise = (24, 144, 144), (8.0, 4.0, 4.0), np.random.default_rng(0)
    z, y, x = np.meshgrid(*cells(n, h), indexing="ij")
    r = np.hypot(y - CENTRE, x - CENTRE)
    true, mask = drift_of(r) - 0.6, (r > 50) & (r < 260)
    phase = np.exp(1j * TAU * (true + 0.08 * noise.normal(size=true.shape))) * 0.5 * mask
    half = lambda v: torch.from_numpy(v.astype(np.float32)).half()
    drift, block = align.measure(half(phase.real), half(phase.imag), torch.from_numpy(mask), h)
    assert block == [4, 8, 8] and drift.shape == (6, 18, 18) and np.isfinite(drift).all()
    found = align.layers_of(drift, block, n, 0, n[0]).numpy()
    d = (found - true)[mask]
    d -= np.round(np.median(d))  # whole windings are free
    assert np.ptp(true[mask]) > 0.9 and np.abs(np.median(d)) < 0.03 and np.quantile(np.abs(d), 0.95) < 0.2
    parts = torch.cat([align.layers_of(drift, block, n, a, min(a + 5, n[0])) for a in range(0, n[0], 5)])
    assert np.array_equal(parts.numpy(), found)


def test_pieces_and_gaps():
    """Two pieces of papyrus that do not touch: each gets the whole number that is closest to no drift"""
    phasor, weight = np.ones((3, 9, 9), complex) * np.exp(1j * TAU * 0.4), np.ones((3, 9, 9))
    weight[:, :, 4] = 0
    phasor[:, :, 5:] = np.exp(-1j * TAU * 0.3)
    out = align.unwrap(phasor, weight)
    assert np.allclose(out[:, :, :4], 0.4) and np.allclose(out[:, :, 5:], -0.3) and np.isnan(out[:, :, 4]).all()
    filled = align.smooth(out, weight)
    assert np.isfinite(filled).all() and -0.3 < filled[1, 4, 4] < 0.4


def test_a_sheet_that_begins_and_ends_does_not_shift_the_rest():
    """One sheet more on a short stretch: the phase turns once around each of its two ends. Between them the drift has to jump,
    and nowhere else. A spanning tree carried the jump far into the block."""
    noise, n = np.random.default_rng(3), (4, 24, 40)
    y, x = np.meshgrid(np.arange(n[1]) - 11.5, np.arange(n[2]) - 0.5, indexing="ij")
    turn = np.arctan2(y, x - 14) - np.arctan2(y, x - 25)
    phasor = np.exp(1j * (turn + 0.9 * noise.normal(size=n)))
    weight = np.full(n, 0.2) * noise.uniform(0.5, 1.5, n)
    out = align.unwrap(phasor, weight)
    assert np.allclose(np.exp(1j * TAU * out), phasor)  # still the phase that was measured
    far = np.hypot(y, np.maximum(np.abs(x - 19.5) - 5.5, 0)) > 4
    expected = np.angle(np.exp(1j * turn)) / TAU
    off = np.abs(out - expected)[:, far]
    assert np.mean(off > 0.5) < 0.03


def test_empty_lock_in_changes_nothing():
    zero = torch.zeros((8, 32, 32)).half()
    drift, _ = align.measure(zero, zero, torch.ones((8, 32, 32), dtype=torch.bool), (8.0, 4.0, 4.0))
    assert not drift.any()


class Ct:
    """CT tiles of 2-voxel cells: bright sheets at whole numbers of the true count"""

    def __init__(self, count, inside):
        self.origins = np.array([(0, y, x) for y in range(0, SIZE, SIDE) for x in range(0, SIZE, SIDE)])
        self.count, self.inside = count, inside

    def __getitem__(self, i):
        z, y, x = np.meshgrid(*[o + (np.arange(SIDE // 2) + 0.5) * 2 - 0.5 for o in self.origins[i]], indexing="ij")
        ct = 120 + 80 * np.cos(TAU * self.count(z, y, x))
        return np.where(self.inside(z, y, x), ct, 0).astype(np.uint8)


@pytest.mark.parametrize("sense", [1, -1], ids=["CW", "ACW"])
def test_a_field_that_drifts_is_put_back(sense, tmp_path):
    radius = lambda y, x: np.hypot(y - CENTRE, x - CENTRE)
    count = lambda z, y, x: radius(y, x) / PITCH - sense * np.arctan2(y - CENTRE, x - CENTRE) / TAU
    inside = lambda z, y, x: (radius(y, x) > 60) & (radius(y, x) < 260)
    umbilicus = Umbilicus([[0, CENTRE, CENTRE], [300, CENTRE, CENTRE]])
    s = Settings(cell=(16, 8, 8))
    grid = Grid([0, 0, 0], [SIDE, SIZE, SIZE], s.cell, umbilicus, sense)
    n = tuple(int(v) for v in grid.n)
    solver = Solver(grid, torch.zeros((3, *n)), torch.zeros((3, *n), dtype=torch.int8), torch.ones(n, dtype=torch.bool), s, "cpu")
    z, y, x = np.meshgrid(*grid.axis, indexing="ij")
    solver.W.copy_(torch.from_numpy(count(z, y, x) - drift_of(radius(y, x))))
    solver.mask.copy_(torch.from_numpy(inside(z, y, x) & (z < SIDE)))
    save(tmp_path / "f.npz", solver, lock_in(solver, Ct(count, inside), [(16.0, 32.0), (48.0, 32.0)], "cpu"), s)
    r = np.random.default_rng(1)
    radii, theta = r.uniform(80, 240, 20000), r.uniform(-np.pi, np.pi, 20000)
    x = np.c_[r.uniform(20, 170, 20000), CENTRE + radii * np.sin(theta), CENTRE + radii * np.cos(theta)]
    off = {}
    for aligned in (False, True):
        d = Field(tmp_path / "f.npz", device="cpu", aligned=aligned)(x) - count(*x.T)
        off[aligned] = np.abs(d - np.round(np.median(d)))
    assert np.quantile(off[False], 0.95) > 0.3  # the made-up drift is there
    assert np.quantile(off[True], 0.95) < 0.2 and np.median(off[True]) < 0.05
