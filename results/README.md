# Results, piece by piece

The numbers behind most tables of [RESULTS.md](../docs/RESULTS.md). Not here: PHerc. 332 and 1667 (tests 3, 3b and 7, scored with scrollturns' programs), the fits of test 9 (scored with OneSheet's), the key of
test 5, and the tables on the open block of PHerc. 139 (`--settle`, `--anchor`, the settings). Everything here is a count or a coordinate; no CT data.

**`fibres/*.json`** (test 2c with its rehearsal in the window of test 5, 2d, 4 and 4b): what `score.py` of spiral-fit-repair wrote for each method, unchanged, except that
the first name in the names of 16 fibres of Scroll 1 is replaced by `x`. `kept` is the
share of the fibre length on one winding by distance in windings, `kept_um` the same by distance in micrometres, `coverage`
the share of samples that have a value. A row of `per_fibre` is one fibre, and its last eight entries are numbers of samples:

`[name, samples, samples with a value, kept within 0.1, 0.25, 0.5, 1 winding, kept within 17, 42, 84, 168 µm]`

```bash
python ../evaluation/paired_fibres.py fibres/pherc_manb_z4200-7200.json:pelurus fibres/pherc_manb_z4200-7200.json:pelurus_a1
```

`pelurus_a1` is the field with the symmetric price. `pelurus_first_reading` is the one before the repair that
[RULES.md](../docs/RULES.md#the-seam-and-the-second-reading) tells about.

**`pherc332_v4_block.json`**: the trial of the team's model v4 on slices 2880–3615 of PHerc. 332 (test 3), line by line: with the count aligned to the sheets by the step as it was (`aligned`, the verdict), not aligned, and aligned by the step as we changed it afterwards (`aligned_by_the_step_as_changed_afterwards`, no verdict). `lines_332.py` names a line by the end of its file's name.

**`rays_and_sheet_graph.json`** (test 6, villa's spiral fitter): how often the difference between two crossings of one ray is another one by half a winding or more in the count of villa's sheet graph, by how many crossings apart they are.
Once for the rays that our fits of PHerc. 1545 and 1203 had, once for the count tied with `--anchor` at the same places. Written by `compare_rays.py`.

**`judge/*.csv`** (tests 6 and 8): what sheetvote's judge counts, one row per ATLAS patch. Middle of the patch in voxels, its vertices,
and per method how many of them a surface meets (`met`) and how many of those lie on the winding on which most of the patch lies (`right`: the
patch stays on one winding; whether its number is the true one is not measured).

| method | what it is |
|---|---|
| `pelurus` | the entry that the table of the test shows. For PHerc. 800, 1218 and 125 the last reading |
| `pelurus_first_reading`, `pelurus_second_reading` | earlier readings of a window that was read more than once |
| `pelurus_settled` | the same field as `pelurus`, surfaces with `--settle`; judged beside the entry |
| `pelurus_first_anchor_setting` | PHerc. 125, 1545, 1203 and 826: tied to the predicted sheets with the first setting, not settled |
| `pelurus_first_reading_not_aligned` | PHerc. 125 only: the first reading, the field as it was solved |
| `pelurus_aligned_to_ct`, `pelurus_aligned_to_ct_settled` | the same field aligned to the scan instead of tied to the predicted sheets, without and with `--settle`. The second is the entry of 29 December, 18:34 |
| `pelurus_not_aligned` | the field as it was solved, not aligned either |
| `pelurus_no_air_price_half`, `pelurus_no_air_price_one`, `pelurus_no_air_settled` | PHerc. 125 only, aligned to the scan, without the air: price ½, price 1, and price ½ with `--settle` |
| `pelurus_released_command`, `pelurus_command_before_repair` | the field of `pelurus`, cut with `pelurus surfaces` as it is released and as it was before 30 December, 17:07; later readings ([which code made which numbers](../docs/RESULTS.md#which-code-made-which-numbers)) |
| `pelurus_research_cutter` | PHerc. 1447 only: the same field cut with our research code, as `pelurus` is in the other windows. There `pelurus` is cut with the released command. In `neighbours/` our surfaces are those of the research code in every window |
| `maxunroll_trusted_and_likely` | only the points that the author of max-unroll calls trusted or most likely |
| `turnlinks` | the closed windings of TurnLinks as they were released on 30 December, all their points |
| `villas_sheet_graph`, `villas_sheet_graph_not_aligned` | surfaces that `pelurus import` and `pelurus surfaces` cut from villa's sheet graph, where we ran it (PHerc. 139, 1545 and 1203), aligned to the scan and not. For PHerc. 1545 and 1203 the tables of the README and of RESULTS.md show the one that is not aligned, for PHerc. 139 (test 8) the aligned one |

```bash
python ../evaluation/judge_windows.py compare judge/PHerc1218_z11000-12500_atlas15k.csv pelurus sheetwalk
python ../evaluation/judge_windows.py compare judge/PHerc{1545_z8000-9500,1203_z6000-7500,0826_z6000-7500,1447_z4000-5500}_atlas15k.csv pelurus sheetwalk   # and their mean, the one in the README
```

**`neighbours/*.csv`** (test 6, neighbouring sheets): one row per block of 1,500 voxels (`z`, `y`, `x`: its lower corner, so a
window from slice 8000 on has blocks that begin at 7500), with the points of ATLAS that face another patch across the sheets, and per method how many of them have the larger number on the outer sheet (`right`), the same number on both (`same`), the larger one on the
inner (`reversed`). The rest has no surface at one end or at both.

```bash
python ../evaluation/neighbouring_sheets.py compare neighbours/PHerc{1545_z8000-9500,1203_z6000-7500,0826_z6000-7500,1447_z4000-5500}.csv
```

**`marks/*.csv`** (test 10): one row per mark that people drew on Scroll 1, in the order in which `surfaces_at_marks.py points` writes them, with its kind, its
points, and per method how many of them a surface meets (`met`) and how many lie on the right winding (`right`). `pelurus` is with `--anchor`, `pelurus_aligned_to_ct` without. `_field` is the diagnosis: our two winding
fields read at the same points, where `met` means that the field has a value.

```bash
python ../evaluation/surfaces_at_marks.py compare marks/PHercParis4_z9900-10900.csv
```

**`fitter/*.csv`** (test 6, villa's spiral fitter): one row per ATLAS patch again, with its area in square voxels and the area that villa's
own measure counts as satisfied (within 0.45 winding and 6 voxels of the fitted spiral), after 30,000 steps. An empty field: the fitter
dropped this patch in that run. `compare` leaves such patches out. The README does so too, and RESULTS.md except for PHerc. 1218 with ATLAS-30K: there a dropped
patch counts as wrong (78.2 and 73.2 against 76.1 %), because that is the less favourable way for our arms. `compare` gives 78.6 against 76.4 and 73.9 against
76.6 there. Files with `_new_patches_` in the name hold the fits whose patches were all traced anew in the window; in the others they are the ones that sheetvote has published, except in a column whose name ends in `_alone`: those patches `pelurus inputs` has cut.

| column | what the fitter was given |
|---|---|
| `sheetwalk_numbers` | sheetvote's patches, the published ones or, in the `_new_patches_` files, new ones, cut and numbered by the surfaces of sheetwalk: the control |
| `pelurus_numbers` | the same patches of sheetvote, cut and numbered by our surfaces |
| `pelurus_all` | these, and our rays and outer shell, with the team's settings for rays |
| `villas_sheet_graph_all` | PHerc. 1545 and 1203 only: numbers, rays and shell made from the field of villa's own sheet graph |
| `villas_sheet_graph_alone` | PHerc. 1545 only: patches as well, the dataset's input `fit_inputs/…_villas_sheet_graph` (not the one in `as_fitted/`) exactly as it is ([settings](fitter/settings_nothing_but_the_graph.json)) |
| `villas_sheet_graph_all_seed2`, `pelurus_all_seed2` | PHerc. 1545 only: the same fits with a second seed |

```bash
python ../evaluation/judge_windows.py compare fitter/PHerc0800_z11000-12500_new_patches_atlas15k.csv pelurus_all sheetwalk_numbers   # the 89 against 85 of the README
```

**`pherc139_key_*.txt`** (tests 1, 2, 2b and 2d): the output of `score_key.py` for all methods: together (`pelurus`), slab by slab
(`by_slab`), villa's fitter with our rays against the same with the model's own and with rays through villa's sheet graph (`fitter`), and what was added later (`more`): max-unroll,
pelurus with "lock-in", and pelurus read as whole numbers. `villa` is villa's own dense field: with its defaults, with the sheet graph as
it runs, with every sign turned, and with the right sign in both blocks. The fibre files `pherc139_villa_*.json` hold the same four.

**`double_numbers.txt`** (test 6, neighbouring sheets): what our own script printed about double numbers in the fields of PHerc. 1545, 1203, 826, 1447 and 125.
