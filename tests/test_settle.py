"""Nodes that lie beside their sheet are moved onto its middle, and stay on the same winding."""
import numpy as np
import pytest

from pelurus.settle import settle
from pelurus.umbilicus import Umbilicus

TAU, PITCH, CENTRE = 2 * np.pi, 40.0, 240.0


class Loose:
    """A scroll with 40 voxels from sheet to sheet. The sheets do not lie where the count W = r / 40 - sense * theta / 2 pi is
    whole, but up to 9 voxels beside it. W is known on the papyrus only."""

    def __init__(self, sense):
        self.sense, self.umbilicus = sense, Umbilicus(np.array([[0, CENTRE, CENTRE], [96, CENTRE, CENTRE]]))

    def beside(self, z, theta):
        return 9 * np.sin(2 * theta + z / 60)

    def polar(self, points):
        y, x = points[:, 1] - CENTRE, points[:, 2] - CENTRE
        return np.hypot(y, x), np.arctan2(y, x)

    def off(self, points):
        """distance from the middle of the nearest sheet, and the number of that sheet"""
        r, theta = self.polar(points)
        t = (r - self.beside(points[:, 0], theta)) / PITCH - self.sense * theta / TAU
        return (t - np.round(t)) * PITCH, np.round(t)

    def __call__(self, points):
        points = np.asarray(points, float)
        r, theta = self.polar(points)
        return np.where((np.abs(self.off(points)[0]) < 7) & (r > 50), r / PITCH - self.sense * theta / TAU, np.nan)

    def read(self, lo, hi):
        """The scan: papyrus about 8 voxels thick, brightest in the middle, in noise"""
        axes = [np.arange(a, b) for a, b in zip(lo, hi)]
        points = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3).astype(float)
        grey = 30 + 130 * np.exp(-((self.off(points)[0] / 4) ** 2)) + np.random.default_rng(0).normal(0, 12, len(points))
        return grey.clip(0, 255).astype(np.uint8).reshape([len(a) for a in axes])


@pytest.mark.parametrize("sense, begin", [(1, 0.0), (-1, -np.pi), (1, -np.pi)])  # the first two as `follow` begins a winding
def test_nodes_move_onto_their_sheet(sense, begin):
    field, z, sheets = Loose(sense), np.arange(8, 88, 4.0), {}
    for k in (2, 3, 4):
        theta = np.arange(begin + 0.01, begin + TAU - 0.01, 4 / (PITCH * k))
        r = PITCH * (k + sense * theta / TAU)
        x, y = CENTRE + r * np.cos(theta), CENTRE + r * np.sin(theta)
        sheets[k] = np.stack([np.broadcast_to(v, (len(z), len(theta))) for v in (x, y, z[:, None])], -1).astype(np.float32)
        sheets[k][5:9, 30:36, : 2 if k == 3 else 3] = np.nan  # `surfaces` leaves z in the nodes without papyrus
    before = {k: v.copy() for k, v in sheets.items()}
    moved = settle(sheets, field, field, 4.0, thick=40, say=lambda *a, **b: None)
    for k, xyz in sheets.items():
        there = np.isfinite(xyz).all(2)
        assert (there == np.isfinite(before[k]).all(2)).all() and (np.isfinite(moved[k]) <= there).all()
        inner = there.copy()
        inner[:, :6] = inner[:, -6:] = False  # at the cut the sheet of the next turn is not among these nodes
        start, end = (field.off(v[inner][:, ::-1].astype(float)) for v in (before[k], xyz))
        assert np.quantile(np.abs(start[0]), 0.9) > 7, "the test must begin with nodes that are off"
        assert np.quantile(np.abs(end[0]), 0.95) < 2, k
        past = (begin == 0) & (before[k][..., 1] < CENTRE)  # beyond theta = pi the count on a point's own branch is one higher
        assert (end[1] == k + past[inner]).mean() > 0.99
        assert np.nanmax(np.abs(moved[k])) < 14
