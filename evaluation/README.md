# Evaluation

How to get the numbers of [RESULTS.md](../docs/RESULTS.md). The scripts are tidied versions of the ones that we ran. They are not
part of the package. The top of each file says what it does and what it needs; [RULES.md](../docs/RULES.md) has the rules. The
blocks are for bash. On a Mac type `bash` first, or in zsh `setopt shwordsplit interactivecomments`.

Tests 1, 2, 4 and 5 and PHerc. 1218 came before the step that aligns the count to the sheets. Their recipes therefore say
`--not-aligned` or `aligned=False`. The fields of tests 1 to 5, 7 and 8, of PHerc. 800 and 1218 and of the first two readings of
PHerc. 125 also came before `pelurus solve` left out the air around the roll ([METHOD.md](../docs/METHOD.md#one-field)); the two fields of Scroll 1 for tests 9 and 10 did not. To get their
numbers add `--keep-air` to `pelurus solve`, as in the example below. For your own work leave all of this out.

Since 31 December 2026, 13:52, `pelurus solve` lines the count up with the scan by [another step](../docs/METHOD.md#taking-out-the-drift). The rows of RESULTS.md with an aligned count, and the rays of the fits that were lined up, were made with the
step before it. To get those numbers take the fields of the [dataset](https://huggingface.co/datasets/neimasilk/pelurus-fields), which hold what the old step found; a field that you solve yourself gives others. Rows that are not aligned, or tied with `--anchor`, are not touched by this.

| in RESULTS.md | scripts, in order |
|---|---|
| **1 and 2**, the means and slab by slab | `make_key.py` for every slab, then `score_key.py --empty-is-wrong` with one `--field` per row, `--z` with all slabs or with one |
| the same, verdicts | `score_key.py` on common points (without `--empty-is-wrong`), with `--sector 60` and `--sector 12`: the wider interval counts |
| the same, rows of villa's fitter | `window_inputs.py` (`edge`, `normals`, `rays`), then `fit_window.py --steps 10000`, once with `rays/model` and once with `rays/field` |
| the same, the price | fields of `pelurus solve --price 0.5` and `--price 1`: `score_key.py` for the gain, the lines [below](#the-windows-of-our-tests) for the CT coherence |
| **5 and 2b**, thick windows | `window_inputs.py`, `fit_window.py --steps 20000`, then `score_key.py` on the slabs inside the window, common points |
| 2c, hand fibres in those windows | `fit_surfaces.py` on both fits, the fibre ruler, `paired_fibres.py` |
| **3**, hand-drawn lines of PHerc. 332 | fields of `pelurus solve`, of which `pelurus choose` picks one, scored with the programs of [scrollturns](https://github.com/NikhilGogu/scrollturns) (commit `0d5a2c2`). `lines_332.py`, once as it is and once with `--not-aligned`, gives the same shares, but no intervals |
| the same, the model v4 on one block | `read_v4.py` and `pelurus read`, `pelurus solve` on both, `lines_332.py` with the 23 lines that are named in [pherc332_v4_block.json](../results/pherc332_v4_block.json) |
| **4 and 4b**, hand fibres | `pelurus surfaces --columns 2880 --not-aligned`, the fibre ruler, `paired_fibres.py`; for 4b with both blocks at once |
| **6**, windows of Grand Prize scrolls | [below](#the-windows-of-grand-prize-scrolls): `pelurus read`, `solve` and `surfaces`, `judge_windows.py judge` for each window and set, then `compare` with the tables of all windows for their mean |
| the same, neighbouring sheets | `neighbouring_sheets.py count` on the same surfaces, then `compare` |
| the same, the rays of our fits next to villa's sheet graph | `compare_rays.py` on the `winding_inference` of `fit_inputs/as_fitted/…_published_patches` and the fields in `sheet_graph/` of the dataset |
| villa's own dense field, not a numbered test | the commands [in USAGE.md](../docs/USAGE.md#with-villas-own-field), `turn_signs.py` for the other sign; scored like 1 and 4b. Our numbers were read from villa's files themselves; through `pelurus import` they differ a little |
| **10**, the marks of Scroll 1 | `pelurus surfaces PHercParis4_z9872_anchored.npz --z 9900 10900 --out windings`, with the field from the dataset (`PHercParis4_z9872.npz` for the row without `--anchor`), then `surfaces_at_marks.py points`, `score` and `compare` |
| **8**, the alignment step | `pelurus surfaces` on both blocks of PHerc. 139, once as it is and once with `--not-aligned`, then as in test 6; for `compare` both blocks in one table: `(cat low.csv; tail -n +2 high.csv) > both.csv` |

The fibre ruler is `score.py` of [spiral-fit-repair](https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair), unchanged. What the
scripts gave us, fibre by fibre and patch by patch, is in [results](../results).

## One window, from the CT tiles to the score

Slices 5904–6095 of PHerc. 139. Run this in the folder `evaluation` of a checkout of this repository, with the package installed and
`winding_surface_model_v3.pt` in that folder ([Try it](../README.md#try-it) has the commands for both). We used two versions of villa, commit `c8f4980` for the network and `9adb258d7` for the fitter,
and commit `3842f82` of spiral-fit-repair. The fits of PHerc. 332 and of the Grand Prize scrolls ran at villa `b294959`.

`umbilicus.json`, the centre line, is in voxels of this scan. It is the team's file for the 2.4 µm scan, of which
spiral-fit-repair has a copy, carried over with the matrix `start.matrix_xyz` in `pair.json` of the registration of the two.

```bash
git clone --filter=blob:none https://github.com/ScrollPrize/villa
git -C villa checkout c8f498097390750cf514c4029281f332ed863a15
git -C villa worktree add ../villa_fit 9adb258d7
git clone https://github.com/TAUIL-Abd-Elilah/spiral-fit-repair
git -C spiral-fit-repair checkout 3842f827aa9f30bc022fc6a98f9697b3b5e254e0

V=PHerc0139/volumes/20250728140407-9.362um-1.2m-113keV-masked.zarr
Z="--z 5904 6096"
U="--umbilicus umbilicus.json"

# 0. the centre line, moved into this scan
python -c "
import json
import numpy as np
M = np.array([[-0.2568999598633339, -0.009848551212184824, 0.0027887468725190474, 6679.642225658978],
              [0.00983381983622065, -0.2569118508206943, -0.0013990508191658783, 6690.834338204249],
              [0.0028402565952329677, -0.0012912764176693837, 0.25708486146711745, 623.1714004692167]])
points = json.load(open('spiral-fit-repair/umbilicus/PHerc0139.json'))['control_points']
moved = np.array([[p['x'], p['y'], p['z']] for p in points]) @ M[:, :3].T + M[:, 3]
json.dump({'control_points': [dict(z=z, y=y, x=x) for x, y, z in moved]}, open('umbilicus.json', 'w'))"

# 1. the key, from the published surfaces
python make_key.py $Z $U --out key_z5904.npz

# 2. the network reads the CT tiles, pelurus solves the field
pelurus read $V reading $Z --villa villa --weights winding_surface_model_v3.pt
pelurus solve reading field.npz $U --sense ACW --keep-air

# 3. what villa's fitter is given: edge and normals from the CT tiles, rays from the network and from the field
python window_inputs.py edge reading $Z $U --out edge.npz
python window_inputs.py normals reading $Z --out normals.npz
python window_inputs.py rays reading $Z $U --field field.npz --flat 33000 --tilted 29000 --out rays

# 4. villa's fitter, twice; only the rays differ
for r in model field; do
  python fit_window.py --villa villa_fit --rays rays/$r $U --edge edge.npz --normals normals.npz $Z --steps 10000 \
      --max-minutes 0 --watch key_z5904.npz --out fit_$r
done

# 5. the field itself at the points of the key
python -c "
import numpy as np
from pelurus.field import open_field
np.savez('ours_z5904.npz', W=open_field('field.npz', aligned=False)(np.load('key_z5904.npz')['zyx']))"

# 6. the score
python score_key.py --key "key_z{z}.npz" --z 5904 --field "pelurus=ours_z{z}.npz" \
    --field "fitter, model's rays=fit_model/watch_key_z{z}.npz" --field "fitter, our rays=fit_field/watch_key_z{z}.npz"
```

`fit_window.py` is made for a graphics card and needs the Python packages that villa's fitter imports; its first lines list them.

## The windows of our tests

The example solves the slab alone. In tests 1, 2, 2b, 4b and 5 **our fields are those of longer blocks**, and the numbers of a
slab were read from the field of the block around it. `pelurus solve` took everything that `pelurus read` had read:

| `pelurus read` | the field serves |
|---|---|
| `--z 4608 5808` | the slabs 4992 and 5376, the window 4896–5711, the lower block of test 4b |
| `--z 5904 6816` | the window 5904–6719 |
| `--z 6912 8112` | the slabs 7104 and 7488, the window 7056–7871, the upper block of test 4b |

**A slab** also has a reading of its own, `--z 4992 5184` and so on. As in the example, edge, normals, lines and the model's own
rays come from that one. Only `--field` and step 5 take the field of the block.

**A window of 816 slices** takes everything from the block. Only `pelurus read` gets the numbers of the table, because the last
tiles reach beyond the window; the other scripts get the window, such as `--z 5904 6720`. Leave out `--flat` and `--tilted`: the
defaults are for this size. `fit_window.py` gets `--steps 20000` and `--watch key_z5904.npz key_z6144.npz key_z6528.npz`, the
keys of all slabs inside.

`score_key.py` finds its files by `{z}`, which may stand in the name of a folder too. For the mean over the four slabs of test 2b
copy the `watch_key_*.npz` of both windows into one folder.

`pelurus choose` compares two fields over all their slices. The CT coherence in "The price" is the same mean over one slab:

```bash
python -c "
from pelurus.cli import compare
from pelurus.field import Field
fields = [Field(name, device='cpu') for name in ('block_half.npz', 'block_one.npz')]  # --price 0.5 and --price 1
a, b = (int(z - fields[0].lo[0]) // 8 for z in (4992, 5184))
fields[0].mask[:a] = fields[0].mask[b:] = False
print(compare(fields))"
```

It leaves out the cells whose coherence is 0, which our script counted. On the slab that we tuned on, this made it 0.0005 higher.

## The same window with hand fibres

The hand fibres of PHerc. 139 were drawn in the scan at 2.4 µm (`20260102150214`), so the surfaces are written in its voxels.
`transform.json` holds the matrix for that, from the team's registration of the two scans. The team has an older registration
too, some voxels off. So the first lines below write the matrix that we used.

The ruler wants heights in slices of that scan divided by 4. For slice `z` of our scan that is `(z - M[2][3]) / M[2][2] / 4`,
where `M` is the matrix: 5904 and 6096 become 5135.449 and 5322.135. `FIBRES.vcobj` is the team's
[store of hand-drawn fibres](https://dl.ash2txt.org/other/annotators/fibers_db/).

```bash
python -c "
import json
M = [[-0.25693257557787896, -0.009821996036116065, 0.00277797482155761, 6680.130891981582],
     [0.00980728396579931, -0.2569443285740256, -0.0014022618095395009, 6691.56194239951],
     [0.002829475473804913, -0.0012952030091215418, 0.25711642044224525, 622.3665747119849]]
scan = '20250728140407-9.362um-1.2m-113keV-masked.zarr'
json.dump({'fixed_volume': scan, 'transformation_matrix': M}, open('transform.json', 'w'))"

pelurus surfaces field.npz --z 5908 6092 --columns 2880 --not-aligned --transform transform.json --out surfaces_ours
for r in model field; do
  python fit_surfaces.py fit_$r/transform.pt surfaces_$r --villa villa_fit --z 5908 6092 --edge edge.npz \
      --transform transform.json
done
PYTHONPATH=spiral-fit-repair python -m spiralrepair.score FIBRES.vcobj spiral-fit-repair/umbilicus/PHerc0139.json \
    5135.449 5322.135 --unit 9.362 ours=surfaces_ours fit_model=surfaces_model fit_field=surfaces_field --out z5904.json
python paired_fibres.py z5904.json:ours z5904.json:fit_model z5904.json:fit_field
```

Several blocks at once: `python paired_fibres.py low.json+high.json:ours low.json+high.json:other`. In test 4b they were
the slices 4608–5759 and 6912–8063, in test 2c the two windows of test 2b. On PHerc. 139 the surfaces for this ruler were always written
without the four outermost slices of a window, as in the example: `--z 4612 5756` and `--z 6916 8060` in test 4b. With `--covered` each method
counts only where it has a value itself; that is the second comparison with VOLUTA on Scroll 1. `--until 20261125` keeps the
344 fibres of Scroll 1 that were drawn up to 25 November.

**The other scrolls with hand fibres or lines** were read at level 2 of the scans that hold their fibres or lines, and solved with `--sense CW`, PHerc. 332
with `--sense ACW`:

| | `pelurus read --level 2` | `pelurus solve --umbilicus` |
|---|---|---|
| PHerc. 1451 | `PHerc1451/volumes/20260319101107-2.399um-0.2m-78keV-masked.zarr`, `--z 8928 12144` | `PHerc1451.json` of spiral-fit-repair, `--umbilicus-scale 0.25` |
| PHerc. MANB | `PHercMANB/volumes/20260323091048-2.399um-0.2m-78keV-masked.zarr`, `--z 4152 7224` | `PHercMANB.json`, likewise |
| Scroll 1, test 4 | `PHercParis4/volumes/20260411134726-2.400um-0.2m-78keV-masked.zarr`, `--z 10976 12608` | `PHercParis4/representations/umbilicus/20260411134726-umbilicus-20260524235033.json` of the open data bucket, `--umbilicus-scale 0.25` |
| Scroll 1, tests 9 and 10 | the same scan, `--z 9872 10928` | the same axis, without `--keep-air`; with `--anchor`, as [below](#the-windows-of-grand-prize-scrolls), for test 10 and for the cuts and numbers of the fits `patches + rays`, `everything` and `all from pelurus, tied` of test 9 |
| PHerc. 332 | `PHerc0332/volumes/20251211183505-2.399um-0.2m-78keV-masked.zarr`, `--z 1712 4640`; and once more with `--enlarge 1.5 --z 600 8312` | `PHerc0332/representations/umbilicus/20251211183505-umbilicus-20260828110920.json` of the bucket, `--umbilicus-scale 0.25`; the enlarged one with `--price 1` |

The ruler wants level-0 voxels, so `pelurus surfaces` gets `--level0`. Slices of level 2 are already the heights that it wants.
The surfaces were written for exactly the scored slices, `--z 9000 12000`, `--z 4200 7200` and `--z 11000 12500`. `--unit`
stays at its default. For the 85 fibres of PHerc. 1451 the ruler gets `--only spiral-fit-repair/results/heldout_PHerc1451.json`.
The 51 hand-drawn lines of PHerc. 332 are the team's, [one file for each](https://dl.ash2txt.org/datasets/spiral_datasets/PHerc0332/20251211183505/slice_lines/PHerc0332_vcslices.volpkg.json/).

## The windows of Grand Prize scrolls

Test 6, at level 0 of the scans:

| | `pelurus read` | `pelurus solve` |
|---|---|---|
| PHerc. 1545 | `PHerc1545/volumes/20250821151648-9.362um-1.2m-113keV-masked.zarr`, `--z 7968 9600` | `--sense ACW --anchor P` |
| PHerc. 1203 | `PHerc1203/volumes/20250820131727-9.362um-1.2m-113keV-masked.zarr`, `--z 5968 7600` | `--sense CW --anchor P` |
| PHerc. 826 | `PHerc0826/volumes/20250821151701-9.362um-1.2m-113keV-masked.zarr`, `--z 5968 7600` | `--sense ACW --anchor P` |
| PHerc. 1447 | `PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr`, `--z 3968 5600` | `--sense ACW --anchor P` |
| PHerc. 125, last reading | `PHerc0125/volumes/20250821151825-9.362um-1.2m-113keV-masked.zarr`, `--z 7968 9600` | `--sense CW --anchor P` |
| PHerc. 800 | `PHerc0800/volumes/20250521135224-8.640um-1.2m-116keV-masked.zarr`, `--z 10968 12600` | `--sense CW --keep-air` |
| PHerc. 1218 | `PHerc1218/volumes/20250521120456-8.640um-1.2m-116keV-masked.zarr`, `--z 10968 12600` | `--sense CW --keep-air`; `surfaces` with `--not-aligned` |

The judged surfaces of PHerc. 1447 are the ones that `pelurus surfaces` cuts as released; its neighbouring sheets were counted on those of our research code, as in the other windows.

`P` is the team's surface prediction for the same scan, `SCROLL/representations/predictions/surfaces/STAMP-surface-20260413222639-surface-m7-L0-th0.2.zarr` in the
open data bucket; `STAMP` is the date stamp that the name of the scan begins with. The axis is in our [fields](https://huggingface.co/datasets/neimasilk/pelurus-fields): the team's for PHerc. 1203, 826, 125 and 800, and for PHerc. 1545, 1447 and 1218 the one that [vesuvius-auto-umbilicus](https://github.com/laoniandisko/vesuvius-auto-umbilicus) has published, made by a program.
The tied field of Scroll 1 (tests 9 and 10) was made in the same way, to the prediction `20260411134726-surface-20260413222639-surface-m7-L2-th0.2.zarr`.
With a field from there `read` and `solve`, and the graphics card, are not needed. The judge, for PHerc. 1545, in the folder `evaluation` of a checkout and with the package installed:

```bash
pip install huggingface_hub
hf download neimasilk/pelurus-fields PHerc1545_z7968.npz --repo-type dataset --local-dir .
git clone https://github.com/samvsnvsn/sheetvote
git -C sheetvote checkout e114c83d12f7874de15c55e826779228db031072
pip install pyarrow ./sheetvote
hf download Qualzz20/ATLAS-15k --repo-type dataset --local-dir ATLAS-15k      # 8.6 GB
hf download Qualzz20/ATLAS-30K --repo-type dataset --local-dir ATLAS-30K      # 15 GB
python sheetvote/bench/atlas15k.py PHerc1545 ATLAS-15k/data/*.parquet --out atlas15k/PHerc1545
python sheetvote/bench/atlas15k.py PHerc1545 ATLAS-30K/surfaces/*.parquet --out atlas30k/PHerc1545

python -c "
import json
import numpy as np
q = np.load('PHerc1545_z7968.npz')
print(q['volume'], 'level', q['level'], 'sense', q['sense'], q['settings'])
json.dump({'control_points': [dict(z=z, y=y, x=x) for z, y, x in q['umbilicus'].tolist()]}, open('axis.json', 'w'))"
pelurus surfaces PHerc1545_z7968.npz --z 8000 9500 --out windings      # without a graphics card: --device cpu
for s in 15k 30k; do
  python judge_windows.py judge PHerc1545 atlas$s/PHerc1545 --z 8000 9500 --axis axis.json --sheetvote sheetvote \
      --out PHerc1545_$s.csv pelurus=windings
done
```

We went this way ourselves on 30 December, from the released fields and with the patches downloaded anew, on four processor cores without a graphics card, where
`pelurus surfaces` took about two hours for a window. Right, with ATLAS-15k / 30K: PHerc. 1545 91.8 / 89.6 %, PHerc. 1203 94.3 / 99.9, PHerc. 125 93.1 / 94.6. The README's table of windows has other numbers for
these windows, because its surfaces were cut with our research code ([which code made which numbers](../docs/RESULTS.md#which-code-made-which-numbers)).

## What cannot be repeated from here

- **The first two rows of the trial of the model v4,** 39.6 and 42.7 %: the released commands now give the rows that are *aligned by the step as it is now*, and with `--not-aligned` the two in between.
- **The fitter with the model's own rays in the four thin slabs** (tests 1 and 2), to the last digit. Those rays were read from
  the network's phase in cells of 2 voxels, `pelurus read` keeps cells of 8 × 4 × 4. The thick windows used the latter.
- **Any fit, to the last digit.** On a graphics card villa's code adds up gradients in an order that changes from run to run (see
  the top of its `flow_triton.py`).
- The rows of sheetwalk, VOLUTA and max-unroll in test 1 (reading their surfaces at the points of the key, as whole numbers or
  between two surfaces), the steps that carry surfaces from one scan into another (4b, 6, 8), and the cutting of max-unroll's strips into turns
  (1, 4b, 6, 7, 8, 10).
- "Coherence as confidence", the share of a fit's points that carry our field's number (test 2), and the lines from winding 23
  to 59 (test 5).
- Our own surfaces of tests 6 and 8, except those of PHerc. 1447, which the released command cut, as it did the ones from villa's sheet graph. The others were cut with our research code, which ties the lines of neighbouring slices together in another way. What `pelurus surfaces` gives in their place
  stands [in the results](../docs/RESULTS.md#which-code-made-which-numbers), on PHerc. 826 8 points more.
- The tied fields of PHerc. 125, 1545, 1203, 826 and 1447 (test 6) and of Scroll 1 (tests 9 and 10), to the last digit. The program that made them looked half a voxel beside the right place in the
  prediction, the package does not ([METHOD.md](../docs/METHOD.md#tying-the-tiles-to-the-predicted-sheets)). The fields that were judged are the ones in the
  dataset.
- Of "Do neighbouring sheets get different numbers?" (test 6): the share of double numbers in our own field and the pairs with less than 7 voxels per number.
  `neighbouring_sheets.py` gives the table there; what our other script printed is in [double_numbers.txt](../results/double_numbers.txt). Nor is there a script
  for the shares under "The same spot, three methods" and "One whole turn, three methods".
- The fields and fits of PHerc. 332 and the surfaces of PHerc. 332 and 1667 (tests 3, 3b and 7) were scored with the programs of
  [scrollturns](https://github.com/NikhilGogu/scrollturns) (commit `0d5a2c2`), the fits of test 9 with those of
  [OneSheet](https://github.com/praysimanjuntak/onesheet). PHerc. 1667 was read from its 2.4 µm scan at level 2 and solved, about the centre line of max-unroll's release, with the same settings as
  the others. Test 2d is test 2b with rays along the same lines through villa's own field.
- The variants in "Where the settings come from" and "What we tried and dropped": the package solves only the form we chose.
- The runs of scrollturns' recipe on PHerc. 332 and of `sheetvote spiral` in test 6, which are other people's programs. In the
  third arm of test 6 the outer shell came from a script of ours, before `pelurus inputs` could write one. The two shells differ
  by 4 voxels in the median. The shell only decides which pairs of crossings lie too far out to count.
