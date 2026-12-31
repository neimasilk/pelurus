# Usage

## What you need

- **A masked scan** as zarr v2 with 8 bit values, on disk or in the open data bucket. Every voxel above 0 counts as papyrus,
  except the air around the roll, which `solve` finds by its grey value.
- **The network's code**: `git clone https://github.com/ScrollPrize/villa`, then
  `git -C villa checkout c8f498097390750cf514c4029281f332ed863a15`. All our readings are from this commit. `pelurus read`
  also takes the network from newer checkouts, in which its folder is called `wsm` (from `f1fe84e` of 31 December 2026 on): on 40 tiles of PHerc. 332 it gave the same phase, to five decimals.
- **Its weights**: `winding_surface_model_v3.pt` from https://huggingface.co/scrollprize/winding_surface_model_v3.
  The newer [v4](https://huggingface.co/scrollprize/winding_surface_model_v4) of 31 December 2026 is built differently (it also looks at a cube twice as wide), and `read` does not take it.
  [`evaluation/read_v4.py`](../evaluation/read_v4.py) makes the same kind of reading with it, without `--enlarge` and `--part`; we have [tried it on one block](RESULTS.md#the-teams-newer-model-on-one-block).
- **The scroll's `umbilicus.json`** (`{"control_points": [{"z", "y", "x"}, ...]}`), as for villa's fitter. The team's are in the
  open data bucket under `SCROLL/representations/umbilicus/`, each in level-0 voxels of the scan in its name. For scrolls that have none there,
  [vesuvius-auto-umbilicus](https://github.com/laoniandisko/vesuvius-auto-umbilicus) has published axes made by a program; we used its three for PHerc. 1545, 1218 and 1447.
- This package: `pip install ".[model]"` in its folder. A graphics card is advised; `--device cpu` works everywhere.

The blocks below are for bash. On a Mac type `bash` first, or in zsh `setopt shwordsplit interactivecomments`.

## Units

Every coordinate and length is in voxels of the pyramid level that was read. With `--level 2`, `--z 3000 3400` means level-2
slices, and an umbilicus in level-0 voxels needs `--umbilicus-scale 0.25` (villa's `coordinate_scale`). The defaults suit
voxels of about 9 microns: level 0 of the 9 micron scans, level 2 of the 2.4 micron ones.

## Winding sense

- `CW`: along a sheet the radius grows with `atan2(y - yc, x - xc)`. In a slice image with y downwards, following the sheet
  outwards turns clockwise.
- `ACW`: it shrinks.

Villa derives the sense from the volume's catalogue entry: CW when `z_direction_is_top_to_bottom` and
`left_handed_coordinates` are equal, ACW when they differ. For some scans one of the two is empty (PHerc. 332, which is ACW, and
PHerc. 1451, which is CW); there villa wants the sense by hand. A wrong sense still gives a field: on our synthetic block the
mean coherence was 0.79 instead of 0.94. If you are unsure, solve a short block with both senses and keep the one with the
higher coherence.

## Example: 192 slices of PHerc. 139

The axis of this scan has to be made first. The team's file for PHerc. 139 belongs to the 2.4 µm scan, which lies turned by
180°: step 0 of [evaluation/README.md](../evaluation/README.md#one-window-from-the-ct-tiles-to-the-score) carries it over.
Scaling the file is not enough, and `solve` cannot see a wrong axis: it only gives wrong numbers.

```bash
V=PHerc0139/volumes/20250728140407-9.362um-1.2m-113keV-masked.zarr
NET="--villa villa --weights winding_surface_model_v3.pt"

pelurus read $V native --z 5904 6096 $NET
pelurus read $V enlarged --z 5904 6096 $NET --enlarge 1.5
pelurus solve native native.npz --umbilicus umbilicus.json --sense ACW
pelurus solve enlarged enlarged.npz --umbilicus umbilicus.json --sense ACW
pelurus choose native.npz enlarged.npz
pelurus inputs native.npz --z 5904 6096 --out inputs
pelurus surfaces native.npz --out surfaces
```

- `read` runs the network and stores about 1 MB per tile. After an interruption, give the same command again. An enlarged
  reading also stores the scan at its own size, which `solve` needs.
- `solve` prints the slices it covers, the number of cells and the mean coherence.
- `choose` ranks the fields by how well they fit the scan; go on with the first. All must be of the same slices. We have tested this
  rule for `--price`, not for `--enlarge`: there we know two scrolls, and we had seen both when we wrote the rule.
- `inputs` and `surfaces` want a new folder, and need no umbilicus: the field holds it. Both first take out the slow drift of the
  count against the sheets, which `solve` has measured in the scan (see METHOD.md). `--not-aligned` leaves it in.
  The [released fields](https://huggingface.co/datasets/neimasilk/pelurus-fields) hold the drift as `solve` measured it before we [changed that step](METHOD.md#taking-out-the-drift); in one block of PHerc. 332 it had put part of the roll a whole winding off.
  No message warns of such an error. If you have marks or lines in the block, try both.
- `inputs` drops patches and cuts rays where the count and the scan agree too little: where the coherence, between 0 and 1, is below
  `--confidence`. We chose the default, 0.1, on PHerc. 332. On a soft scan it takes a lot away, in our window of PHerc. 1545 half of all
  crossings, so try a smaller value there. We have not tested what that does to a fit: of our fits of Grand Prize windows only
  those with the ready-made input from villa's sheet graph had this cut, and their patches differ from the others' as well.
- `solve native native.npz --price 0.5 1 ...`, with the prices after the two names, solves the same readings with both prices. The field that fits the scan better gets the name that you gave; the other stays
  beside it, as `native_price1.npz` or `native_price0.5.npz`. It takes twice the time.

`inputs` and `surfaces` print a line such as `winding number = W + 12`. It is an estimate: the windings between 230 and 575 voxels from the axis
(`--core`) are continued inwards to it. `inputs` also leaves out all ray crossings, patches and numbers closer to the axis than `--core` (`surfaces` does not), so
the fitter gets nothing from us there. The three values behind the number show how far the places disagree. On a perfect spiral they
are equal. On a slab of PHerc. 139 with an empty middle they spanned 18: such a number is a guess. An error here moves all
numbers alike. If you know the right one, set it with `--shift`.

For a fit that uses `abs_winding.json`, `--shift start` can be the better choice. villa's fitter starts from a spiral of 16
voxels per winding and has to bend it until the absolute numbers agree. `start` takes the number that asks the least of it. For
the enlarged field of PHerc. 332 it says W + 57, and the estimate near the axis W + 53. (Our own fit there was given 58;
[RULES](RULES.md), 23:45, says why.) `surfaces` follows the estimate near the axis unless told otherwise. For names that agree with the numbers of `inputs`
give it the same `--shift N`, the `shift` in `inputs/pelurus.json`.

Surfaces are named by winding number (`w012`) and follow the sheet through its folds, with nodes 4 voxels apart (`--step`).
`--settle` reads the scan once more and moves every node onto the middle of its sheet ([what it does](METHOD.md#what-comes-out)). We advise
it for everything that is to show papyrus, a rendering for example. It works for `surfaces` and for the patches of `inputs`, finds the scan
where `read` found it (or at `--volume`), and needs main memory: 16 GB for 1,500 slices of PHerc. 125, 86 windings with nodes 4 voxels apart.

Surfaces are in voxels of the level that was read. VC3D wants the full-size voxels of the scan, so for a field of level 2, like the README's example, add
`--level0`. `--columns 2880` cuts them along rays from the axis instead, at equal angles (not together with `--settle`). That is quicker and is what we did for
our fibre tests, but it loses sheets that fold back. `--transform transform.json` writes them in level-0 voxels of another scan, the one that file belongs to.

## Tied to the predicted sheets

For most scans the team has published where its surface model sees a sheet. Give that to `solve` and the count is tied to those sheets,
instead of being aligned to the scan itself. It is meant for soft scans, like those of most Grand Prize scrolls, where the sheets hardly
stand out. `solve` prints how well the scan agrees with the count: 0.14 to 0.18 in our windows of PHerc. 125, 1545, 1203 and 1218, 0.28 to 0.43
on PHerc. 139, 332 and 1447. On a sharp scan the tie moves the surfaces closer to the predicted faces and does not make the count better
([what it does](METHOD.md#tying-the-tiles-to-the-predicted-sheets), [what it changes](RESULTS.md#tied-to-the-predicted-sheets-what---anchor-changes)):

```bash
P=PHerc0139/representations/predictions/surfaces/20250728140407-surface-20260413222639-surface-m7-L0-th0.2.zarr
pelurus solve native native.npz --umbilicus umbilicus.json --sense ACW --anchor $P
```

- The files are in the open data bucket, under `SCROLL/representations/predictions/surfaces/`. The name begins with the date stamp of the scan it
  was made on; if that is another one than the scan that was read, `solve` stops. The name also says at which level of the scan the
  prediction begins: `L0`, or `L2` for most of the 2.4 micron scans. `solve` takes the right level by itself. We found none for the 2.4 micron
  scan of PHerc. 1667.
- For 1,500 slices of PHerc. 125 it downloads 0.4 GB and takes 4 minutes on a T4. It needs about 30 bytes of main memory a cell, 10 GB there.
- Before it solves, it prints how many tiles find a sheet and how well they agree. If that is too little it says so, and the field is aligned
  to the scan, as without `--anchor`.
- It needs 4 GB on the card for 1,500 slices of 86 windings, in proportion to both, beside 4 bytes a cell. With less, the processor does that
  step, which is slow.
- The coherence that `solve` prints and stores is that of the field before it was tied. It says how clearly the count shows in the scan, not
  whether the tie is right.
- In a tied field no drift is left to take out, so `--not-aligned` changes nothing.
- **For the rays of villa's fitter take the field without `--anchor`.** Where two neighbouring sheets got the same number, a ray through a tied field is cut: at
  13 % of the steps on PHerc. 1545. On PHerc. 125 villa's own loss for rays was 0.186 through the field aligned to the scan and 0.221 through the tied one, held
  against max-unroll's surfaces ([RULES.md](RULES.md), 30 December, 04:17). `pelurus inputs` takes everything from one field. So solve the reading a second time
  without `--anchor`, run `inputs` on that field too (on a soft scan with a small `--confidence`, see above), and put its `winding_inference/` in place of the first
  one. Patches, turn numbers and surfaces come from the tied field. The fitter compares crossings of one ray only, so the two numberings need not agree. (On a scroll that turns clockwise they differ by one on half of the circle even when both come from one field, because they begin a turn on opposite sides of the axis.)

## Several graphics cards

Each card takes one part, counted from 1. All write to the same folder. Use this in place of the `read` above: a reading that one card has begun cannot be
continued by two.

```bash
pelurus read $V native --z 5904 6096 $NET --device cuda:0 --part 1/2 &
pelurus read $V native --z 5904 6096 $NET --device cuda:1 --part 2/2
wait
```

`solve` warns if one of the parts has not ended.

## Long scrolls

Read the whole range and solve it at once: `solve` without `--z` takes everything that was read. A cell of 8 x 4 x 4 voxels
needs 4 bytes on the graphics card, beside about 5 GB of working space, and up to 22 bytes in main memory. What fits on the
card besides goes there and makes it faster; `solve` prints where it put what. 1,500 slices of PHercParis4 are 0.4 billion
cells, the whole of PHerc. 332 is about as much.

`inputs` and `surfaces` hold every field they are given on the card, with 11 bytes a cell, and need up to 2 GB beside that for a
wide scroll: about 5.5 GB for the whole of PHerc. 332, about 8 GB for 1,500 slices of PHerc. 800. If that is too much, add
`--device cpu`; they then take 13 bytes a cell of main memory.

If that is still too much, solve blocks. They are worse than one solve, most of all near the axis (see METHOD.md). `solve`
uses only tiles that lie wholly in its `--z`, so neighbouring blocks must share whole layers of tiles. An overlap of 480
slices always holds at least two:

```bash
pelurus solve native a.npz --z 0 2400 --umbilicus umbilicus.json --sense ACW
pelurus solve native b.npz --z 1920 4320 --umbilicus umbilicus.json --sense ACW
pelurus inputs a.npz b.npz --z 0 4320 --out inputs
```

Joining prints how many places in the overlap agree on the number. A low share means that one block is wrong there.

What it takes, measured: the block of the README, 400 slices of PHerc. 332 in 593 tiles, as the Colab notebook on an ordinary T4 machine (2 processor cores, 13 GB of
memory). It took 58 seconds to install, 655 to read, 97 to solve, 11 for the picture and 301 for `inputs` and `surfaces --settle`; on one with 8 cores
76, 681, 94, 11 and 245. Both times the example used at most 5 GB of main memory and 12 GB on the card, and downloaded 10 GB. `read` downloads 4.7 GB for this block, and 49, 59 and 91 GB for 1,500 slices of PHerc. 1545, 1203 and 813:
the 9 micron scans are stored uncompressed, and `read` fetches the tiles in groups that overlap. On a T4 with 8 processor cores, 1,632 slices each:

| | tiles read | `read` | `solve` |
|---|---|---|---|
| PHerc. 1545 | 5,100 | 2.2 hours | 29 minutes |
| PHerc. 1203 | 6,255 | 2.8 hours | 27 minutes |
| PHerc. 826 | 6,990 | 2.9 hours | 29 minutes |

## With villa's own field

villa's `infer_volume.py` writes a dense field from the same model, and `sheet_graph_sync.py` gives it better whole turns. `pelurus import`
makes a field file of the latter, so `inputs` and `surfaces` work from there on as with ours. villa's two programs need more than ours:
its package `vc_reader`, which has to be compiled (`villa/vc_reader`), and its folder `villa/dinovol`.

```bash
S3=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com
V=PHerc0139/volumes/20250728140407-9.362um-1.2m-113keV-masked.zarr
export PYTHONPATH=$PWD/villa/vesuvius/src:$PWD/villa/dinovol
A=vesuvius.neural_tracing.winding_models.atlas_surface
python -m $A.infer_volume --ckpt winding_surface_model_v3.pt --volume $S3/$V --volume-scale 0 --z-range 5904 7104 \
    --umbilicus-json umbilicus.json --no-tifxyz --keep-scratch --merge-workers 1 --out run
ln -s scratch/phase_tiles run/phase_tiles_saved
python -m $A.sheet_graph_sync --infer-dir run --out-phase-zarr run/graph --workers 4
pelurus import run/graph villa.npz --umbilicus run/phase_sync.json --sense ACW --ct run/ct
pelurus inputs villa.npz --z 5904 7104 --out inputs
```

- **Try both signs.** The sheet graph fits a phase that grows outwards on an ACW scroll, or inwards on a CW one, and the first
  program does not see to that ([what it cost](RESULTS.md#villas-own-dense-field)). `python PATH_TO_PELURUS/evaluation/turn_signs.py run turned`, from a checkout of this repository (pip does not install it), turns
  the sign of every tile and prints the command for the second run. Import the graph whose last `E=` is lower. An open pull request, [villa #3241](https://github.com/ScrollPrize/villa/pull/3241) (31 December), tries both signs and keeps that graph by itself; we have not run it. `import` warns if the
  count does not close around the axis.
- Each `--merge-workers` needs about 20 GB of memory after the reading; villa's default is 8. [villa #3163](https://github.com/ScrollPrize/villa/pull/3163),
  still open, needs half of that.
- Give the axis with `--umbilicus-json`. With `--umbilicus-yx` the graph does not get to know it. `run/phase_sync.json` holds the axis
  that villa used, and `import` needs exactly that one: 2 voxels of difference already cost the turns beside the cut.
- Leave out `--sheet-graph-phase`: at commit `c8f4980` it stops with an error after the reading, and the line that does it is still there at `f1fe84e` (villa #3241 repairs it).
- From commit `f1fe84e` (31 December 2026) on, the folder `atlas_surface` is called `wsm`: then `A=vesuvius.neural_tracing.winding_models.wsm`, and write `wsm` for `atlas_surface` in the command that `turn_signs.py` prints, too. We have not run it there;
  `sheet_graph_sync.py` is the same there but for one import line, so `pelurus import` should take its field as before. `infer_volume.py` there reads every tile in
  three orientations by default; `--tta none` gives the single reading that we used.
- If the graph has been run without `--out-phase-zarr`, it has put its phase in the place of the first program's: then `pelurus import run --graph`.
- `--ct` is a folder that is filled with the scan of these slices, for the papyrus, the coherence and the drift.
- The phase of `infer_volume.py` itself can be imported too: `import run`, with `--cut` if you gave it a `--branch-cut-angle-deg`. But on
  our two blocks its turns did not close around the axis, so it is hardly fit for `inputs` or `surfaces`.
- We have tried this on two blocks of PHerc. 139 and on one window each of PHerc. 1545 and 1203 (139 and 1545 are ACW scrolls, 1203 is a CW one) and on made-up scrolls of both senses.
- **Carried on into the fitter, this field gave the best fit that we know of by ATLAS-15k on PHerc. 1545:** 81 % of the area of these patches on one winding (ATLAS-30K: 85; the ready-made input below has 79 and 87), 75 with our own count ([one fit, one seed, on another card than ours](RESULTS.md#villas-spiral-fitter-in-these-windows)). sheetvote's own fit there has 74 (ATLAS-30K: 78), from an older villa and with about five times as many patches, which is no paired comparison. For the fit with 81, [sheetvote](https://github.com/samvsnvsn/sheetvote) numbered its patches with the surfaces: `pelurus surfaces villa.npz --z 8000 9500 --step 10 --not-aligned --out windings`, then `sheetvote spiral PHerc1545 --z 8000 9500 --patches --windings windings --out spiral`. Rays and shell came from the same field: the rays by the version of `pelurus inputs` of 28 December, which did not yet cut any ray, the shell by a script of ours, as in our own arm. The exact inputs and settings are in the dataset, `fit_inputs/as_fitted/PHerc1545_z8000_villas_sheet_graph.tar.gz`. On PHerc. 1203 the same recipe gave 83 % (ATLAS-30K: 92), 74 (90) with our own count; sheetvote's own fit there has 77 (93). Its inputs are in the same folder, `PHerc1203_z6000_villas_sheet_graph.tar.gz`.
- **Ready to download** for PHerc. 1545 and 1203: this field, its windings and what `pelurus inputs` makes of it, in `sheet_graph/` and `fit_inputs/` of the [dataset](https://huggingface.co/datasets/neimasilk/pelurus-fields). Fitted exactly as it is, beside the axis and the team's sheet normals that every fit here gets ([settings](../results/fitter/settings_nothing_but_the_graph.json)), the input of PHerc. 1545 gave 79 % ([compared](RESULTS.md#villas-spiral-fitter-in-these-windows)). The input of PHerc. 1203 has not been fitted yet.

## Into the spiral fitter

`inputs` writes `winding_inference/` (rays), `verified_patches/`, `abs_winding.json` and `outer_shell/`. The fitter takes no rays
without a shell. Ours is where the papyrus ends, 20 voxels further out. It is not a winding, so set `loss_weight_shell_outer` to
0, or use the team's shell where there is one. Do not get round the shell with `input_use_outer_shell: false`: the fitter then
leaves out the rays as well.

We ran the fitter at other commits of villa than the network (`c8f4980`). Give it a checkout of its own, `git -C villa worktree add ../villa_fit COMMIT`, and set up
there, as villa describes it, the `.venv` of the folder `spiral-fitting` and, for the later commits, `vc_object_ingest`.

**At villa commit `b2949598152da3426a36666df0556503deed3b29`** the fitter reads all four from the dataset folder: copy them
there. With its default settings it also wants Lasagna normals (`lasagna_inputs/`), which pelurus does not write.

**At later commits** it reads only the rays from there. Patches, turn numbers and the shell go through villa's `vc_object_ingest` first.
We ran this on 29 December at commit `b9f18a789` (28 December), with the inputs of the README's example:

```bash
V=20251211183505        # the scan; our files name it too, so it cannot be another one
S=0.25                  # stored coordinates per voxel of V: 1 for a field of level 0, 0.25 for one of level 2
NS=$(python3 -c 'import uuid; print(uuid.uuid4())')      # once for a dataset
ingest="vc_object_ingest --db dataset.vcobj --author $USER --derive-uuids $NS --volume-uuid $V --scale-factor $S"
patches=(); for p in inputs/verified_patches/*/; do patches+=(--surface "$p"); done
$ingest --renumber-point-ids "${patches[@]}" --point-collections inputs/abs_winding.json
$ingest --tag spiral-outer-shell --surface inputs/outer_shell

cp umbilicus.json inputs/       # the team's file, in voxels of V
cat > inputs/manifest.json <<END
{"schema_version": 1, "volume_uuid": "$V",
 "scroll": {"name": "PHerc0332", "voxel_size_um": 2.399, "spiral_outward_sense": "ACW"},
 "umbilicus": {"path": "umbilicus.json"}, "winding_inference": "winding_inference"}
END
export FIT_SPIRAL_OUT_DIR=$PWD/fit FIT_SPIRAL_CONFIG_OVERRIDES='{"z_begin": 3000, "z_end": 3400,
    "fit_volume_level": 2, "input_use_normals": false, "loss_weight_shell_outer": 0}'
villa_fit/spiral-fitting/.venv/bin/python villa_fit/spiral-fitting/fit_spiral.py --inputs inputs/manifest.json \
    --object-store dataset.vcobj --object-store-author $USER --cache cache
```

It took all 808 patches that `pelurus inputs` wrote there in that version (today it writes 894, as the notebook shows; of 347 of the 808 only the piece around the middle column) and the 792 turn numbers (720 of them at places that its
losses sample), the shell and the 16,885 rays, turned no ray round, and fitted 400 steps on a processor, with
`"optimizer_num_training_steps": 400` added; the default is 30,000. That shows that the files fit together, not how good the result is: our scored fits
all ran at older commits. In this version rays are the normal source for the distance between windings, so no setting is
needed for them. They are not rescaled: fit at the level of the field (`fit_volume_level`), and give `z_begin` and `z_end` in its voxels.
Without `input_use_normals: false` it also wants Lasagna normals.
