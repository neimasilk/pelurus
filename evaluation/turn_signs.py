"""Turn the sign of every tile in the output of villa's infer_volume.py, for its sheet graph.

infer_volume.py makes the signs of connected tiles agree and takes the direction of the whole from one of them, so the phase may grow
outwards or inwards (reported in ScrollPrize/villa#3077). sheet_graph_sync.py then asks for one winding more on the upper side of the
half plane theta = 0 than on the lower one wherever a sheet crosses it, whichever way the scroll is wound. That fits a phase that
grows outwards on an ACW scroll, and one that grows inwards on a CW scroll.

    python turn_signs.py RUN TURNED

RUN is the --out folder of infer_volume.py, kept with --keep-scratch. TURNED gets the turned phase_sync.json and links to what the
sheet graph reads besides. It prints the command that comes next. The better of the two runs is the one whose last "E=" is lower.
For runs without --afv-path only: with it the sign also decides which way the fibres are moved.
"""
import json
import os
import shlex
import sys


def turn(sync):
    """phase_sync.json with the other sign everywhere"""
    turned = {**sync, "offsets": {k: -float(v) for k, v in sync["offsets"].items()}, "c_global": -float(sync["c_global"])}
    for name in ("signs", "solved_signs"):  # the second one comes with villa#3077
        if name in sync:
            turned[name] = {k: -int(v) for k, v in sync[name].items()}
    return turned


def prepare(source, target):
    """Fill the new folder `target`; returns the command that comes next"""
    source, target = os.path.abspath(source), os.path.abspath(target)
    tiles = [name for name in ("phase_tiles_saved", "scratch/phase_tiles") if os.path.isdir(f"{source}/{name}")]
    if not tiles:
        sys.exit(f"{source} has no phases of single tiles: infer_volume.py keeps them only with --keep-scratch")
    os.makedirs(target)
    for name, link in (("summary.json", "summary.json"), ("fields.zarr", "fields.zarr"), (tiles[0], "phase_tiles_saved")):
        os.symlink(f"{source}/{name}", f"{target}/{link}")
    with open(f"{source}/phase_sync.json") as f, open(f"{target}/phase_sync.json", "w") as g:
        json.dump(turn(json.load(f)), g)
    module = "vesuvius.neural_tracing.winding_models.atlas_surface.sheet_graph_sync"
    return shlex.join(["python", "-m", module, "--infer-dir", target, "--out-phase-zarr", os.path.join(target, "graph")])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(prepare(*sys.argv[1:]))
