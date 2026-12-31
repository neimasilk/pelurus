"""The air that a masked scan holds around the roll must not hold the count at its rim."""
import json

import numpy as np
import pytest

from pelurus.air import Air, around, closed
from pelurus.field import Field, save
from pelurus.solve import Settings, solve
from pelurus.tiles import CtTiles, Readings
from pelurus.umbilicus import Umbilicus

TAU, PITCH, SIDE, SIZE, CENTRE, INNER, OUTER, EDGE = 2 * np.pi, 13.0, 192, 576, 288.0, 50, 260, 120


def test_what_counts_as_air():
    grey = np.zeros((40, 70, 70), np.uint8)
    grey[:, 5:65, 5:65] = 50  # the hull of the mask, full of air
    grey[:, 15:55, 15:55] = 110  # the roll
    grey[:, 20:25, 15:50] = 50  # a gap of 40 voxels between two sheets that opens to the side
    grey[10:30, 32:48, 25:41] = 50  # a hollow inside
    air, level = around(grey)
    assert 50 <= level < 110
    assert air[20, 8:14, 10:60].all() and air[20, 57:64, 10:60].all()
    assert not air[:, 20:25, 20:50].any()
    assert not air[10:30, 32:48, 25:41].any()
    assert not air[grey == 110].any()


def test_closing_in_slabs():
    m = np.random.default_rng(0).uniform(size=(50, 30, 30)) > 0.99
    whole = closed(m, 4, slab=1000)
    assert whole.sum() > m.sum()
    assert (closed(m, 4, slab=7) == whole).all()


def count(y, x):
    return np.hypot(y - CENTRE, x - CENTRE) / PITCH - np.arctan2(y - CENTRE, x - CENTRE) / TAU


@pytest.fixture(scope="module")
def cut_off(tmp_path_factory):
    """A made-up scroll whose sheets end one after the other at a straight rim; beyond it the hull holds air with a flat phase"""
    out, r = tmp_path_factory.mktemp("cut"), np.random.default_rng(0)
    (out / "phase").mkdir()
    (out / "ct").mkdir()
    for z in (0, 48):
        origins, phases = [], []
        for y in range(0, SIZE - SIDE + 1, 96):
            for x in range(0, SIZE - SIDE + 1, 96):
                if (y, x) == (192, 192):
                    continue
                axes = lambda h: np.meshgrid(*[o + (np.arange(SIDE // s) + 0.5) * s - 0.5 for o, s in zip((z, y, x), h)], indexing="ij")
                Z, Y, X = axes((8, 4, 4))
                radius, theta = np.hypot(Y - CENTRE, X - CENTRE), np.arctan2(Y - CENTRE, X - CENTRE)
                W = count(Y, X) + np.round((theta - np.arctan2(y + 96 - CENTRE, x + 96 - CENTRE)) / TAU)
                W = np.where(Y > CENTRE + EDGE, r.uniform(-5, 5), r.choice([-1, 1]) * W) + r.normal(0, 0.01, W.shape)
                W[(radius < INNER) | (radius > OUTER)] = np.nan
                if np.isfinite(W).mean() < 0.3:
                    continue
                origins.append((z, y, x))
                phases.append(W.astype(np.float16))
                Z, Y, X = axes((2, 2, 2))
                radius = np.hypot(Y - CENTRE, X - CENTRE)
                ct = np.where(Y > CENTRE + EDGE, 50 + 6 * np.sin(X / 25), 120 + 60 * np.cos(TAU * count(Y, X)) + r.normal(0, 40, Z.shape))
                ct = ct + r.normal(0, 3, Z.shape)
                np.save(out / "ct" / f"{z}_{y}_{x}.npy", np.where((radius < INNER) | (radius > OUTER), 0, ct.clip(1, 255)).astype(np.uint8))
        np.savez(out / "phase" / f"{z}_0.npz", origins=np.array(origins, np.int32), phase=np.stack(phases))
    json.dump(dict(side=SIDE), open(out / "reading.json", "w"))
    json.dump(dict(control_points=[dict(z=0, y=CENTRE, x=CENTRE), dict(z=300, y=CENTRE, x=CENTRE)]), open(out / "umbilicus.json", "w"))
    return out


def right_beside_the_rim(out, keep_air):
    umbilicus, s = Umbilicus(out / "umbilicus.json"), Settings(iterations=80, cell=(16, 8, 8), keep_air=keep_air)
    solver, locked = solve(Readings(out, umbilicus), CtTiles(out), umbilicus, 1, s, device="cpu")
    save(out / "field.npz", solver, locked, s)
    r = np.random.default_rng(1)
    rim = np.c_[r.uniform(20, 220, 20000), CENTRE + r.uniform(EDGE - 40, EDGE - 5, 20000), CENTRE + r.uniform(-150, 150, 20000)]
    far = np.c_[r.uniform(20, 220, 20000), CENTRE - r.uniform(60, 200, 20000), CENTRE + r.uniform(-100, 100, 20000)]
    f = Field(out / "field.npz", umbilicus, "cpu")
    a, b = [f(p) - count(*p.T[1:]) for p in (rim, far)]
    whole = np.round(np.nanmedian(b))  # the whole field has one free integer
    return float((np.abs(a - whole) < 0.5).mean())


def test_the_count_beside_the_air(cut_off):
    assert Air(CtTiles(cut_off)).share > 0.05
    without, kept = right_beside_the_rim(cut_off, False), right_beside_the_rim(cut_off, True)
    print(f"right beside the rim: {100 * without:.1f} % without the air, {100 * kept:.1f} % with it")
    assert without > 0.95
    assert without > kept + 0.02
