"""The dense field of villa's own program, made up here with either sign and either cut, comes back as the true count."""
import json

import numpy as np
import pytest

from pelurus import cli
from pelurus.field import Field
from pelurus.tiles import CtTiles, same_scan, store_ct
from pelurus.umbilicus import Umbilicus
from pelurus.villa_field import apart, cells_of, convert, look, open_phase
from pelurus.volume import Volume

TAU, PITCH, SHAPE, CENTRE, INNER, OUTER = 2 * np.pi, 13.0, (144, 320, 320), 160.7, 30, 145


def count(y, x, sense, cut=np.pi):
    """W of a scroll with its axis at y = x = CENTRE, where the angle jumps from `cut` to `cut` - 2 pi"""
    theta, r = np.arctan2(y - CENTRE, x - CENTRE), np.hypot(y - CENTRE, x - CENTRE)
    return r / PITCH - sense * (cut - (cut - theta) % TAU) / TAU


def write_zarr(folder, values, z):
    """A zarr v2 array of `z` slices, equal ones if `values` is a single one, without compression, in one chunk"""
    folder.mkdir(parents=True)
    shape = [z, *values.shape[-2:]]
    meta = dict(zarr_format=2, shape=shape, chunks=shape, dtype=values.dtype.str, compressor=None, dimension_separator=".")
    json.dump(meta, open(folder / ".zarray", "w"))
    (folder / "0.0.0").write_bytes(np.broadcast_to(values, shape).tobytes())


def made(folder, sense, outwards, cut, wrong=False):
    """The scan, bright where W is an integer, and what infer_volume.py would write about it. `wrong`: with a jump the wrong way at
    the cut, and two turns too many or too few on the way round, as from the sheet graph with the wrong sign."""
    y, x = np.ogrid[: SHAPE[1], : SHAPE[2]]
    r = np.hypot(y - CENTRE, x - CENTRE)
    ct = np.where((r > INNER) & (r < OUTER), 120 + 80 * np.cos(TAU * count(y, x, sense)), 0).astype(np.uint8)
    write_zarr(folder / "scan.zarr/0", ct, SHAPE[0])
    y, x = np.ix_(np.arange(161) * 2 + 0.5, np.arange(161) * 2 + 0.5)  # one more than half the scan, as villa has it
    r = np.hypot(y - CENTRE, x - CENTRE)
    turns = count(y, x, sense, np.radians(cut % 360) or TAU) + (r > 90)  # beyond a radius of 90 it has skipped a winding
    if cut == 0:  # the sheet graph rounds the axis: its lower side begins at row round(CENTRE / 2), whose middle is at 160.5
        assert y[round(CENTRE / 2), 0] == 160.5 < CENTRE
        turns[round(CENTRE / 2), x[0] > CENTRE] += sense
    if wrong:
        turns += 2 * sense * ((np.arctan2(y - CENTRE, x - CENTRE) - np.radians(cut)) % TAU > np.pi)
    phase = np.where((r > 15) & (r < 150), turns * (1 if outwards else -1), 0).astype("<f4")
    write_zarr(folder / "out/fields.zarr/phase", phase, SHAPE[0] // 2)
    notes = dict(source_volume=str(folder / "scan.zarr"), volume_scale=0, bbox_zyx=[0, 0, 0, *SHAPE], tile_side=96)
    json.dump(notes, open(folder / "out/fields.zarr/.zattrs", "w"))
    (folder / "out/fields.zarr/phase").rename(folder / "out/graph")  # as the sheet graph writes it, if told to
    line = [dict(z=z, y=CENTRE * 4, x=CENTRE * 4) for z in (0, 800)]  # as if for a level 4 times finer
    json.dump(dict(control_points=line), open(folder / "umbilicus.json", "w"))


def differences(path, sense, **options):
    """Field - true count at places on the papyrus: inside the radius of the skipped winding, and outside"""
    r = np.random.default_rng(0)
    theta, radius = r.uniform(-np.pi, np.pi, 8000), r.uniform(INNER + 6, OUTER - 8, 8000)
    x = np.c_[r.uniform(5, SHAPE[0] - 12, 8000), CENTRE + radius * np.sin(theta), CENTRE + radius * np.cos(theta)]
    d = Field(path, device="cpu", **options)(x) - count(*x.T[1:], sense)
    assert np.isfinite(d).mean() > 0.98
    return d[np.isfinite(d) & (radius < 82)], d[np.isfinite(d) & (radius > 98)]


@pytest.mark.parametrize("sense, outwards, cut", [(1, False, 0), (-1, True, 0), (-1, False, 180), (1, True, 180), (-1, True, 270)])
def test_import(sense, outwards, cut, tmp_path, capsys):
    made(tmp_path, sense, outwards, cut)
    words = ["import", tmp_path / "out/graph", tmp_path / "field", "--umbilicus", tmp_path / "umbilicus.json", "--umbilicus-scale", 0.25]
    words += ["--sense", "CW" if sense > 0 else "ACW", "--ct", tmp_path / "ct", "--cut", cut, "--device", "cpu"]
    cli.main([str(w) for w in words])
    said = capsys.readouterr().out
    assert f"grows {'outwards' if outwards else 'inwards'}" in said
    assert "Warning" not in said and any(f"at {n} % of the places" in said for n in (98, 99, 100))
    for options in ({}, dict(aligned=False)):
        inner, outer = differences(tmp_path / "field.npz", sense, **options)
        whole = np.round(np.median(inner))
        assert (np.abs(inner - whole) < 0.05).mean() > 0.99
        assert (np.abs(outer - whole - 1) < 0.05).mean() > 0.99
    field = Field(tmp_path / "field.npz", device="cpu")
    assert (field.volume, field.level, field.sense) == (str(tmp_path / "scan.zarr"), 0, sense)
    cli.main(["surfaces", str(tmp_path / "field.npz"), "--shift", "0", "--z", "8", "40", "--out", str(tmp_path / "windings"), "--device", "cpu"])
    assert len(list((tmp_path / "windings").iterdir())) > 5


@pytest.mark.parametrize("sense, outwards, cut", [(1, True, 0), (-1, False, 0), (1, False, 180)])
def test_turns_that_do_not_close(sense, outwards, cut, tmp_path):
    made(tmp_path, sense, outwards, cut, wrong=True)
    axis = Umbilicus([(0, CENTRE, CENTRE), (200, CENTRE, CENTRE)])
    phase = open_phase(tmp_path / "out/graph")[0]
    grows, closed = look(phase, axis, sense, 0, SHAPE[0], np.radians(cut))
    assert grows == outwards and closed < 0.02
    assert look(phase, Umbilicus([(0, CENTRE, 400), (200, CENTRE, 400)]), sense, 0, SHAPE[0], 0.0)[1] is None  # nothing on that ray


def test_tiles_that_are_cut_at_their_own_axes(tmp_path, capsys):
    """infer_volume.py cuts each tile at the axis of its middle slice. With an axis that moves, the numbers beside the cut mix"""
    line, sense = Umbilicus([(-96, 125, CENTRE), (240, 195, CENTRE)]), -1

    def true(z, y, x):
        c = line(z)
        return np.hypot(y - c[..., 0], x - c[..., 1]) / PITCH - sense * np.arctan2(y - c[..., 0], x - c[..., 1]) / TAU

    z, y, x = np.meshgrid(*(np.arange(n) for n in SHAPE), indexing="ij")
    inside = lambda z, y, x: np.abs(np.hypot(y - line(z)[..., 0], x - line(z)[..., 1]) - 75) < 45
    write_zarr(tmp_path / "scan.zarr/0", np.where(inside(z, y, x), 120 + 80 * np.cos(TAU * true(z, y, x)), 0).astype(np.uint8), SHAPE[0])
    z, y, x = np.meshgrid(*(np.arange(n // 2) * 2 + 0.5 for n in SHAPE), indexing="ij")
    own, tiles = y - line(z)[..., 0], y - line(z + 40 * (-1) ** (z // 2))[..., 0]  # planes from tiles 40 slices above and below
    turn = (x < CENTRE) * (((own < 0) & (tiles > 0)).astype(int) - ((own > 0) & (tiles < 0)))  # on the other side of the cut
    phase = np.where(np.abs(np.hypot(own, x - CENTRE) - 75) < 55, true(z, y, x) - sense * turn + 3, 0).astype("<f4")
    write_zarr(tmp_path / "run/fields.zarr/phase", phase, SHAPE[0] // 2)
    write_zarr(tmp_path / "run/graph", phase, SHAPE[0] // 2)
    notes = dict(source_volume=str(tmp_path / "scan.zarr"), volume_scale=0, bbox_zyx=[0, 0, 0, *SHAPE], tile_side=96)
    json.dump(notes, open(tmp_path / "run/fields.zarr/.zattrs", "w"))
    json.dump(dict(umbilicus_curve=line.points.tolist()), open(tmp_path / "run/phase_sync.json", "w"))
    (tmp_path / "run/sheet_graph_sync_stats.json").touch()  # the graph was run here: which phase is it? Only the user knows
    r = np.random.default_rng(0)
    theta, radius, at = r.uniform(-np.pi, np.pi, 20000), r.uniform(38, 110, 20000), r.uniform(5, 130, 20000)
    places = np.c_[at, line(at) + radius[:, None] * np.c_[np.sin(theta), np.cos(theta)]]
    whole = (0.01, 0.1), (0, 0.02)
    for source, more, (wrong, left_out) in (("run", [], ((0, 0), (0.03, 0.15))), ("run", ["--graph"], whole), ("run/graph", [], whole)):
        words = ["import", *more, tmp_path / source, tmp_path / "field", "--umbilicus", tmp_path / "run/phase_sync.json"]
        cli.main([str(w) for w in [*words, "--sense", "ACW", "--ct", tmp_path / "ct", "--cut", 180, "--device", "cpu"]])
        said, own = capsys.readouterr().out, source == "run" and not more
        assert ("a slit along the cut" in said) == own and ("import once more, with --graph" in said) == own
        d = Field(tmp_path / "field.npz", device="cpu")(places) - true(places[:, 0], places[:, 1], places[:, 2])
        off = np.abs(d - np.nanmedian(d)) > 0.3
        assert wrong[0] <= off.mean() <= wrong[1] and left_out[0] <= np.isnan(d).mean() <= left_out[1]


def test_some_slices_and_what_is_missing(tmp_path, monkeypatch, capsys):
    made(tmp_path, -1, True, 0)
    phase, notes = open_phase(tmp_path / "out/graph")
    assert (notes["volume_scale"], notes["tile"], notes["sync"], notes["graph"]) == (0, 0, None, False)
    monkeypatch.chdir(tmp_path / "out")
    assert open_phase("graph")[1] == notes
    write_zarr(tmp_path / "out/fields.zarr/phase", np.ones((161, 161), "<f4"), SHAPE[0] // 2)
    for path in ("", "fields.zarr", "fields.zarr/phase"):
        assert open_phase(tmp_path / "out" / path)[1] == {**notes, "tile": 96}
    ct = tmp_path / "some"
    (ct / "ct").mkdir(parents=True)
    store_ct(Volume(str(tmp_path / "scan.zarr")), ct, 16, 100)
    axis = Umbilicus([(0, CENTRE, CENTRE), (200, CENTRE, CENTRE)])
    field, _, outwards, closed = convert(phase, CtTiles(ct), axis, -1, (16, 100), device="cpu", thick=24)
    assert outwards and closed > 0.98 and field.grid.lo[0] == 16
    inside = field.mask.any(2).any(1)
    assert inside[:10].all() and not inside[11:].any()  # slices 16 to 95, and of 96 to 103 the last cells have no neighbour
    with pytest.raises(ValueError, match="ends at 144"):
        convert(phase, CtTiles(ct), axis, -1, (4000, 4100), device="cpu")
    with pytest.raises(ValueError, match="no papyrus"):
        convert(phase, CtTiles(tmp_path / "no tiles"), axis, -1, (16, 100), device="cpu")
    with pytest.raises(FileNotFoundError):
        open_phase(tmp_path / "some")
    words = ["import", str(tmp_path / "out/graph"), "f.npz", "--umbilicus", str(tmp_path / "umbilicus.json"), "--sense", "ACW", "--ct", "x"]
    json.dump(dict(volume=str(tmp_path / "scan.zarr"), level=0, z=[16, 100]), open(ct / "reading.json", "w"))
    (ct / "ct/0_0_0.npy").unlink()  # a reading that was broken off
    cli.main([*words[:2], str(tmp_path / "part.npz"), *words[3:-1], str(ct), "--umbilicus-scale", "0.25", "--device", "cpu"])
    assert "of the places with a phase have CT" in capsys.readouterr().out
    sync = tmp_path / "out/phase_sync.json"
    json.dump(dict(umbilicus_curve=[[0, CENTRE, CENTRE], [200, CENTRE, CENTRE + 9]]), open(sync, "w"))
    with pytest.raises(ValueError, match="phase_sync.json"):
        cli.main([*words, "--umbilicus-scale", "0.25"])
    sync.unlink()
    notes = json.load(open(tmp_path / "out/fields.zarr/.zattrs"))
    json.dump({**notes, "q_phase_downsample": 1}, open(tmp_path / "out/fields.zarr/.zattrs", "w"))
    with pytest.raises(ValueError, match="half-res"):
        open_phase(tmp_path / "out/graph")
    (tmp_path / "out/fields.zarr/.zattrs").unlink()
    with pytest.raises(ValueError, match="--volume"):
        cli.main(words)


def test_villas_axis_and_addresses(tmp_path, monkeypatch):
    path = tmp_path / "phase_sync.json"
    json.dump(dict(umbilicus_curve=[[100, 50, 60], [200, 70, 60]]), open(path, "w"))
    assert np.allclose(Umbilicus(path)([0, 100, 150, 900]), [[50, 60], [50, 60], [60, 60], [70, 60]])  # it stands still beyond the ends
    other = Umbilicus([(100, 50, 60), (200, 70, 60)])
    assert apart(path, other, (100, 200)) < 1e-6 and abs(apart(path, other, (100, 220)) - 4) < 1e-6 and apart(None, other, (0, 9)) == 0
    json.dump(dict(umbilicus_curve=None), open(path, "w"))
    assert apart(path, other, (0, 9)) == 0
    with pytest.raises(ValueError, match="no centre line"):
        Umbilicus(path)
    monkeypatch.setattr(Volume, "_bytes", lambda self, key: None)
    with pytest.raises(FileNotFoundError, match="https://bucket.s3.amazonaws.com/scroll/scan.zarr/2/"):
        Volume("s3://bucket/scroll/scan.zarr/", 2)


def test_the_ct_of_another_scan(tmp_path):
    assert not same_scan(tmp_path / "new", "s3://bucket/a.zarr", 0) and not same_scan(tmp_path / "new", "https://host/a.zarr/", 0)
    for other in (("https://host/b.zarr", 0), ("https://host/a.zarr", 1)):
        with pytest.raises(ValueError, match="choose a new folder"):
            same_scan(tmp_path / "new", *other)
    (tmp_path / "read").mkdir()
    json.dump(dict(volume="PHerc1/volumes/a.zarr/2"), open(tmp_path / "read/reading.json", "w"))  # as readings were noted at first
    assert same_scan(tmp_path / "read", "https://host/a.zarr", 2)


def test_a_cell_takes_no_middle_between_two_turns():
    import torch

    u, zero, sure = torch.full((4, 2, 2), 5.1), torch.zeros(4, 2, 2), torch.zeros(4, 2, 2, dtype=torch.bool)
    u[:, 0] = 6.0  # half of the cell lies on the next piece of sheet, a turn further on
    value, there = cells_of(u, zero, zero[0, :1, :1], -1, np.inf, sure)
    assert there.all() and min(abs(value.item() - v) for v in (5.05, 6.05)) < 1e-5
    for row, whole in ((0, 5), (1, 6)):  # one row lies beside the cut: the other one tells the turn
        doubtful = sure.clone()
        doubtful[:, row] = True
        assert abs(cells_of(u, zero, zero[0, :1, :1], -1, np.inf, doubtful)[0].item() - whole - 0.05) < 1e-5
    u[3, 1, 1] = 0
    assert not cells_of(u, zero, zero[0, :1, :1], -1, np.inf, sure)[1].any()


def test_turned_signs(tmp_path):
    import importlib.util
    import shlex
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("turn_signs", Path(__file__).parents[1] / "evaluation/turn_signs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sync = dict(active_tile_ids=[0, 1], signs={"0": -1, "1": 1}, offsets={"0": -3.5, "1": 0.25}, c_global=0.01)
    turned = module.turn(sync)
    assert turned == dict(active_tile_ids=[0, 1], signs={"0": 1, "1": -1}, offsets={"0": 3.5, "1": -0.25}, c_global=-0.01)
    assert module.turn(turned) == sync
    assert module.turn(dict(sync, solved_signs={"0": 1, "1": 1}))["solved_signs"] == {"0": -1, "1": -1}
    run = tmp_path / "a run"
    (run / "fields.zarr").mkdir(parents=True)
    (run / "summary.json").write_text("{}")
    json.dump(sync, open(run / "phase_sync.json", "w"))
    with pytest.raises(SystemExit, match="--keep-scratch"):
        module.prepare(run, tmp_path / "turned")
    (run / "scratch/phase_tiles").mkdir(parents=True)
    try:
        said = module.prepare(run, tmp_path / "turned it")
    except OSError:
        pytest.skip("no links on this computer")
    assert json.load(open(tmp_path / "turned it/phase_sync.json")) == turned and (tmp_path / "turned it/phase_tiles_saved").is_dir()
    assert shlex.split(said)[3:] == ["--infer-dir", str(tmp_path / "turned it"), "--out-phase-zarr", str(tmp_path / "turned it/graph")]
