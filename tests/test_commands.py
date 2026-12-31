"""Reading a scan, and every command from the command line, on a small made-up scan with a stand-in for the network."""
import json
import os
import re
import subprocess
import sys
import threading
from functools import partial
from types import SimpleNamespace

import numpy as np
import pytest
import tifffile

import pelurus
from pelurus import cli, tiles
from pelurus.field import Field
from pelurus.solve import Settings
from pelurus.tiles import Readings, layers, plan, read
from pelurus.umbilicus import Umbilicus
from pelurus.volume import Volume

TAU, PITCH, SHAPE, CENTRE = 2 * np.pi, 13.0, (192, 400, 400), 200.0


def count(y, x, about=0.0):
    """W of an ACW scroll with its axis at y = x = CENTRE, on the branch that is whole around the angle `about`"""
    theta = np.arctan2(y - CENTRE, x - CENTRE)
    return np.hypot(y - CENTRE, x - CENTRE) / PITCH + (about + np.angle(np.exp(1j * (theta - about)))) / TAU


@pytest.fixture(scope="module")
def scan(tmp_path_factory):
    """The scroll as an uncompressed zarr, bright where W is an integer and 0 outside the radii 30 to 190"""
    folder = tmp_path_factory.mktemp("scan") / "20250101000000-9um-masked.zarr"
    (folder / "0").mkdir(parents=True)
    y, x = np.ogrid[: SHAPE[1], : SHAPE[2]]
    radius = np.hypot(y - CENTRE, x - CENTRE)
    slice_ = np.where((radius > 30) & (radius < 190), 120 + 80 * np.cos(TAU * count(y, x)), 0).astype(np.uint8)
    meta = dict(zarr_format=2, shape=SHAPE, chunks=[100, 400, 400], dtype="|u1", compressor=None, dimension_separator="/")
    json.dump(meta, open(folder / "0/.zarray", "w"))
    for i in range(2):
        (folder / f"0/{i}/0").mkdir(parents=True)
        (folder / f"0/{i}/0/0").write_bytes(np.broadcast_to(slice_, (100, *SHAPE[1:])).tobytes())
    line = [dict(z=0, y=CENTRE * 4, x=CENTRE * 4), dict(z=800, y=CENTRE * 4, x=CENTRE * 4)]  # as if for a level 4 times finer
    json.dump(dict(control_points=line), open(folder / "umbilicus.json", "w"))
    return folder


@pytest.fixture
def network(monkeypatch):
    """A stand-in for the network, which returns the true count, up to a constant, in the tile that is cut out for it"""
    tile = {}

    def cut(box, corner, origin, side, original=tiles.cut):
        tile.update(origin=origin, side=side)
        return original(box, corner, origin, side)

    class Network:
        device = "cpu"

        def __init__(self, *_):
            self.calls = 0

        def phase(self, ct):
            import torch

            self.calls += 1
            y, x = np.ix_(*[o + (np.arange(96) + 0.5) * tile["side"] / 96 - 0.5 for o in tile["origin"][1:]])
            about = np.arctan2(*[o + tile["side"] / 2 - CENTRE for o in tile["origin"][1:]])
            near_cut = np.abs(np.angle(np.exp(1j * (np.arctan2(y - CENTRE, x - CENTRE) - about)))) > 2.8
            W = np.where(near_cut, np.nan, count(y, x, about) + self.calls % 7)
            return torch.from_numpy(W).float().expand(96, 96, 96).clone()

    monkeypatch.setattr(tiles, "cut", cut)
    monkeypatch.setattr("pelurus.model.WindingModel", Network)
    return Network()


def test_every_command(scan, network, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("pelurus.solve.Settings", partial(Settings, iterations=25, cell=(16, 8, 8)))  # coarse, to save time
    run = lambda *words: (cli.main([str(w) for w in words] + ["--device", "cpu"]), capsys.readouterr().out)[1]
    native, enlarged, axis = tmp_path / "native", tmp_path / "enlarged", ("--umbilicus", scan / "umbilicus.json")
    network_files = ("--villa", "none", "--weights", "none")
    for part in ("1/2", "2/2"):
        assert "cover z 0-192" in run("read", scan, native, "--z", 0, 192, *network_files, "--part", part)
        Readings(native, Umbilicus([(0, CENTRE, CENTRE), (192, CENTRE, CENTRE)]))
        assert ("part 2 of 2" in capsys.readouterr().out) == (part == "1/2")  # a warning until the last part has ended
    run("read", scan, enlarged, "--z", 0, 130, "--enlarge", 1.5, *network_files)

    solve = ("--sense", "ACW", "--umbilicus-scale", 0.25, *axis)
    assert "cover z 0-192" in run("solve", native, tmp_path / "a.npz", *solve)
    assert "mean CT coherence 0.9" in run("solve", enlarged, tmp_path / "new" / "b", *solve)  # with its own CT, no --ct; makes the folder
    r = np.random.default_rng(0)
    theta, radius = r.uniform(-np.pi, np.pi, 5000), r.uniform(45, 175, 5000)
    x = np.c_[r.uniform(5, 120, 5000), CENTRE + radius * np.sin(theta), CENTRE + radius * np.cos(theta)]
    for name in ("a.npz", "new/b.npz"):
        field = Field(tmp_path / name, device="cpu")
        d = field(x) - count(*x.T[1:])
        d = d[np.isfinite(d)]
        assert len(d) > 0.9 * len(x)
        assert (np.abs(d - np.round(np.median(d))) < 0.5).mean() > 0.99
        assert (field.volume, field.level) == (str(scan), 0)
    with pytest.raises(ValueError, match="--umbilicus-scale"):
        run("solve", native, tmp_path / "c.npz", "--sense", "ACW", *axis)
    with pytest.raises(ValueError, match="Give --ct"):
        os.rename(enlarged / "ct", enlarged / "gone")
        run("solve", enlarged, tmp_path / "c.npz", *solve)

    sheets = tmp_path / "20250101000000-surface-m7.zarr"  # a prediction of the sheets, every second voxel
    (sheets / "1/0/0").mkdir(parents=True)
    y, z = np.ogrid[0 : SHAPE[1] : 2, 0 : SHAPE[2] : 2]
    W, shape = count(y, z), [SHAPE[0] // 2, SHAPE[1] // 2, SHAPE[2] // 2]
    (sheets / "1/0/0/0").write_bytes(np.broadcast_to(np.where(np.abs(W - np.round(W)) < 0.12, 230, 0).astype(np.uint8), shape).tobytes())
    meta = dict(zarr_format=2, shape=shape, chunks=shape, dtype="|u1", compressor=None, dimension_separator="/")
    json.dump(meta, open(sheets / "1/.zarray", "w"))
    said = run("solve", native, tmp_path / "c.npz", *solve, "--anchor", sheets)
    assert "100 % of the tiles have a zero" in said and "measured before the field was anchored" in said
    field = Field(tmp_path / "c.npz", device="cpu", aligned=False)
    d = field(x) - count(*x.T[1:])
    assert np.nanquantile(np.abs(d - np.round(np.nanmedian(d))), 0.95) < 0.1
    assert "surface-m7.zarr/1/" in str(np.load(tmp_path / "c.npz")["settings"])

    assert "a.npz" in run("choose", tmp_path / "a.npz", tmp_path / "new" / "b.npz")
    said = run("solve", native, tmp_path / "two.npz", *solve, "--price", 0.5, 1)
    ranked = [line.split()[1] for line in said.splitlines() if re.match(r"0\.\d{4}  ", line)]
    assert len(ranked) == 2 and f"{ranked[0]} fits the scan best" in said
    assert sorted(f for f in os.listdir(tmp_path) if f.startswith("two")) == ["two.npz", os.path.basename(ranked[1])]
    said = run("inputs", tmp_path / "a.npz", "--z", 0, 60, "--core", 60, "--settle", "--out", tmp_path / "inputs")
    assert "patches moved onto their sheets" in said
    run("surfaces", tmp_path / "a.npz", "--z", 0, 24, "--shift", 0, "--columns", 720, "--level0", "--out", tmp_path / "surfaces")
    assert json.load(open(tmp_path / "inputs/pelurus.json"))["numbers"] > 0
    assert len(os.listdir(tmp_path / "surfaces")) > 10
    assert "moved onto the sheets" in run("surfaces", tmp_path / "a.npz", "--z", 0, 24, "--shift", 0, "--settle", "--out", tmp_path / "s")
    for folder in (tmp_path / "s", tmp_path / "inputs/verified_patches"):  # in this scan the sheets are where W is whole
        off = []
        for name in os.listdir(folder):
            x, y, _ = [tifffile.imread(folder / name / f"{axis}.tif").astype(float) for axis in "xyz"]
            W = count(y[x > 0], x[x > 0])
            off.append(np.abs(W - np.round(W)))
        assert np.quantile(np.concatenate(off), 0.95) * PITCH < 1.5, folder


def test_module_and_part():
    env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(pelurus.__file__)))
    done = subprocess.run([sys.executable, "-m", "pelurus", "read", "-h"], env=env, capture_output=True, text=True)
    assert done.returncode == 0 and "--part" in done.stdout
    assert cli.part("2/3") == (2, 3)
    for text in ("0/2", "3/2", "2", "a/b"):
        with pytest.raises(cli.argparse.ArgumentTypeError):
            cli.part(text)


def test_tiles_cover_the_range():
    for side, step in ((192, 144), (128, 96), (192, 192)):
        for a, b in ((0, 192), (0, 500), (5900, 6100), (0, 1000), (3, 2903)):
            z = np.array(layers(a, b, side, step, 7000))
            assert (z % 8 == 0).all() and (np.diff(z) > 0).all() and (np.diff(z) <= step).all()
            assert z[0] <= a < z[0] + 8 and b - 8 < z[-1] + side
        assert layers(6900, 7000, side, step, 7000) == [(7000 - side) // 8 * 8]
    shape = (500, 1500, 700)
    whole = {o for _, origins in plan(shape, 0, 500, 192, 144) for o in origins}
    parts = [{o for _, origins in plan(shape, 0, 500, 192, 144, (i, 3)) for o in origins} for i in (1, 2, 3)]
    assert set.union(*parts) == whole and sum(map(len, parts)) == len(whole)
    assert np.max(list(whole), 0).tolist() == [304, 1304, 504]


def a_scan(shape=(400, 192, 192), dtype=np.uint8, fail_at=None):
    """A scan in memory that is papyrus everywhere; the reading number `fail_at` fails"""
    calls = []

    def box(lo, hi):
        calls.append(lo)
        if len(calls) == fail_at:
            raise OSError("connection lost")
        return np.full(np.subtract(hi, lo), 100, dtype)

    return SimpleNamespace(root="scan.zarr/2/", shape=shape, dtype=np.dtype(dtype), read=box)


def test_reading_goes_on_only_with_the_same_settings(network, tmp_path, capsys):
    assert read(a_scan(), network, tmp_path, 0, 200) == 2
    assert "warning: almost no voxel is 0" in capsys.readouterr().out
    assert json.load(open(tmp_path / "reading.json"))["z"] == [0, 200]
    assert read(a_scan(), network, tmp_path, 0, 200) == 0  # nothing left to do
    (tmp_path / "phase/8_0.npz.tmp.npz").write_bytes(b"half a file")  # what a killed run of an earlier version leaves
    assert len(Readings(tmp_path, Umbilicus([(0, 96, 96), (400, 96, 96)]))) == 2
    for wrong in (dict(enlarge=1.5), dict(overlap=0.5), dict(part=(1, 2))):
        with pytest.raises(ValueError, match="already holds"):
            read(a_scan(), network, tmp_path, 0, 200, **wrong)
    other = a_scan()
    other.root = "scan.zarr/3/"
    with pytest.raises(ValueError, match="level 2, not 3"):
        read(other, network, tmp_path, 0, 200)


def test_reading_refuses_what_it_cannot_do(network, tmp_path):
    with pytest.raises(ValueError, match="uint16"):
        read(a_scan(dtype=np.uint16), network, tmp_path, 0, 200)
    with pytest.raises(ValueError, match="400 slices"):
        read(a_scan(), network, tmp_path, 500, 700)
    with pytest.raises(ValueError, match="counted from 1"):
        read(a_scan(), network, tmp_path, 0, 200, part=(0, 2))


def test_a_failed_download_ends_the_reading(network, tmp_path):
    seen = []

    def run():
        try:
            read(a_scan(fail_at=2), network, tmp_path, 0, 400)
        except RuntimeError as error:
            seen.append(str(error))

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    thread.join(60)
    assert seen and "connection lost" in seen[0]
    assert (tmp_path / "phase/0_0.npz").exists()  # what was finished is kept


def test_volume_says_what_is_missing_and_asks_again(tmp_path, monkeypatch):
    with pytest.raises(FileNotFoundError, match="zarr v2"):
        Volume(str(tmp_path), 3)
    volume, answers = Volume.__new__(Volume), iter([OSError("down"), OSError("down"), SimpleNamespace(status_code=404)])

    def get(*_, **__):
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer

    volume.remote, volume.root, volume.session = True, "http://nowhere/", SimpleNamespace(get=get)
    monkeypatch.setattr("pelurus.volume.time.sleep", lambda seconds: None)
    assert volume._bytes("0/0/0") is None
    answers = iter([OSError("down")] * 3)
    monkeypatch.setattr("pelurus.volume.PATIENCE", -1)
    with pytest.raises(OSError):
        volume._bytes("0/0/0")
