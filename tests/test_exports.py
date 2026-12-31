"""What is written from a solved field, checked on an exact spiral. Nothing is solved here, so these tests are quick."""
import json
import re
from types import SimpleNamespace

import numpy as np
import pytest
import tifffile
import torch

from pelurus.cli import compare
from pelurus.field import Field, open_field, save
from pelurus.fit_inputs import anchor, close_gaps, write_inputs
from pelurus.rays import normal_rays, sure_parts
from pelurus.solve import Grid, Settings
from pelurus.surfaces import number_shift, radii, turns, write_windings
from pelurus.umbilicus import Umbilicus

TAU, CENTRE, PITCH, SCAN = 2 * np.pi, 160.0, 8.0, "scans/20250101000000-9um-masked.zarr"
AXIS = [(0, CENTRE, CENTRE), (1000, CENTRE, CENTRE)]


def count(points, sense, pitch):
    """W at points (z, y, x) of the spiral that villa's fitter starts from: along a sheet the radius is pitch * (W + turn), and
    turn, a part of 2 pi, is theta on a CW scroll and pi - theta on an ACW one, with theta in -pi..pi"""
    y, x = points[:, 1] - CENTRE, points[:, 2] - CENTRE
    return np.hypot(y, x) / pitch - sense * np.arctan2(y, x) / TAU - (0 if sense > 0 else 0.5)


def write_field(path, sense, z=(0, 128), pitch=PITCH, add=0, outer=150, level=0, W=None, crack=None, low=0):
    """An exact spiral from the radius 30 to `outer`, written by the package's own save(). `crack`: y from .. to without papyrus on
    the side of large x. `low`: the y at which the first cells begin"""
    grid = Grid((z[0], low, 0), (z[1], 320, 320), (8, 4, 4), Umbilicus(AXIS), sense)
    points = np.stack(np.meshgrid(*grid.axis, indexing="ij"), -1).reshape(-1, 3)
    radius = np.hypot(points[:, 1] - CENTRE, points[:, 2] - CENTRE)
    papyrus = (radius > 30) & (radius < outer) & (points[:, 0] < z[1])
    if crack:
        papyrus &= (points[:, 1] < crack[0]) | (points[:, 1] > crack[1]) | (points[:, 2] < CENTRE)
    mask = torch.from_numpy(papyrus.reshape(grid.n))
    W = torch.from_numpy((count(points, sense, pitch) + add).reshape(grid.n)).float() if W is None else W
    one = torch.ones(W.shape)
    return save(path, SimpleNamespace(grid=grid, mask=mask, W=W), [(one, 0 * one, one)] * 2, Settings(), SCAN, level)


def places(z0, z1, n=5000):
    r = np.random.default_rng(1)
    theta, radius = r.uniform(-np.pi, np.pi, n), r.uniform(40, 140, n)
    return np.c_[r.uniform(z0, z1, n), CENTRE + radius * np.sin(theta), CENTRE + radius * np.cos(theta)]


def fitter_number(points, sense):
    """The winding number that villa's fitter gives to points (z, y, x): shifted_radius / dr of get_theta_and_radii in
    spiral-fitting/sample_spiral.py (commit 9adb258d7), after x is mirrored for ACW scrolls as in transforms.py"""
    y, x = points[:, 1] - CENTRE, (points[:, 2] - CENTRE) * sense
    return np.hypot(y, x) / PITCH - np.arctan2(y, x) % TAU / TAU


@pytest.fixture(scope="module", params=[1, -1], ids=["CW", "ACW"])
def spiral(request, tmp_path_factory):
    path = write_field(tmp_path_factory.mktemp("spiral") / "field.npz", request.param)
    return Field(path, device="cpu"), request.param


def test_numbers_are_the_fitters(spiral, tmp_path):
    field, sense = spiral
    done = write_inputs(field, tmp_path / "inputs", 0, 72, core=40)
    sets = json.load(open(tmp_path / "inputs/abs_winding.json"))["collections"].values()
    points = {i: p for s in sets for i, p in s["points"].items()}
    assert len(points) == sum(len(s["points"]) for s in sets) == done["numbers"] > 20  # no id is used twice
    zyx = np.array([p["p"] for p in points.values()])[:, ::-1]
    assert np.abs(np.array([p["wind_a"] for p in points.values()]) - fitter_number(zyx, sense)).max() < 0.05
    theta = np.degrees(np.arctan2(zyx[:, 1] - CENTRE, sense * (zyx[:, 2] - CENTRE))) % 360
    assert theta.min() >= 20 and theta.max() <= 340
    assert (theta < 180).any() and (theta > 180).any()
    # what villa's validate_spiral_supervision and a reader of the folder need
    shell = np.stack([tifffile.imread(tmp_path / f"inputs/outer_shell/{k}.tif") for k in "xyz"], -1)
    assert (np.diff(shell[:, 0, 2]) == 4).all() and (shell[..., 2].min(), shell[..., 2].max()) == tuple(done["z"])
    assert np.abs(np.hypot(shell[..., 0] - CENTRE, shell[..., 1] - CENTRE) - 170).max() < 8  # papyrus up to 150, 20 more; two cells
    manifest = json.load(open(tmp_path / "inputs/winding_inference/manifest.json"))
    assert manifest["shards"][0]["num_retained_rays"] == done["rays"] > 20
    assert (manifest["source"]["volume"], done["volume"], done["level"]) == (SCAN, SCAN, 0)
    with pytest.raises(FileExistsError):
        write_inputs(field, tmp_path / "inputs", 0, 72, core=40)
    with pytest.raises(ValueError, match="covers z 0-128"):
        write_inputs(field, tmp_path / "other", 500, 600, core=40)


def test_numbers_below_one_are_left_out(spiral, tmp_path):
    """villa's fitter refuses a whole fit for one of them"""
    said = []
    done = write_inputs(spiral[0], tmp_path / "inputs", 0, 72, core=40, shift=-8, say=lambda text, **k: said.append(text))
    sets = json.load(open(tmp_path / "inputs/abs_winding.json"))["collections"].values()
    numbers = [p["wind_a"] for s in sets for p in s["points"].values()]
    assert min(numbers) == 1 and len(numbers) == done["numbers"] and sum("are below 1 and left out" in text for text in said) == 1


def test_a_number_lies_on_what_the_fitter_keeps():
    """A patch in two parts, the larger one with a hole in its middle and with a thin tongue"""
    valid = np.zeros((64, 96), bool)
    valid[4:60, 2:30] = valid[4:60, 34:94] = valid[30:32, 30:34] = True
    valid[16:48, 44:84] = False
    everywhere = np.ones(valid.shape, bool)
    i, j = anchor(valid, everywhere)
    assert j > 34 and valid[i - 1 : i + 2, j - 1 : j + 2].all() and valid[[i - 2, i + 2, i, i], [j, j, j - 2, j + 2]].all()
    allowed = everywhere.copy()
    allowed[:, 40:] = False  # the number may not lie near the cut of the turn
    i, j = anchor(valid, allowed)
    assert 35 < j < 40 and valid[i - 1 : i + 2, j - 1 : j + 2].all()
    allowed[:, 30:] = False
    assert anchor(valid, allowed) is None  # what is left lies on the part that the fitter ignores
    assert anchor(valid[:, 30:34], everywhere[:, 30:34]) is None  # nothing is left of a strip two nodes wide


def test_cracks_in_a_patch_are_closed():
    """A crack one node wide would cost a patch all that lies beyond it, because the fitter keeps one connected part"""
    there = np.ones((64, 96), bool)
    there[:, 40] = there[20] = False  # a crack from end to end, one node wide, and a row without papyrus
    there[40:52, 60:80] = False  # a hole of 12 x 20 nodes
    assert close_gaps(there, 4, 8).sum() == 64 * 96 - 12 * 20
    assert (close_gaps(there, 0, 0) == there).all()
    edge = np.zeros((64, 96), bool)
    edge[8:56, 10:90] = True
    assert (close_gaps(edge, 4, 8) == edge).all()  # the outline stays


def test_rays_are_cut_where_the_number_does_not_go_up_by_one():
    """Two sheets with the same number: up through 7, back down through it between them, up again. The middle one is no sheet"""
    level = np.array([4, 5, 6, 7, 7, 7, 8, 9, 10, 3, 4, 5, 6])
    ray, sure = np.repeat([0, 1], [9, 4]), np.ones(13, bool)
    first, many, inside = sure_parts(ray, sure, level, 4)
    assert first.tolist() == [0, 5, 9] and many.tolist() == [4, 4, 4] and np.flatnonzero(~inside).tolist() == [4]
    sure[1] = False
    first, many, inside = sure_parts(ray, sure, level, 4)
    assert first.tolist() == [5, 9] and inside[:5].sum() == 0


def test_rays_are_cut_where_the_scan_does_not_agree(spiral):
    field, sense = spiral
    whole = normal_rays(field, [60.0], core=40, every=2, say=lambda *a, **k: None)
    coherence = field.coherence
    try:
        field.coherence = coherence.copy()  # no agreement in a ring 88 to 104 voxels from the axis
        y, x = np.meshgrid(field.axis[1] - CENTRE, field.axis[2] - CENTRE, indexing="ij")
        ring = np.abs(np.hypot(y, x) - 96) < 8
        field.coherence[:, ring] = 0
        o, d, t, level, start, offsets = normal_rays(field, [60.0], core=40, every=2, say=lambda *a, **k: None)
    finally:
        field.coherence = coherence
    assert len(o) > len(whole[0]) and offsets[-1] == len(t) == len(level) and np.diff(offsets).min() >= 4
    for a, b, p, q in zip(offsets[:-1], offsets[1:], o, d):
        radius = np.hypot(*(p + t[a:b, None] * q - [60, CENTRE, CENTRE])[:, 1:].T)
        assert (radius < 92).all() or (radius > 100).all()  # no ray crosses the ring
        assert (np.diff(level[a:b]) == 1).all()


def length(number):
    """Length of one turn of the spiral, as the fitter cuts it"""
    theta = np.linspace(0, TAU, 2000)
    r = PITCH * (number + theta / TAU)
    return np.hypot(np.diff(r), r[1:] * np.diff(theta)).sum()


@pytest.mark.parametrize("columns", [None, 720])
def test_surfaces_have_the_right_size(spiral, tmp_path, columns):
    field, sense = spiral
    shift = 0 if columns else None  # estimated once, given once
    assert write_windings(field, tmp_path / "w", 0, 28, core=40, columns=columns, shift=shift) > 10
    for number in (6, 14):
        folder = tmp_path / f"w/w{number:03d}"
        meta = json.load(open(folder / "meta.json"))
        assert (meta["winding"], meta["volume"], meta["level"]) == (number, SCAN, 0)
        assert meta["volume_uuid"] == re.search(r"\d{14}", SCAN)[0]
        xyz = np.stack([tifffile.imread(folder / f"{k}.tif") for k in "xyz"], -1).astype(float)
        assert (xyz[..., 2] > 0).all()
        assert np.abs(fitter_number(xyz.reshape(-1, 3)[:, ::-1], sense) - number).max() < 0.05  # one number on the whole surface
        steps = [np.linalg.norm(np.diff(xyz, axis=k), axis=2) for k in (1, 0)]
        assert np.allclose([s.mean() for s in steps], 1 / np.array(meta["scale"]), rtol=0.01)
        if columns is None:
            assert np.allclose(meta["scale"], 0.25, rtol=1e-3)
            assert np.abs(steps[0] - 4).max() < 0.1
        rows = len(xyz)
        area = (rows - 1) * (xyz.shape[1] - 1) / np.prod(meta["scale"])  # as villa's tools reckon it
        assert abs(area / (4 * (rows - 1)) - length(number)) < 8  # a turn ends up to one step from the cut


class Beside:
    """A scan whose sheets lie 3 voxels outside the lines on which W is whole"""

    def __init__(self, sense, pitch):
        self.sense, self.pitch = sense, pitch

    def off(self, points):
        t = count(points, self.sense, self.pitch) - 3 / self.pitch
        return (t - np.round(t)) * self.pitch

    def read(self, lo, hi):
        points = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3).astype(float)
        return (30 + 130 * np.exp(-((self.off(points) / 3) ** 2))).astype(np.uint8).reshape(np.subtract(hi, lo))


@pytest.mark.parametrize("sense", [1, -1], ids=["CW", "ACW"])
def test_settled_surfaces_keep_their_number(sense, tmp_path):
    """Also where a crack goes through every winding, and on both sides of the place where W is cut"""
    pitch, scan, said = 24.0, Beside(sense, 24.0), []
    field = Field(write_field(tmp_path / "field.npz", sense, pitch=pitch, crack=(CENTRE + 10, CENTRE + 40)), device="cpu")
    for folder, given in (("w", None), ("settled", scan)):
        assert write_windings(field, tmp_path / folder, 0, 64, shift=0, scan=given, say=lambda text, **k: said.append(text)) >= 4
    half = [float(m[1]) for text in said if (m := re.search(r"half of the nodes by up to ([\d.]+) voxels", text))]
    assert len(half) == 1 and abs(half[0] - 3) < 0.3
    for number in (2, 3, 4):
        x, y, z = (tifffile.imread(tmp_path / f"settled/w{number:03d}/{k}.tif").astype(float) for k in "xyz")
        there = z > 0
        assert 0.5 < there.mean() < 0.97  # the crack is there
        points = np.stack([z[there], y[there], x[there]], 1)
        assert np.quantile(np.abs(scan.off(points)), 0.95) < 1
        turn = np.arctan2(y[there] - CENTRE, (x[there] - CENTRE) * sense) % TAU / TAU
        assert np.quantile(np.abs(np.hypot(*(points[:, 1:] - CENTRE).T) / pitch - turn - number - 3 / pitch), 0.95) < 0.06


def test_columns_that_lie_closer(tmp_path):
    """A roll that gets thinner upwards: the columns are 4 voxels apart in the slices where the sheet is longest, and closer in others"""
    grid = Grid((0, 0, 0), (128, 320, 320), (8, 4, 4), Umbilicus(AXIS), 1)
    points = np.stack(np.meshgrid(*grid.axis, indexing="ij"), -1).reshape(-1, 3)
    smaller = 1 - points[:, 0] / 640
    points[:, 1:] = CENTRE + (points[:, 1:] - CENTRE) / smaller[:, None]
    W = torch.from_numpy(count(points, 1, PITCH).reshape(grid.n)).float()
    field = Field(write_field(tmp_path / "field.npz", 1, W=W), device="cpu")
    write_windings(field, tmp_path / "w", 0, 120, shift=0)
    xyz = np.stack([tifffile.imread(tmp_path / f"w/w010/{k}.tif") for k in "xyz"], -1).astype(float)
    scale = json.load(open(tmp_path / "w/w010/meta.json"))["scale"]
    steps = [np.linalg.norm(np.diff(xyz, axis=k), axis=2)[1:-1, 1:-1] for k in (1, 0)]
    assert np.allclose([np.median(s) for s in steps], 1 / np.array(scale), rtol=0.01) and scale[0] > 0.255


def test_shift_for_the_fitters_first_spiral(spiral, tmp_path):
    """Windings 8 voxels apart, numbered from the axis: the start with 16 voxels per winding wants fewer inside"""
    field, sense = spiral
    say = lambda *a, **k: None
    radius, k0, theta, _ = turns(field, [60.0], 720)
    number = np.arange(k0, k0 + len(radius))[:, None]
    r = radius[:, 0]
    turn = (theta if sense > 0 else np.pi - theta) % TAU / TAU
    want = np.nanmedian(np.where(r >= 40, r / 16 - turn - number, np.nan))
    shift = number_shift(field, "start", 40, say)
    assert abs(shift - want) < 0.75 and -8 < shift < -4
    assert number_shift(field, None, 40, say) == 0 and number_shift(field, 5, 40, say) == 5
    for add in (0, 3):  # on the start spiral itself the number must be found exactly
        exact = Field(write_field(tmp_path / f"exact{add}.npz", sense, pitch=16.0, add=add), device="cpu")
        assert number_shift(exact, "start", 40, say) == -add


def test_wide_steps_lose_no_winding(spiral, tmp_path):
    """The same windings whatever the step, but for a sliver at the inner or outer end, and that one is named"""
    names = {}
    for step in (4, 16):
        said = []
        count = write_windings(spiral[0], tmp_path / f"s{step}", 0, 120, step, shift=0, say=lambda text, **k: said.append(text))
        names[step] = {path.name for path in (tmp_path / f"s{step}").iterdir()}
        assert len(names[step]) == count > 14
    lost = [int(name[1:]) for name in names[4] - names[16]]
    assert len(lost) <= 1 and all(f"too small to write: winding {k}" in said for k in lost)


def test_surfaces_reach_the_corners(tmp_path):
    field = Field(write_field(tmp_path / "wide.npz", 1, outer=220), device="cpu")  # the corners of the block lie at 226
    assert np.nanmax(radii(field, [60.0], 720)[0]) > 210


def test_surfaces_in_full_size_voxels(tmp_path):
    field = Field(write_field(tmp_path / "field.npz", 1, level=2), device="cpu")
    read = lambda f: (np.stack([tifffile.imread(f / f"{k}.tif") for k in "xyz"], -1).astype(float), json.load(open(f / "meta.json")))
    for folder, level0 in (("small", False), ("full", True)):
        write_windings(field, tmp_path / folder, 0, 24, shift=0, level0=level0)
    (small, a), (full, b) = (read(tmp_path / folder / "w010") for folder in ("small", "full"))
    there = small[..., 2] > 0
    assert (a["level"], b["level"], b["volume"], b["volume_uuid"]) == (2, 0, a["volume"], a["volume_uuid"])
    assert np.abs(full[there] - ((small[there] + 0.5) * 4 - 0.5)).max() < 1e-2 and (full[~there] == -1).all()
    assert np.allclose(np.array(b["scale"]) * 4, a["scale"]) and np.allclose(b["bbox"][0], full[there].min(0), atol=1e-2)


def test_surfaces_in_another_scan(tmp_path):
    field = Field(write_field(tmp_path / "field.npz", -1, level=2), device="cpu")
    turn, move = np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]]) * 0.4, np.array([700.0, -50, -400])
    file = dict(transformation_matrix=np.c_[turn, move].tolist(), fixed_volume=SCAN.split("/")[1])
    json.dump(file, open(tmp_path / "transform.json", "w"))
    write_windings(field, tmp_path / "w", 0, 24, shift=0, transform=tmp_path / "transform.json")
    meta = json.load(open(tmp_path / "w/w010/meta.json"))
    there = np.stack([tifffile.imread(tmp_path / f"w/w010/{k}.tif") for k in "xyz"], -1).astype(float)
    assert np.allclose(np.linalg.norm(np.diff(there, axis=1), axis=2).mean(), 1 / meta["scale"][0], rtol=0.01)
    base = there.reshape(-1, 3) @ turn.T + move  # the matrix leads from the other scan to level 0 of this one
    here = (base + 0.5) / 4 - 0.5
    assert np.abs(fitter_number(here[:, ::-1], -1) - 10).max() < 0.05
    json.dump(dict(file, fixed_volume="20240202000000-2um.zarr"), open(tmp_path / "transform.json", "w"))
    with pytest.raises(ValueError, match="20240202000000"):
        write_windings(field, tmp_path / "v", 0, 24, shift=0, transform=tmp_path / "transform.json")


def test_pieces_that_overlap_partly(tmp_path):
    a = write_field(tmp_path / "a.npz", 1, z=(0, 192))
    b = write_field(tmp_path / "b.npz", 1, z=(96, 288), add=3)
    c = write_field(tmp_path / "c.npz", 1, z=(152, 344))
    merged = open_field([b, a], device="cpu")
    assert merged.shift == [0, -3] and merged.z_range == (0, 288)
    assert merged.report[0]["within_half"] == 1
    x = places(5, 283)
    assert np.abs(merged(x) - count(x, 1, PITCH)).max() < 0.02
    with pytest.raises(ValueError, match="z 0-192 and z 152-344 share 40 slices"):
        open_field([a, c], device="cpu")


def test_many_windings_fit_in_a_file(tmp_path):
    x = places(5, 120)
    field = Field(write_field(tmp_path / "many.npz", 1, pitch=0.6), device="cpu")  # 200 windings, up to W = 250
    assert np.abs(field(x) - count(x, 1, 0.6)).max() < 0.1
    with pytest.raises(ValueError, match="windings"):
        write_field(tmp_path / "too_many.npz", 1, pitch=0.4)
    with pytest.raises(ValueError, match="not numbers"):
        write_field(tmp_path / "empty.npz", 1, W=torch.full((18, 81, 81), float("nan")))
    assert not (tmp_path / "too_many.npz").exists() and not (tmp_path / "empty.npz").exists()


def test_the_order_of_the_files_does_not_matter(tmp_path):
    """`choose` looks at the places that hold papyrus in every field, although the stored coherence reaches further"""
    fields = []
    for name, outer, best in (("a", 150, 1.0), ("b", 120, 0.9)):
        fields.append(Field(write_field(tmp_path / name, 1, outer=outer), device="cpu"))
        y, x = (fields[-1].axis[k] - CENTRE for k in (1, 2))
        far = np.hypot(y[:, None], x[None]) > 121
        fields[-1].coherence_wide = np.where(far, 40, round(255 * best)).astype(np.uint8)[None].repeat(fields[-1].n[0], 0)
    assert np.allclose(compare(fields), [1.0, 0.9], atol=0.01)
    assert np.allclose(compare(fields[::-1]), [0.9, 1.0], atol=0.01)


@pytest.mark.parametrize("sense", [1, -1], ids=["CW", "ACW"])
def test_an_axis_a_little_beside(sense, tmp_path):
    """A row of cells lies between the stored axis and the one that is given: it stays on its own side of the cut"""
    path = write_field(tmp_path / "field.npz", sense, low=-1.4)
    stored, given = Field(path, device="cpu"), Field(path, Umbilicus([(z, y + 0.2, x) for z, y, x in AXIS]), device="cpu")
    assert ((stored.axis[1] > CENTRE) & (stored.axis[1] < CENTRE + 0.2)).sum() == 1
    r = np.random.default_rng(0)
    x = np.c_[r.uniform(5, 120, 4000), CENTRE + r.uniform(-4, 4, 4000), CENTRE - r.uniform(40, 140, 4000)]
    turned = np.round((stored.umbilicus.angle(x) - given.umbilicus.angle(x)) / TAU)
    assert np.abs(given(x) - stored(x) - sense * turned).max() < 0.02


def test_files_know_their_umbilicus(tmp_path):
    new = write_field(tmp_path / "new", 1)  # the name gets its .npz
    q = dict(np.load(new))
    for key in ("winding_offset", "volume", "level", "umbilicus", "z_range"):  # what the first version did not write
        offset = q.pop(key) if key == "winding_offset" else (q.pop(key), offset)[1]
    q["winding"] = q["winding"] + 256 * offset
    np.savez(tmp_path / "old.npz", **q)
    x = places(5, 120)
    old = Field(tmp_path / "old.npz", Umbilicus(AXIS), "cpu")
    assert np.array_equal(old(x), Field(new, device="cpu")(x)) and old.level is None
    with pytest.raises(ValueError, match="give --umbilicus"):
        Field(tmp_path / "old.npz", device="cpu")
    with pytest.raises(ValueError, match="outside the block"):
        Field(tmp_path / "old.npz", Umbilicus(AXIS, scale=4), "cpu")
    Field(new, Umbilicus(np.add(AXIS, [0, 0.3, 0])), "cpu")
    with pytest.raises(ValueError, match="another umbilicus"):
        Field(new, Umbilicus(np.add(AXIS, [0, 0, 2])), "cpu")
