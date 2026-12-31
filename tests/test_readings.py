"""Readings on disk: shares for several cards, a reading that grows, tiles with little papyrus."""
import json

import numpy as np
import pytest

from pelurus.solve import resample
from pelurus.tiles import Readings, begin, layers, plan
from pelurus.umbilicus import Umbilicus

SIDE, STEP = 192, 144


@pytest.mark.parametrize("n", [2, 3])
def test_shares_do_not_depend_on_the_other_layers(n):
    """A part that was stopped and is begun again for other slices knows its finished layers by their z and its own number"""
    shape, read = (8000, 4000, 4000), []
    for part in range(1, n + 1):
        before, now = (plan(shape, *z, SIDE, STEP, (part, n)) for z in ((5904, 6816), (6048, 6960)))
        done = {5904, 6048} if part == n else {z for z, _ in before}
        read += [o for z, origins in before if z in done for o in origins] + [o for z, origins in now if z not in done for o in origins]
    wanted = {o for _, origins in plan(shape, 6048, 6960, SIDE, STEP) for o in origins}
    assert wanted == {o for o in read if o[0] >= 6048} and len(read) == len(set(read))


@pytest.mark.parametrize("width", [700, 4000])
def test_every_card_gets_its_share(width):
    """A narrow scan has one group of tiles in a layer: then the parts take the layers in turns"""
    shares = [sum(len(origins) for _, origins in plan((8000, width, width), 3000, 4000, SIDE, STEP, (part, 2))) for part in (1, 2)]
    assert max(shares) < 1.4 * min(shares)


def test_a_reading_that_grows_has_not_ended(tmp_path):
    info = dict(volume="scan.zarr", level=0, enlarge=1.0, side=SIDE, step=STEP, parts=2)
    begin(str(tmp_path), dict(info, z=[0, 480]))
    for i in (1, 2):
        (tmp_path / f"part{i}.done").touch()
    begin(str(tmp_path), dict(info, z=[0, 480]))
    assert len(list(tmp_path.glob("part*.done"))) == 2
    begin(str(tmp_path), dict(info, z=[480, 960]))
    assert not list(tmp_path.glob("part*.done")) and json.load(open(tmp_path / "reading.json"))["z"] == [0, 960]


def test_a_folder_holds_the_readings_of_one_model(tmp_path):
    info = dict(volume="scan.zarr", level=0, enlarge=1.0, side=SIDE, step=STEP, parts=1, z=[0, 480])
    old, new = tmp_path / "old", tmp_path / "new"
    old.mkdir()
    json.dump(info, open(old / "reading.json", "w"))  # as readings were noted before there was a v4
    begin(str(old), info)
    with pytest.raises(ValueError, match="model v3, not v4"):
        begin(str(old), dict(info, model="v4"))
    begin(str(new), dict(info, model="v4"))
    with pytest.raises(ValueError, match="model v4, not v3"):
        begin(str(new), info)


def reading(folder, tiles):
    """A folder with the tiles {(z, y, x): function of the voxel positions z, y, x}"""
    (folder / "phase").mkdir()
    for z in sorted({o[0] for o in tiles}):
        those = [o for o in tiles if o[0] == z]
        axes = lambda o: np.meshgrid(*[a + (np.arange(SIDE // h) + 0.5) * h - 0.5 for a, h in zip(o, (8, 4, 4))], indexing="ij")
        phase = np.stack([tiles[o](*axes(o)) for o in those]).astype(np.float16)
        np.savez(folder / "phase" / f"{z}_0.npz", origins=np.array(those, np.int32), phase=phase)
    json.dump(dict(side=SIDE), open(folder / "reading.json", "w"))
    return folder


def test_blocks_that_no_tile_ties_together(tmp_path, capsys):
    axis, flat = Umbilicus([(0, 96, 0), (900, 96, 0)]), lambda z, y, x: x / 13
    whole = reading(tmp_path, {(z, 0, 300): flat for z in (0, 144, 328, 520)})  # up to 184 voxels apart they share a cell
    assert len(Readings(whole, axis)) == 4
    said = capsys.readouterr().out
    assert said.count("warning") == 1 and "reaches across z 520" in said and "--z 328 712" in said
    assert len(Readings(whole, axis, z=(0, 520))) == 3 and not capsys.readouterr().out
    assert max(np.diff(layers(328, 712, SIDE, STEP, 9000))) <= 184  # and what it advises to read closes the gap


def test_the_sign_of_a_strip(tmp_path):
    """Of the first two tiles only 20 voxels at the rim are papyrus, of the third 4"""
    wide = {-1: 20, 1: 20, 0: 4}
    strip = lambda s: lambda z, y, x: np.where(x < 300 + wide[s], (s or 1) * x / 13, np.nan)
    found = Readings(reading(tmp_path, {(0, 0, 300): strip(-1), (0, 96, 300): strip(1), (0, 192, 300): strip(0)}), Umbilicus([(0, 96, 0), (9, 96, 0)]))
    assert found.origins[:, 1].tolist() == [0, 192, 96]  # sorted by their names
    assert found.sign[[0, 2]].tolist() == [-1, 1] and np.isnan(found.sign[1])


def test_a_hole_stays_where_it_is():
    f = np.arange(60.0).reshape(3, 4, 5)
    f[1, 2, 3] = np.nan
    on = [np.arange(n, dtype=float) for n in f.shape]
    assert np.array_equal(resample(f, on), f, equal_nan=True)
    between = np.isnan(resample(f, [on[0][:-1] + 0.5, on[1], on[2]]))
    assert np.argwhere(between).tolist() == [[0, 2, 3], [1, 2, 3]]


def test_a_control_point_that_is_there_twice():
    axis = Umbilicus([(0, 10, 20), (0, 10, 20), (100, 11, 22), (100, 11, 22)])
    assert np.allclose(axis([-50, 50, 200]), [[9.5, 19], [10.5, 21], [12, 24]])
    step = Umbilicus([(0, 10, 20), (100, 11, 22), (100, 15, 26), (200, 16, 28)])  # one in the middle is a step
    assert np.allclose(step([99.999, 100, 150]), [[11, 22], [15, 26], [15.5, 27]], atol=1e-3)
    with pytest.raises(ValueError, match="two control points"):
        Umbilicus([(100, 11, 22), (100, 11, 22)])
