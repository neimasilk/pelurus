"""Sheets are followed along W = k, also where they fold back or run almost straight away from the axis."""
import numpy as np
import pytest
import torch
from scipy.spatial import cKDTree

from pelurus.contours import TAU, evenly, fill, first_angle, follow, lines
from pelurus.surfaces import radii
from pelurus.umbilicus import Umbilicus


class Made:
    """A field given by a formula: sheets 12 voxels apart, with a fold in one place and papyrus up to `edge(theta)`"""

    device = torch.device("cpu")

    def __init__(self, sense, fold=0.0, edge=lambda theta: 330 + 0 * theta, gap=None, core=40):
        self.sense, self.fold, self.edge, self.gap, self.core = sense, fold, edge, gap, core
        self.lo, self.n, self.h = np.array([0.0, 0, 0]), np.array([8, 200, 210]), np.array([8, 4, 4])
        self.umbilicus = Umbilicus(np.array([[0, 398.3, 421.7], [64, 401.3, 415.7]]))
        self.z_range = 0.0, 64.0

    def total(self, points):
        """T = W + sense * theta / 2 pi: distance from the axis in windings, bent back and forth on the right hand side"""
        c = self.umbilicus(points[:, 0])
        y, x = points[:, 1] - c[:, 0], points[:, 2] - c[:, 1]
        bump = np.exp(-(((x - 190) / 40) ** 2) - (y / 60) ** 2)
        return (np.hypot(y, x) + self.fold * bump * np.sin((x - 190) / 9)) / 12

    def __call__(self, points):
        points = np.asarray(points, float)
        theta = self.umbilicus.angle(points)
        c = self.umbilicus(points[:, 0])
        r = np.hypot(points[:, 1] - c[:, 0], points[:, 2] - c[:, 1])
        there = (r > self.core) & (r < self.edge(theta))
        if self.gap:
            there &= ~((np.abs(points[:, 1] - self.gap[0]) < self.gap[2]) & (np.abs(points[:, 2] - self.gap[1]) < self.gap[2]))
        return np.where(there, self.total(points) - self.sense * theta / TAU, np.nan)


class Stepped(Made):
    """Sheets 40 voxels apart that run almost straight outwards for 100 voxels, at an angle that changes from slice to slice"""

    def __init__(self, sense, turns=0.0015):
        super().__init__(sense)
        self.turns, self.n, self.z_range = turns, np.array([40, 200, 210]), (0.0, 320.0)

    def total(self, points):
        c = self.umbilicus(points[:, 0])
        y, x = points[:, 1] - c[:, 0], points[:, 2] - c[:, 1]
        angle = np.arctan2(y, x) - 1.0 - self.turns * points[:, 0]
        angle -= TAU * np.round(angle / TAU)
        return (np.hypot(y, x) - 50 * (1 + np.cos(angle)) / (1 + np.exp(-angle / 0.05))) / 40


class Finger(Made):
    """Every sheet runs outwards by `height` voxels in one narrow place and back again, but not in the slices of `gone`"""

    def __init__(self, sense, height=120.0, gone=(40, 56)):
        super().__init__(sense, core=60)
        self.height, self.gone = height, gone
        self.n, self.z_range = np.array([20, 200, 210]), (0.0, 160.0)

    def total(self, points):
        c = self.umbilicus(points[:, 0])
        y, x = points[:, 1] - c[:, 0], points[:, 2] - c[:, 1]
        angle = np.arctan2(y, x) - 1.0
        angle -= TAU * np.round(angle / TAU)
        there = (points[:, 0] < self.gone[0]) | (points[:, 0] >= self.gone[1])
        return (np.hypot(y, x) - self.height * there * np.exp(-((angle * 5) ** 2))) / 12


def on_branch(theta, begin):
    return begin + np.mod(theta - begin, TAU)


@pytest.mark.parametrize("sense", [1, -1])
@pytest.mark.parametrize("fold", [0.0, 14.0])
def test_every_node_lies_on_its_sheet(sense, fold):
    field, z = Made(sense, fold), np.arange(8, 56, 8.0)
    begin = first_angle(field)
    sheets = follow(field, z)
    assert len(sheets) >= 24
    for k, nodes in sheets.items():
        ok = np.isfinite(nodes[..., 0])
        points = np.c_[np.broadcast_to(z[:, None], ok.shape)[ok], nodes[ok]]
        theta = on_branch(field.umbilicus.angle(points), begin)
        near_cut = np.minimum(theta - begin, begin + TAU - theta) < 0.02
        off = field.total(points) - sense * theta / TAU - k
        on_papyrus = np.isfinite(field(points)) & ~near_cut
        assert np.abs(off[on_papyrus]).max(initial=0) < 0.06, k
        assert np.abs(off[~near_cut]).max(initial=0) < 0.5, k
        if ok.mean() < 0.5:  # the innermost and the outermost windings
            continue
        steps = np.linalg.norm(np.diff(nodes, axis=1), axis=2)
        assert np.nanmax(steps) < 8 and 2.5 < np.nanmedian(steps) <= 4.2
        apart = np.linalg.norm(np.diff(nodes, axis=0), axis=2)
        assert np.nanquantile(apart, 0.9) < 6, "columns must stay in place from slice to slice"


@pytest.mark.parametrize("sense", [1, -1])
def test_columns_stay_on_the_papyrus_when_a_steep_run_moves(sense):
    """No piece of papyrus may be stretched, along the sheet or from slice to slice, and none pressed into a few voxels"""
    field, z = Stepped(sense), np.arange(8, 312, 4.0)
    along, down = [], []
    for nodes in follow(field, z).values():
        if np.isfinite(nodes[..., 0]).mean() > 0.5:
            nodes = evenly(nodes, np.isfinite(nodes).all(2), 4.0)
            a, d = (np.linalg.norm(np.diff(nodes, axis=axis), axis=2) for axis in (1, 0))
            along, down = along + [a[np.isfinite(a)]], down + [np.hypot(d[np.isfinite(d)], 4)]
    along, down = np.concatenate(along), np.concatenate(down)
    assert len(along) > 50000
    assert np.mean(along > 8) < 1e-3 and np.mean(along < 1.3) < 1e-3 and np.mean(down > 12) < 1e-3


def test_columns_are_added_where_a_sheet_grows():
    """A narrow fold goes and comes back: its columns have moved together, and have to be spread over it again. With new ones no
    two neighbours are further apart than one and a half steps, and the old ones stay where they were"""
    field, z = Finger(-1), np.arange(24, 72, 4.0)
    few, many = follow(field, z), follow(field, z, add=True)
    widest = lambda nodes, i: np.nanmax(np.linalg.norm(np.diff(nodes[i], axis=0), axis=1), initial=0)
    assert few.keys() == many.keys() and len(few) > 20
    assert max(widest(nodes, i) for nodes in few.values() for i in range(1, len(z))) > 7, "the field has to be one that needs them"
    assert max(widest(nodes, i) for nodes in many.values() for i in range(1, len(z))) < 6.01
    assert sum(nodes.shape[1] for nodes in many.values()) > sum(nodes.shape[1] for nodes in few.values())
    for k, nodes in few.items():
        before = nodes[1][np.isfinite(nodes[1, :, 0])]
        assert cKDTree(many[k][1][np.isfinite(many[k][1, :, 0])]).query(before)[0].max(initial=0) < 1e-3, k


def test_a_fold_is_covered():
    """In the fold the ray sees a sheet once, or not at all; the line goes through all of it"""
    field, z = Made(-1, 14.0), np.array([32.0])
    sheets = follow(field, z)
    R, k0, theta, c = radii(field, z)
    x = np.arange(150.0, 230.0) + c[0, 1]
    t = field.total(np.c_[np.full(len(x), 32.0), np.full(len(x), c[0, 0]), x])
    assert (np.diff(t) < 0).any(), "the made field must fold back"
    longer = 0
    for k, nodes in sheets.items():
        if k - k0 not in range(len(R)):
            continue
        r = R[k - k0, 0]
        ok = np.isfinite(r)
        ray = np.c_[c[0, 0] + np.sin(theta[ok]) * r[ok], c[0, 1] + np.cos(theta[ok]) * r[ok]]
        line = nodes[0][np.isfinite(nodes[0, :, 0])]
        if len(ray) and len(line):
            far = np.sqrt(((line[:, None] - ray[None]) ** 2).sum(-1).min(1)) > 4
            longer += int(far.sum())
    assert longer > 20  # how many nodes the ray misses depends a little on the platform: 42 on x86, 55 on Apple silicon


@pytest.mark.parametrize("sense", [1, -1])
def test_outer_windings_that_end_early_are_kept_whole(sense):
    """The papyrus ends at 330 voxels on one side and at 200 on the other: the outermost windings exist on one side only"""
    field = Made(sense, edge=lambda theta: 265 + 65 * np.cos(theta - 2.0))
    found, close = lines(field, 32.0, -np.pi)
    c = field.umbilicus(np.array([32.0]))[0]
    for k in range(max(found) - 14, max(found) - 3):
        py, px, _ = found[k]
        theta = np.linspace(-np.pi, np.pi, 4000)[1:-1]
        r = 12 * (k + sense * theta / TAU)
        expected = np.sum((r < 265 + 65 * np.cos(theta - 2.0)) * r) * TAU / 4000
        inside = np.hypot(py - c[0], px - c[1]) < 265 + 65 * np.cos(np.arctan2(py - c[0], px - c[1]) - 2.0)
        s = np.hypot(np.diff(py), np.diff(px))
        assert np.sum(s[inside[1:]]) == pytest.approx(expected, rel=0.06, abs=12), k


def test_gaps_are_crossed_but_left_empty():
    field = Made(-1, gap=(400, 600, 30))
    sheets = follow(field, np.array([32.0]))
    k = min(sheets, key=lambda k: np.nanmin(np.hypot(sheets[k][0, :, 0] - 400, sheets[k][0, :, 1] - 600)))
    nodes = sheets[k][0]
    ok = np.isfinite(nodes[:, 0])
    assert not (np.abs(nodes[ok] - [400, 600]).max(1) < 20).any()
    assert ok[:50].any() and ok[-50:].any() and not ok.all()


def test_the_line_runs_on_through_a_gap():
    """With gaps=True the points in a gap are there as well, marked as without papyrus. In a gap as wide as the ones that are
    closed in patches they stay on their winding"""
    field, z = Made(-1, gap=(400, 600, 15)), np.array([32.0])
    sheets, whole, found = follow(field, z), follow(field, z, gaps=True), 0
    assert sheets.keys() == whole.keys()
    for k, (nodes, there) in whole.items():
        assert (there == np.isfinite(sheets[k][..., 0])).all()
        hole = ~there[0] & (np.abs(nodes[0] - [400, 600]).max(1) < 15)
        points = np.c_[np.full(hole.sum(), 32.0), nodes[0, hole]]
        theta = on_branch(field.umbilicus.angle(points), first_angle(field))
        assert (np.abs(field.total(points) + theta / TAU - k) < 1 / 3).all(), k
        found += int(hole.sum())
    assert found > 5


@pytest.mark.parametrize("sense", [1, -1])
def test_no_nodes_along_the_edge_of_the_block_or_round_the_axis(sense):
    """Papyrus from the axis to beyond the block: the lines turn round at the edge, and what they follow there is no sheet"""
    field = Made(sense, edge=lambda theta: 900 + 0 * theta, core=0)
    for k, nodes in follow(field, np.array([32.0]), 8.0).items():
        points = np.c_[np.full(len(nodes[0]), 32.0), nodes[0]][np.isfinite(nodes[0, :, 0])]
        theta = on_branch(field.umbilicus.angle(points), first_angle(field))
        near_cut = np.minimum(theta - first_angle(field), first_angle(field) + TAU - theta) < 0.05
        assert (np.abs(field.total(points) - sense * theta / TAU - k)[~near_cut] < 0.5).all(), k


def test_fill_keeps_what_is_known():
    v = torch.arange(35.0).view(5, 7).repeat(4, 4)
    w = v.clone()
    w[3:9, 5:12] = float("nan")
    out, known = fill(w)
    assert torch.equal(out[known], v[known]) and torch.isfinite(out).all() and not known[4, 6]
