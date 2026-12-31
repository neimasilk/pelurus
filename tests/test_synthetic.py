"""A made-up scroll whose winding count is known, solved in both senses: one to three minutes on a processor."""
import json

import numpy as np
import pytest
import torch

from pelurus.field import Field, MergedField, save
from pelurus.lockin import lock_in, part_size
from pelurus.rays import crossings, normal_rays, write_store
from pelurus.solve import Grid, Settings, Solver, solve
from pelurus.surfaces import radii
from pelurus.tiles import CtTiles, Readings
from pelurus.umbilicus import Umbilicus

TAU, PITCH, SIDE, SIZE, CENTRE, INNER, OUTER = 2 * np.pi, 13.0, 192, 576, 288.0, 50, 260


def count(z, y, x, sense):
    """W: the radius of winding W at the angle theta is PITCH * (W + sense * theta / 2 pi), gently deformed"""
    theta, r = np.arctan2(y - CENTRE, x - CENTRE), np.hypot(y - CENTRE, x - CENTRE)
    return r * (1 + 0.04 * np.cos(2 * theta + z / 90.0)) / PITCH - sense * theta / TAU


@pytest.fixture(scope="module", params=[1, -1], ids=["CW", "ACW"])
def block(request, tmp_path_factory):
    """Tiles with random phase offsets and signs; one tile in five misses every fourth sheet"""
    sense, out, r = request.param, tmp_path_factory.mktemp("block"), np.random.default_rng(0)
    (out / "phase").mkdir()
    (out / "ct").mkdir()
    for z in (0, 48):
        origins, phases = [], []
        for y in range(0, SIZE - SIDE + 1, 96):
            for x in range(0, SIZE - SIDE + 1, 96):
                axes = lambda h: np.meshgrid(*[o + (np.arange(SIDE // s) + 0.5) * s - 0.5 for o, s in zip((z, y, x), h)], indexing="ij")
                Z, Y, X = axes((8, 4, 4))
                radius = np.hypot(Y - CENTRE, X - CENTRE)
                theta = np.arctan2(Y - CENTRE, X - CENTRE)
                middle = np.arctan2(y + 96 - CENTRE, x + 96 - CENTRE) if (y, x) != (192, 192) else 0.0
                W = count(Z, Y, X, sense) - sense * np.round((theta - middle) / TAU) * -1.0  # one branch inside a tile
                if r.uniform() < 0.2:
                    W = W * 0.75
                W = r.choice([-1, 1]) * W + r.uniform(-5, 5)
                W[(radius < INNER) | (radius > OUTER)] = np.nan
                if np.isfinite(W).mean() < 0.3 or (y, x) == (192, 192):
                    continue
                origins.append((z, y, x))
                phases.append(W.astype(np.float16))
                Z, Y, X = axes((2, 2, 2))
                ct = 120 + 80 * np.cos(TAU * count(Z, Y, X, sense)) + r.normal(0, 20, Z.shape)
                radius = np.hypot(Y - CENTRE, X - CENTRE)
                np.save(out / "ct" / f"{z}_{y}_{x}.npy", np.where((radius < INNER) | (radius > OUTER), 0, ct.clip(1, 255)).astype(np.uint8))
        np.savez(out / "phase" / f"{z}_0.npz", origins=np.array(origins, np.int32), phase=np.stack(phases))
    json.dump(dict(side=SIDE), open(out / "reading.json", "w"))
    json.dump(dict(control_points=[dict(z=0, y=CENTRE, x=CENTRE), dict(z=300, y=CENTRE, x=CENTRE)]), open(out / "umbilicus.json", "w"))
    umbilicus, s = Umbilicus(out / "umbilicus.json"), Settings(iterations=80, cell=(16, 8, 8))
    solver, locked = solve(Readings(out, umbilicus), CtTiles(out), umbilicus, sense, s, device="cpu")
    save(out / "field.npz", solver, locked, s)
    return out, umbilicus, sense


def points(n=20000, seed=1):
    r = np.random.default_rng(seed)
    z, radius, theta = r.uniform(20, 220, n), r.uniform(80, 240, n), r.uniform(-np.pi, np.pi, n)
    return np.c_[z, CENTRE + radius * np.sin(theta), CENTRE + radius * np.cos(theta)]


def test_counts_are_right(block):
    out, umbilicus, sense = block
    f, x = Field(out / "field.npz", umbilicus, "cpu"), points()
    W = f(x)
    ok = np.isfinite(W)
    d = (W - count(*x.T, sense))[ok]
    d -= np.round(np.median(d))  # the whole field has one free integer
    assert ok.mean() > 0.9
    assert (np.abs(d) < 0.5).mean() > 0.97
    assert np.median(np.abs(d)) < 0.1  # integers lie on the bright ridges


def test_surfaces_and_rays(block):
    out, umbilicus, sense = block
    f = Field(out / "field.npz", umbilicus, "cpu")
    R, k0, theta, c = radii(f, np.array([100.0, 132.0]), 360)
    with np.errstate(invalid="ignore"):
        assert np.nanmin(np.diff(R, axis=0)) >= 0
    origins, steps, t, levels, start, offsets = normal_rays(f, np.array([100.0, 132.0]), core=70, every=4, length=128)
    assert len(origins) > 50
    inside = np.ones(len(t), bool)
    inside[offsets[1:-1]] = False
    assert (np.diff(levels)[inside[1:]] == 1).mean() > 0.98
    write_store(out / "store", origins, steps, t, levels, start, offsets)
    assert (out / "store" / "manifest.json").exists()


def test_pieces_merge(block):
    out, umbilicus, sense = block
    q = dict(np.load(out / "field.npz"))
    q["winding"] = q["winding"] + 3 * 256
    np.savez(out / "moved.npz", **q)
    q["lo"] = q["lo"]
    whole, x = Field(out / "field.npz", umbilicus, "cpu"), points(3000)
    merged = MergedField([out / "field.npz", out / "moved.npz"], umbilicus, "cpu", samples=20000)
    assert merged.shift[1] == -3
    a, b = whole(x), merged(x)
    ok = np.isfinite(a) & np.isfinite(b)
    assert np.abs(a - b)[ok].max() < 0.02


def test_crossings():
    t = np.arange(100.0)
    at, level = crossings(t, 0.1 * t + 0.05)
    assert level.tolist() == list(range(1, 10))
    assert np.allclose(at, (np.arange(1, 10) - 0.05) / 0.1, atol=0.1)


def test_lock_in_in_parts(block):
    """A wide scroll is demodulated in parts: they give what the whole block gives at once"""
    out, umbilicus, sense = block
    ct, s = CtTiles(out), Settings(cell=(16, 8, 8))
    grid = Grid(ct.origins.min(0), (ct.origins + SIDE).max(0), s.cell, umbilicus, sense)
    n = tuple(int(v) for v in grid.n)
    solver = Solver(grid, torch.zeros((3, *n)), torch.zeros((3, *n), dtype=torch.int8), torch.ones(n, dtype=torch.bool), s, "cpu")
    solver.W.copy_(torch.from_numpy(count(*np.meshgrid(*grid.axis, indexing="ij"), sense)))
    solver.mask[:-1, :-1, :-1] = True
    whole, parts = [lock_in(solver, ct, [(16.0, 32.0), (48.0, 32.0)], "cpu", *p) for p in ((n[0], n[1]), (5, 20))]
    assert float(whole[1][2].float().mean()) > 0.3
    for a, b in zip(whole, parts):
        for v, w in zip(a, b):
            assert (v is None and w is None) or float((v.float() - w.float()).abs().max()) < 2e-3


def test_part_size():
    n, margin = [210, 1400, 1440], [18, 36, 36]
    for cells in (3e7, 6e7, 1e8, 1e10):
        layers, rows = part_size(n, margin, cells)
        assert (layers + 2 * margin[0]) * min(n[1], rows + 2 * margin[1]) * n[2] <= max(cells, 37 * (175 + 72) * 1440)
    assert part_size(n, margin, 1e10) == (64, 1400)
