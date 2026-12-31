"""Run villa's own spiral fitter on a window of a scroll, with rays as its only evidence about winding numbers.

    python fit_window.py --villa villa --rays rays/field --umbilicus umbilicus.json --edge edge.npz --normals normals.npz \\
        --z 5904 6096 --steps 10000 --max-minutes 0 --watch key_z5904.npz --out fit_field

This is the fitter of our tables. Its code is the folder `spiral-fitting` of a checkout of github.com/ScrollPrize/villa (we used
commit 9adb258d7), and no file of it is changed: this script builds villa's `FitContext`, calls its `step()` and reads the
result. The model, the losses, the optimiser and the learning rates are villa's, with the settings of its preset
`configs/wind_model/wind_model_count_96k_w24_no_fibers_no_tracks.json`.

What the fitter gets here

    rays       --rays, straight lines with counted crossings (villa's `winding_inference`). Villa's two ray losses compare pairs
               of crossings on one line: 3 to 15 windings apart, and neighbours.
    normals    --normals, the direction of the sheets as measured in the CT. They go into villa's own direction loss: 1 - |cos|
               between the normal and the spiral, with villa's weight of 100.
    edge       --edge, how far out the papyrus reaches. It pulls at nothing: villa's ray losses leave out pairs beyond it.
    umbilicus  --umbilicus, the centre line.

What it does not get: patches, tracks, fibres, points with a known winding number, Lasagna volumes, a mesh of the outer shell. No
object store is opened. So this is not the fitter with all the evidence that the team gives it for a whole scroll. It answers
one question: what does villa's fitter make of these rays?

What we changed in villa's settings, and why

    input_use_normals, input_use_gradient_magnitude = False
               Both read a Lasagna volume, which we do not have. --normals takes the place of the first.
    loss_weight_shell_outer = 0
               That loss pulls ONE winding onto a mesh of the outermost sheet. We only know where the papyrus ends, and that line
               cuts through many windings.
    optimizer_num_training_steps = --steps
               The learning rate falls over the steps that are really done (villa: 30,000 for a whole scroll). Our tables used
               10,000 steps for 192 slices and 20,000 for 816.
    points of the direction loss: 2,400 per step, whatever the window
               Villa scales 60,000 per 9,500 slices with the window, which is 1,213 for 192 slices. We draw them inside the radius
               that holds 99.5 % of the ray crossings, not out to winding 130, so that few of them fall outside the papyrus.

Everything else is villa's, also the rule that a shorter window takes fewer samples per step (1,940 ray pairs of each kind for
192 slices).

Written to --out

    transform.pt      the fitted transform. `FittedSpiral` below opens it again; fit_surfaces.py makes surfaces of it.
    watch_NAME.npz    for every NAME.npz of --watch (any file with an array `zyx`, such as a key of make_key.py) the winding
                      numbers of its points: `W` after the last step, as score_key.py reads it, `W_steps` after each of `steps`
    history.jsonl     villa's own log, every 200 steps
    fit.json          arguments, settings that differ from villa's defaults, times, last losses

Villa's step() adds up only the losses it knows. So the direction loss joins the relative ray loss, and the value reported as
`dense_spacing_winding_model_relative` is the sum of both. `direction` in history.jsonl is the mean of 1 - |cos| alone.

Needed besides numpy and torch: scipy, einops, pyro-ppl, kornia, rustworkx, trimesh, zarr, pillow and tqdm, because villa's
modules import them. `wandb` and `vc_object_store` may be missing. Villa asks for Python 3.14 and torch 2.11; we used Python 3.12
and torch 2.6. With two fits at a time on an RTX 3060 Ti, 192 slices and 10,000 steps took 34 minutes and 1.4 GB each, 816
slices and 20,000 steps 99 minutes and 2.8 GB each. On two threads of a processor one step of 192 slices takes 4 to 10 seconds.
"""
import argparse
import importlib.util
import json
import os
import platform
import sys
import time
from types import ModuleType, SimpleNamespace

# before torch and villa's code are imported; what the caller has set stays
os.environ.setdefault("FIT_SPIRAL_TRITON", "0")        # villa's plain PyTorch path, which needs no compiler
os.environ.setdefault("FIT_SPIRAL_GRAPH_RK4", "1")     # the same arithmetic, replayed as CUDA graphs: faster
os.environ.setdefault("WANDB_MODE", "disabled")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import numpy as np
import torch

TURN = 2 * np.pi
PRESET = "configs/wind_model/wind_model_count_96k_w24_no_fibers_no_tracks.json"
DIRECTION_WEIGHT, DIRECTION_POINTS = 100.0, 2400
# the counts per step that villa's command line scales with the length of the window (fit_spiral.py, __main__)
COUNTS = tuple("sample_count_" + k for k in (
    "patches_per_step", "patches_per_step_for_dt", "relative_winding_pcls", "absolute_winding_pcls",
    "unattached_pcls_per_step", "tracks_per_step", "dense_normal_points", "fiber_direction_points",
    "winding_model_relative_pairs", "winding_model_density_pairs", "regularisation_points", "shell_samples"))


def open_villa(folder):
    """Make villa's fitter importable. It also imports a logger (`wandb`) and villa's object store (`vc_object_store`), which are
    not used here: where they are not installed, empty modules take their place. Returns the folder with the code."""
    code = os.path.join(os.path.abspath(folder), "spiral-fitting")
    if not os.path.exists(os.path.join(code, "fit_spiral.py")):
        raise SystemExit("%s is no checkout of ScrollPrize/villa: it has no spiral-fitting/fit_spiral.py" % folder)
    if code not in sys.path:
        sys.path.insert(0, code)
    if "wandb" not in sys.modules and importlib.util.find_spec("wandb") is None:
        sys.modules["wandb"] = ModuleType("wandb")
        sys.modules["wandb"].run = None                # no run: nothing is logged
    if "vc_object_store" not in sys.modules and importlib.util.find_spec("vc_object_store") is None:
        store, selected = ModuleType("vc_object_store"), ModuleType("vc_object_store.selected")
        store.__path__, store.selected = [], selected
        selected.SelectedObject, selected.SelectedRecord = type("SelectedObject", (), {}), type("SelectedRecord", (), {})
        sys.modules.update({"vc_object_store": store, "vc_object_store.selected": selected})
    return code


# ---- what goes in ----------------------------------------------------------------------------------------------------------

def settings(code, z, steps, seed, sense, more=None):
    """villa's settings for this window, all of them, and those that were set here: preset, our changes (see the top), `more`"""
    from config import Config
    from spiral_helpers import scale_and_split_counts

    ours = json.load(open(os.path.join(code, PRESET)))
    ours.update(z_begin=int(z[0]), z_end=int(z[1]), spiral_outward_sense=sense, input_use_normals=False,
                input_use_gradient_magnitude=False, loss_weight_shell_outer=0.0, optimizer_num_training_steps=int(steps),
                optimizer_random_seed=int(seed))
    ours.update(more or {})
    config = Config(ours).as_dict()
    scale_and_split_counts(config, config["z_begin"], config["z_end"], COUNTS, world_size=1)
    return config, ours


def edge_points(path, centre, z_min, z_max, n=1440):
    """The outer edge of the papyrus as a dense cloud of points, in every slice and n directions, as villa takes a shell. The file
    holds the radius `r` (blocks, angles) at the slices `z` and the angles `theta`; beyond the first and the last block their
    radius goes on. Returns the points and the largest radius of the file."""
    q = np.load(path)
    z, theta, r = q["z"], q["theta"], q["r"]
    zs, fine = np.arange(int(z_min), int(z_max) + 1, dtype=float), (np.arange(n) + .5) * TURN / n
    by_slice = np.stack([np.interp(zs, z, r[:, j]) for j in range(r.shape[1])], -1)
    around = np.r_[theta - TURN, theta, theta + TURN]
    dense = np.stack([np.interp(fine, around, np.tile(v, 3)) for v in by_slice])
    c = centre(zs)
    y, x = c[:, :1] + dense * np.sin(fine), c[:, 1:] + dense * np.cos(fine)
    return np.stack([np.repeat(zs[:, None], n, 1), y, x], -1).reshape(-1, 3).astype(np.float32), r.max()


def only_edge(points):
    """what villa's fitter wants to find in an object store: no evidence at all, and the edge as the outer shell"""
    return SimpleNamespace(patches={}, point_collections={}, fibers={}, fiber_links=[], patch_overlaps={}, tracks=None,
                           manifest=None, digest=None, report=lambda: [],
                           outer_shell=SimpleNamespace(valid_zyxs=torch.from_numpy(points)))


def normal_volume(path, device):
    """The normals of the CT in the form of villa's Lasagna volume: nx and ny as bytes around 128 with nz >= 0, and 0 where
    nothing was measured. The file holds `normal` (3, Z, Y, X), 127 times the unit normal in z, y, x; `coherence` (Z, Y, X),
    0 = not measured; `lo`, the voxel z, y, x of the first cell; `cell`, voxels per cell."""
    q = np.load(path)
    n, cell = q["normal"], int(q["cell"])
    n = n.astype(np.float32) * np.where(n[:1] < 0, -1, 1)
    xy = np.clip(np.round(n[[2, 1]] + 128), 1, 255).astype(np.uint8)
    xy[:, q["coherence"] == 0] = 0
    density = np.zeros_like(xy[:1])                    # the third channel of such a volume, not used here
    z, y, x = (int(v) // cell for v in q["lo"])
    return dict(backend="dense_test", volume=torch.from_numpy(np.concatenate([xy, density])).to(device), shape=xy.shape[1:],
                z_origin=z, y_origin=y, x_origin=x, lasagna_scale=cell)


def with_direction_loss(ray_losses, volume):
    """villa's function of the two ray losses, with villa's direction loss on `volume` added to the relative one"""
    from losses import iter_lasagna_losses

    def both(transform, dr, store, shell_map, config, z_begin, z_end, *, generator=None, with_metrics=True):
        loss, metrics = ray_losses(transform, dr, store, shell_map, config, z_begin, z_end, generator=generator,
                                   with_metrics=with_metrics)
        with torch.no_grad():                          # how far out the crossings lie, in windings
            s = transform(store.sample_adjacent(4096, generator=generator)["points"].reshape(-1, 3))
            r = torch.linalg.norm(s[:, 1:], dim=1) / dr
            reach = float(torch.quantile(r[torch.isfinite(r)].float(), .995))
        [(_, direction)] = iter_lasagna_losses(transform, dr, volume, reach, DIRECTION_POINTS, compute_spacing=False,
                                               compute_normals=True, cfg=config, z_begin=z_begin, z_end=z_end)
        # step() multiplies this entry by loss_weight_dense_spacing
        k = "dense_spacing_winding_model_relative"
        loss[k] = loss[k] + DIRECTION_WEIGHT * direction / float(config["loss_weight_dense_spacing"])
        if with_metrics:
            metrics["direction"] = float(direction.item())
        return loss, metrics

    return both


# ---- what comes out --------------------------------------------------------------------------------------------------------

def number_in_spiral(spiral, dr, zyx, centre, sense):
    """Winding number of points zyx whose places in spiral space are known: r / dr - theta / 2 pi, a whole number on the sheets.
    theta is taken on the branch nearest to the angle in the scan. So the number jumps by one at a fixed place, however the
    transform turns: at angle pi for an ACW scroll, as in make_key.py, and at angle 0 for a CW one."""
    from sample_spiral import get_theta

    theta = get_theta(spiral[..., 1:])[0].double().cpu().numpy()
    r = (torch.linalg.norm(spiral[..., 1:], dim=-1).double() / float(dr)).cpu().numpy()
    d = zyx[:, 1:].astype(np.float64) - centre(zyx[:, 0].astype(np.float64))
    t = np.arctan2(d[:, 0], d[:, 1])
    seen = np.mod(t, TURN) if sense == "CW" else np.mod(np.pi - t, TURN)
    return r - (theta + TURN * np.round((seen - theta) / TURN)) / TURN


@torch.no_grad()
def winding_numbers(transform, dr, zyx, centre, sense, device, batch=200_000):
    """winding number of points (n, 3) in z, y, x"""
    zyx = np.asarray(zyx)
    out = np.empty(len(zyx))
    for a in range(0, len(zyx), batch):
        p = zyx[a:a + batch]
        s = transform(torch.as_tensor(p, dtype=torch.float32, device=device))
        out[a:a + batch] = number_in_spiral(s, dr, p, centre, sense)
    return out


def save_transform(path, ctx, step):
    z = np.arange(ctx.z_begin - 400, ctx.z_end + 401, dtype=float)
    torch.save(dict(version=1, step=step, sense=ctx.spiral_outward_sense, config=dict(ctx.config),
                    model={k: v.detach().cpu() for k, v in ctx.spiral_and_transform.state_dict().items()},
                    umbilicus_zyx=ctx.umbilicus_zyx.cpu(), flow_min_zyx=ctx.flow_min_corner_spiral_zyx.cpu(),
                    flow_max_zyx=ctx.flow_max_corner_spiral_zyx.cpu(), axis_z=torch.from_numpy(z),
                    axis_yx=torch.from_numpy(np.asarray(ctx.umbilicus(z))), rays=ctx.winding_inference.fingerprint), path)


class FittedSpiral:
    """The transform of a finished fit, built again with villa's own class.

        spiral = FittedSpiral("fit_field/transform.pt", villa="villa")       # device="cuda" is faster
        w = spiral.winding(zyx)                                               # points (n, 3) in z, y, x -> winding number
        zyx = spiral.points(w, theta, z)                                      # and back: places on winding w
    """

    def __init__(self, path, villa, device="cpu"):
        open_villa(villa)
        from transforms import SpiralAndTransform

        q = torch.load(path, map_location="cpu", weights_only=True)
        config, self.sense, self.device = q["config"], q["sense"], torch.device(device)
        on = lambda k: q[k].to(self.device)
        self.model = SpiralAndTransform(
            flow_integration_steps=config["model_num_flow_integration_steps"],
            flow_integration_solver=config["model_flow_integration_solver"], umbilicus_zyx=on("umbilicus_zyx"),
            flow_min_corner_zyx=on("flow_min_zyx"), flow_max_corner_zyx=on("flow_max_zyx"), config=config,
            spiral_outward_sense=self.sense).to(self.device)
        self.model.load_state_dict(q["model"])
        self.model.eval()
        with torch.no_grad():
            self.to_spiral = self.model.get_slice_to_spiral_transform()
            self.dr = float(self.model.get_dr_per_winding())
        z, yx = q["axis_z"].numpy(), q["axis_yx"].numpy()
        self.centre = lambda at: np.stack([np.interp(at, z, yx[:, 0]), np.interp(at, z, yx[:, 1])], -1)

    def winding(self, zyx, batch=200_000):
        """winding number of points (n, 3) in z, y, x; whole numbers lie on the sheets of the spiral"""
        return winding_numbers(self.to_spiral, self.dr, zyx, self.centre, self.sense, self.device, batch)

    @torch.no_grad()
    def points(self, w, theta, z, batch=400_000):
        """places (n, 3) in z, y, x on winding w, at the angles theta (0 to 2 pi) and the heights z of the straight spiral"""
        theta, z = (torch.as_tensor(np.asarray(v, np.float32), device=self.device) for v in (theta, z))
        r = (w + theta / TURN) * self.dr
        x = torch.stack([z, torch.sin(theta) * r, torch.cos(theta) * r], -1)
        return torch.cat([self.to_spiral.inv(x[a:a + batch]) for a in range(0, len(x), batch)]).cpu().numpy()


# ---- the fit ---------------------------------------------------------------------------------------------------------------

def fit(a):
    start = time.time()
    names = ["watch_" + os.path.splitext(os.path.basename(f))[0] for f in a.watch]
    if len(set(names)) < len(names):
        raise SystemExit("two files of --watch have the same name")
    watched = [np.load(f)["zyx"] for f in a.watch]
    code = open_villa(a.villa)
    os.makedirs(a.out, exist_ok=True)
    history = os.path.join(os.path.abspath(a.out), "history.jsonl")
    if os.path.exists(history):
        os.remove(history)                             # villa appends to it
    os.environ["FIT_SPIRAL_METRICS_HISTORY"] = history
    if a.device:
        os.environ["FIT_SPIRAL_DEVICE"] = a.device
    import fit_spiral
    from config import FitConfig
    from fit_session import ScrollSpec, SpiralInputPaths
    from umbilicus import json_umbilicus_z_to_yx

    config, ours = settings(code, a.z, a.steps, a.seed, a.sense, a.settings)
    centre = json_umbilicus_z_to_yx(a.umbilicus, coordinate_scale=1.0)
    margin, bound = config["model_flow_bounds_z_margin"], config["model_flow_bounds_radius"]
    edge, r_max = edge_points(a.edge, centre, config["z_begin"] - margin, config["z_end"] + margin)
    if r_max > bound:
        print("note: the papyrus reaches %.0f voxels from the axis, villa's flow field %d (model_flow_bounds_radius); further "
              "out its last value is used" % (r_max, bound))
    ctx = fit_spiral.FitContext(
        FitConfig(config), scroll=ScrollSpec(name=a.name, voxel_size_um=a.voxel, spiral_outward_sense=a.sense),
        paths=SpiralInputPaths(umbilicus=os.path.abspath(a.umbilicus), winding_inference=os.path.abspath(a.rays)),
        run_dir=os.path.abspath(a.out), object_store_inputs=only_edge(edge), build_lasagna_packs=False)
    print("%s, torch %s, Python %s: %d steps, per step %d pairs far apart and %d neighbours" % (
        ctx.device, torch.__version__, platform.python_version(), a.steps, config["sample_count_winding_model_relative_pairs"],
        config["sample_count_winding_model_density_pairs"]))
    ctx.check_cuda_ready()
    ctx.load_host_inputs()
    ctx.prepare_output()
    ctx.build_device_state()
    ready = time.time()
    if ctx.device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()

    seen = dict(steps=[], W=[], dr=[], seconds=[])

    def look(step, seconds):
        """winding numbers of the watched points now; no random number is drawn, so the fit does not notice"""
        ctx._bind_transform_to_current_parameters()
        W = winding_numbers(ctx.slice_to_spiral_transform, ctx.dr_per_winding, np.concatenate(watched), centre, a.sense,
                            ctx.device)
        seen["steps"].append(step)
        seen["W"].append(W.astype(np.float32))
        seen["dr"].append(float(ctx.dr_per_winding))
        seen["seconds"].append(seconds)

    looks = {0, a.steps, *range(a.every, a.steps, a.every), *a.also_at} if watched else set()
    if watched:
        look(0, 0.)
    ray_losses = fit_spiral.get_winding_inference_losses
    if a.normals:                                      # step() looks the function up by this name
        fit_spiral.get_winding_inference_losses = with_direction_loss(ray_losses, normal_volume(a.normals, ctx.device))
    begin, looking, done = time.time(), 0., a.steps
    try:
        for i in range(a.steps):
            loss, losses, metrics, shell_metrics = ctx.step(i)
            ctx.log_step_metrics(i, loss, losses, metrics, shell_metrics)
            if i + 1 in looks:
                t = time.time()
                look(i + 1, t - begin - looking)
                looking += time.time() - t
            if a.max_minutes and i % 50 == 0 and time.time() - start > 60 * a.max_minutes:
                done = i + 1
                print("STOPPED after step %d of %d: --max-minutes %g is over. This fit is not finished." % (
                    done, a.steps, a.max_minutes))
                break
    finally:
        fit_spiral.get_winding_inference_losses = ray_losses
    if ctx.device.type == "cuda":
        torch.cuda.synchronize()
    seconds = time.time() - begin - looking
    if watched and seen["steps"][-1] != done:
        look(done, seconds)

    ctx._bind_transform_to_current_parameters()
    save_transform(os.path.join(a.out, "transform.pt"), ctx, done)
    if a.checkpoint:
        ctx.save_checkpoint(os.path.join(a.out, "checkpoint_fitted.ckpt"), done)
    if watched:
        W, first = np.stack(seen["W"]), np.cumsum([0] + [len(p) for p in watched])
        for name, i, j in zip(names, first, first[1:]):
            np.savez(os.path.join(a.out, name + ".npz"), W=W[-1, i:j], W_steps=W[:, i:j], steps=np.array(seen["steps"]),
                     dr=np.array(seen["dr"]), seconds=np.array(seen["seconds"]))
    report = dict(arguments=vars(a), settings=ours, steps=done, dr=float(ctx.dr_per_winding),
                  losses={k: float(v) for k, v in losses.items()}, steps_with_bad_gradients=int(ctx.nonfinite_grad_steps.item()),
                  seconds_before=round(ready - start, 1), seconds_fit=round(seconds, 1), rays=ctx.winding_inference.fingerprint,
                  torch=torch.__version__, python=platform.python_version())
    if ctx.device.type == "cuda":
        report.update(gpu=torch.cuda.get_device_name(), gpu_peak_MiB=round(torch.cuda.max_memory_allocated() / 2 ** 20))
    json.dump(report, open(os.path.join(a.out, "fit.json"), "w"), indent=1)
    print("%s: %d steps in %.0f s, %.3f voxels per winding" % (a.out, done, seconds, report["dr"]))
    ctx.close()


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("--villa", required=True, help="folder with a checkout of ScrollPrize/villa")
    q.add_argument("--rays", required=True, help="ray store (window_inputs.py rays, or winding_inference of pelurus inputs)")
    q.add_argument("--umbilicus", required=True, help="umbilicus.json, in the voxels of the rays")
    q.add_argument("--edge", required=True, help="outer edge of the papyrus (window_inputs.py edge)")
    q.add_argument("--normals", help="normals from the CT (window_inputs.py normals); without them no direction loss")
    q.add_argument("--out", required=True, help="folder for the result")
    q.add_argument("--z", type=int, nargs=2, default=(6144, 6336), metavar=("Z0", "Z1"), help="slices (default 6144 6336)")
    q.add_argument("--steps", type=int, default=3000, help="default 3000")
    q.add_argument("--seed", type=int, default=1, help="default 1")
    q.add_argument("--sense", default="ACW", choices=("CW", "ACW"), help="villa's spiral_outward_sense (default ACW: PHerc. 139)")
    q.add_argument("--watch", nargs="+", default=[], metavar="POINTS.npz", help="files with an array zyx, see above")
    q.add_argument("--every", type=int, default=500, help="steps between two looks at the watched points (default 500)")
    q.add_argument("--also-at", type=int, nargs="+", default=[], metavar="STEP", help="more steps at which to look")
    q.add_argument("--max-minutes", type=float, default=15., help="stop the fit after this time, 0 = never (default 15)")
    q.add_argument("--settings", type=json.loads, default={}, metavar="JSON",
                   help="more settings of villa's config.py; samples per step are still scaled with the length of the window")
    q.add_argument("--checkpoint", action="store_true", help="save villa's own checkpoint too (large)")
    q.add_argument("--device", default="", help="cuda, mps or cpu (default: villa chooses)")
    q.add_argument("--name", default="PHerc0139", help="name of the scroll in villa's records")
    q.add_argument("--voxel", type=float, default=9.362, help="size of a voxel in microns, for villa's records")
    sys.stdout.reconfigure(line_buffering=True)
    fit(q.parse_args())


if __name__ == "__main__":
    main()
