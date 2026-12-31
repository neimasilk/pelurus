# Results

Every test we ran, including the ones we lost. The settings were tuned on other data, with exceptions that are marked: the window of test 5
contains the slab on which the price was set, and three windows of test 6 led to repairs or served to build a step (PHerc. 800, 1218 and 125), so they stand
there as development. PHerc. 826 led to a repair too, but only after the reading that stands in the table and in the verdict. The threshold of the second fit in test 3 was
chosen on 34 of its 51 lines. The rules, with the time each was written, are in [RULES.md](RULES.md). Intervals are 95 %.

**The columns.** For two sheets on one ray, *pairs k apart* is the share of pairs whose difference in winding number is
right. *Within ¼ / ½ winding* is the share of points whose own number is that close, after one free constant per slice.

**The words.** The *key* is what a test is scored with: the winding numbers of published surfaces, or lines and fibres drawn by
hand. A *reading* is one scoring with a key, and every test allows one. Where it says *second reading*, we had seen the first and
changed the method because of it, so it is weaker evidence.

**Which field.** Tests 1, 2, 2b, 2c, 4, 4b and 5, our first fit of PHerc. 332 in test 3, both readings of PHerc. 1218 and the first of PHerc. 800 came
before the count was aligned to the sheets ([METHOD.md](METHOD.md#taking-out-the-drift)), so they show the field as it was solved (`--not-aligned`). In
tests 3, 3b, 7 and 8 and in the first reading of PHerc. 125 the aligned field is the entry, and the field as solved stands beside it. The second fit of PHerc. 332 and the rays of
test 9 come from the aligned field too. Test 10 and the windows in the first table of test 6 have another entry: tied to the predicted sheets (`--anchor`), without the air around the roll,
not settled. Beside it stands the aligned field, except on PHerc. 1447, where it was not judged; the field as solved was not judged in any of them. In test 9 that air was left out as well. All other rows that do not say so were made before.

## All methods side by side

What was measured outside the Grand Prize scrolls, in one table. The sections below tell how each row was made, and the windows of Grand Prize scrolls have
[a section of their own](#6-grand-prize-scrolls-sheetvotes-judge).

| %, higher is better | villa's fitter ¹ | villa's sheet graph ² | [sheetwalk](https://github.com/musicowololo-source/sheetwalk) | [VOLUTA](https://github.com/AndreasHad04/pherc139-unrolled) | [max-unroll](https://github.com/SuperOptimizer/max-public) | pelurus |
|---|---|---|---|---|---|---|
| Hand fibres: length that stays on one winding, within ± ¼ / ± ½ | | | | | | |
| – PHerc. 139, 269 fibres | 35 / 56 | **62** / 76 | 53 / 70 | 58 / 74 | 59 / 75 | 60 / **79** |
| – Scroll 1, 473 fibres | 34 / 58 | – | 43 / 67 | 52 / 72 | – | **56 / 81** ³ |
| – PHerc. 1451, 85 fibres | 30 / 53 | – | 31 / 53 | 43 / 62 | – | 45 / **67** ³ |
| – PHerc. MANB, 168 fibres | 55 / 76 | – | 58 / 78 | **68** / 79 | – | 62 / 81 |
| PHerc. 139, four slabs: points within ½ winding of the published surfaces | 63 | 88 | 87 | 89 | 58 ⁴ | 88 |
| PHerc. 139, 392 patches of ATLAS-15k: area that stays on one winding | – | 98 | 93 | 95 | 97 | 96 |
| Scroll 1, 340 marks of a benchmark, finished surfaces: on the right winding ⁷ | – | – | 78 | 80 | 81 | **84** |
| PHerc. 332, the whole roll, 51 hand-drawn lines / 22 hand fibres: points with the right winding within 4 voxels ⁵ | 70 / 69 | 81 / – | 69 / 60 | 88 / 74 | 80 / 76 | 85 / 83 |
| PHerc. 1667, the whole roll: places with the right winding within 4 voxels ⁶ | – | – | – | 63 | **67** | 58 |

*Bold: ahead of every other method, those in the footnotes included, and beyond the 95 % interval wherever we scored both.*

¹ PHerc. 139: our own fits with rays only, the 35 / 56 over 235 of the fibres; on 16 of them a published fit that also follows surface tracks
keeps 45 % within ± ¼, ours 31. PHerc. 332: FR20, the team's fit with hand annotation. Elsewhere: fits published by spiral-fit-repair, on Scroll 1
over an earlier set of 351 fibres.<br>
² `infer_volume.py` and `sheet_graph_sync.py`, in this table run by us on PHerc. 139 only (for PHerc. 1545 and 1203 see [section 6](#6-grand-prize-scrolls-sheetvotes-judge)), with the right sign in both blocks; as it runs, 59 / 74 and 81.<br>
³ A second reading, after a repair. The first gave 40 / 61 on Scroll 1, a clear loss, and 42 / 64 on PHerc. 1451.<br>
⁴ 89 if its one slip of a whole turn is forgiven.<br>
⁵ The best that we scored here is [scrollturns](https://github.com/NikhilGogu/scrollturns), 89 / 85; [AxWraps](https://github.com/axquiles/AxWraps) has 93 on the lines by its own table, which we have not checked. The numbers are the ones that scrollturns published, except ours and those of
VOLUTA 1.1, which we scored with its program.<br>
⁶ Against 19 surfaces that the team published for this roll. scrollturns reaches 63; VOLUTA's 63 is from its own README; pelurus with `--settle` 59, in a
second reading.<br>
⁷ [Test 10](#where-the-rays-lose-it-and-finished-surfaces-at-the-same-marks-test-10), slices 9900–10899: the mean over arcs, fibres and places between which people counted the windings, in one window, scored once, by our own measure. The benchmark itself rates fits, by another measure; its best published rows, 73 and since 31 December PatchTies' 74.6, cannot be compared with this one.

± ¼ is the measure that we had fixed for the fibres; that pelurus leads within ± ½ on three scrolls we saw only after the readings
([paired differences](#within-half-a-winding-instead-of-a-quarter)). Except in the row of note 7 nothing in this table had `--anchor`, and nothing `--settle`; the fibres and the four slabs
were read before the count was aligned to the sheets at all. `--settle` costs 2 points within ± ½ on an open slab
([what it changes](#onto-the-papyrus-what---settle-changes)).

## 1 and 2. PHerc. 139, four slabs that we had kept closed

Slices 4992–5183, 5376–5567, 7104–7295 and 7488–7679 at 9.4 µm. The key comes from the 37 published, hand-corrected surfaces, w023
to w059, and holds about 327,000 crossings per slab. About 271,000 of them are scored: the surfaces w045 to w047 are left out
(w046 changes sheet), and so are the 10–18 % of the crossings that have a surface with another number within 4 voxels. Both
exclusions were frozen with the key. Its innermost surface is w023, so nothing here says how well the windings nearer the axis are
counted. It was opened once, on 28 December 2026 at 16:46. Every method is scored on the same points, and **a point without a
value counts as wrong**. Means over the four slabs:

| | pairs 1 apart | 2–5 apart | 6–9 apart | 10–15 apart | within ¼ | within ½ winding |
|---|---|---|---|---|---|---|
| villa's fitter, rays straight from the model | 87.2 | 73.7 | 62.6 | 56.8 | 32.4 | 52.7 |
| villa's fitter, rays from pelurus | 86.9 | 76.4 | 70.1 | 66.9 | 38.4 | 61.0 |
| sheetwalk 1.1.0, nearest surface | 84.6 | 77.5 | 74.1 | 72.9 | – | 87.0 |
| **pelurus** | 87.4 | 78.1 | 73.4 | 73.1 | 72.7 | 87.7 |
| pelurus with "lock-in" at every point, not in the package | 87.4 | 78.2 | 74.1 | 73.8 | 76.2 | 87.7 |
| pelurus with the symmetric price `a = 1` | 87.8 | 77.5 | 66.7 | 59.0 | 60.9 | 75.5 |
| VOLUTA 1.1, and 1.2 of 29 December the same; nearest surface | 86.9 | 80.2 | 76.5 | 75.9 | – | 88.9 |
| VOLUTA 1.1, between surfaces | 87.7 | 79.0 | 74.7 | 74.7 | 74.6 | 88.9 |
| max-unroll-20261228, nearest surface | 86.8 | 73.8 | 53.1 | 40.8 | – | 57.7 |
| max-unroll-20261228, between surfaces | 87.8 | 72.4 | 52.4 | 40.7 | 46.1 | 57.8 |
| villa's `infer_volume.py` with the sheet graph, right sign, added later ([below](#villas-own-dense-field)) | 87.4 | 78.6 | 75.1 | 75.0 | 77.4 | 88.0 |

Within half a winding, slab by slab:

| slices from | 4992 | 5376 | 7104 | 7488 |
|---|---|---|---|---|
| villa's fitter, rays straight from the model | 73.6 | 81.8 | 35.4 | 20.2 |
| villa's fitter, rays from pelurus | 84.3 | 82.3 | 38.8 | 38.5 |
| sheetwalk | 88.8 | 90.1 | 83.1 | 85.8 |
| **pelurus** | 88.6 | 89.7 | 85.0 | 87.7 |
| VOLUTA | 89.7 | 91.2 | 85.8 | 88.7 |
| villa's sheet graph, right sign | 88.8 | 90.8 | 85.0 | 87.5 |

**The rays of the baseline are traced by us.** We found no program in villa that makes rays from the model v3. Its
[own](https://scrollprize.org/tutorial_spiral#winding-inference) works with an older model and starts its rays on the windings of a
finished fit. So the rays "straight from the model" come from [window_inputs.py](../evaluation/window_inputs.py), which counts along a
line through the model's single cubes and goes on from cube to cube. Those of pelurus lie on the same lines and are read from its
field.

### Verdicts under the rules

Paired differences, with the widest of our intervals. "Common points" are those where both methods have a value. The rules say
that both ways of counting are reported, but not which one decides. Where they differ, the text uses the less favourable one.

| | 2–5 apart | 6–9 apart | within ½ winding | verdict |
|---|---|---|---|---|
| pelurus − fitter, common points | +6.8 [+4.3, +9.3] | +13.0 [+9.0, +16.9] | +36.4 [+24.4, +48.5] | **passed** (asked: 5, 10, 10) |
| pelurus − fitter, empty = wrong | +4.4 [+1.3, +7.5] | +10.8 [+7.6, +14.0] | +35.0 [+24.3, +45.7] | **not passed**: the first number is just under its threshold |
| fitter with our rays − with the model's | +2.7 [+1.1, +4.4] | +7.5 [+2.4, +12.5] | +8.2 [−19.7, +36.1] | **not passed** (asked: 5 and 10) |
| pelurus − VOLUTA, common points | −1.2 [−2.4, −0.1] | −2.2 [−3.6, −0.8] | −0.5 [−1.0, −0.0] | **worse**, by half a point to two points |
| pelurus − VOLUTA, empty = wrong | −2.2 [−4.2, −0.1] | −3.1 [−5.3, −0.8] | −1.1 [−2.1, −0.1] | **worse**, by one to three points |
| pelurus − sheetwalk, common points | +2.2 [+0.3, +4.1] | +0.7 [−1.4, +2.8] | +1.7 [+0.6, +2.8] | better |
| pelurus − sheetwalk, empty = wrong | +0.5 [−1.2, +2.3] | −0.7 [−2.9, +1.4] | +0.8 [+0.0, +1.6] | equal: both as whole numbers +0.6 [−1.0, +2.1] and +0.3 [−1.2, +1.8], inside ± 3 |

The last four rows are the comparison we had fixed in advance: our field read continuously, their surfaces read as whole
numbers. Read alike, on common points, the picture is the same or a little better for us, except that the lead over sheetwalk on
pairs 2–5 apart is no longer certain. Both as whole numbers: −1.3 [−2.6, +0.1],
−1.2 [−2.1, −0.3] and −0.8 [−1.4, −0.1] against VOLUTA; +2.2 [−0.4, +4.7], +1.7 [−0.5, +4.0] and +1.5 [+0.1, +2.9] against
sheetwalk. Both continuous, against VOLUTA: +0.0 [−1.3, +1.3], −0.5 [−1.7, +0.7] and −0.5 [−1.4, +0.4].

**Why test 2 failed.** In the two upper slabs the fitter, given 192 slices and 10,000 steps, does not follow the rays it is
given: only 40 and 39 % of its points lie within half a winding of our field, after one free constant per slab, against 98 and
96 % in the lower two. Our field itself is right for 85–88 % of the points there. In the thicker windows of test 2b it follows
them better: 76 and 84 % in the same two slabs.

**Second seed.** The fitter was run again with another seed in two of the four slabs, 4992 and 7104. Within half a winding it
gets 73.6 and 74.9 % with the model's rays and 84.3 and 84.2 % with ours in the first, 35.4 and 35.2 % and 38.8 and 39.6 % in
the second. Pairs of sheets move by 0.3 points at most. The other two slabs were not run again.

**Rehearsal.** The whole procedure was first tried on slab 5904, where we had checked the price before. Within half a winding:
the fitter 69.2, the fitter with our rays 81.0, the field 90.0 % (91.2 where it has a value). Pairs 2–5 apart: 78.9, 80.9 and
80.9 %. So we expected to miss the threshold of 5 points for those pairs, wrote that down, and left the threshold where it was.

**The fairer opponent.** Thick windows also help the fitter with the model's own rays: 62.9 % within half a winding instead of
52.7 % (test 2b below). Against those fits our field gains +1.3 [−1.3, +4.0] on pairs 2–5 apart, +7.5 [+4.0, +11.0] on pairs 6–9 apart
and +24.9 [+11.0, +38.7] within half a winding if an empty point is wrong, and +3.7 [+1.5, +5.9], +9.6 [+5.4, +13.8] and +26.3
[+11.8, +40.8] on common points. That comparison came later and was not a test. With the thresholds of test 1 it would have missed the
first two either way. The first table of this page shows the 62.9, rounded to 63.

**The key has faults of its own.** Pelurus disagrees with it, or has no value, on 12.2 % of the points. On 57 % of these, pelurus,
VOLUTA and sheetwalk all give the same other number, and another 17 % are empty. The place where this is densest is w043 and w044:
6 % of the points and 18 % of our errors. There all three count one winding less than the key on a third of the points,
on 35 % where w041 and w042 lie less than 4 voxels apart on the ray and on 14 % where they lie more than 8 apart. That w042
largely lies on the sheet of w041 was reported before in [villa #3076](https://github.com/ScrollPrize/villa/issues/3076). Without
w042 to w044 the shares within half a winding are: pelurus 89.4, VOLUTA 90.6, sheetwalk 88.6, the fitter in thick windows 64.0,
with our rays 79.7. We changed neither the key nor the tables. Three methods that agree can also be wrong together: all but
sheetwalk read with the same model.

**Fits with surface tracks.** Our fits get only rays, normals and the edge of the papyrus, with the team's own settings for rays.
spiral-fit-repair has published fits of PHerc. 139 with the same fitter that also follow villa's surface tracks. Their rays come
from the model by LynnHenry's S4 recipe, and they fit 3,000 slices at once. Read at the same points they put 31.6, 31.9, 32.7 and
31.7 % within half a winding, 32.0 on average, far less than our 62.9. On hand fibres it is the other way round. On the 16 that
lie whole in both our windows and theirs (0.7 m), the length kept within ¼ winding is 30.5 % for our fit with the model's rays,
45.1 for the published fit and 52.3 for our fit with the rays of pelurus: +7.2 [+0.3, +13.6] over the published fit. On the 26
fibres that lie whole in the two blocks of test 4b (1.1 m), the published fit keeps 44.6 % and pelurus 58.3 %: +13.7 [+6.4, +20.2].
This comparison was added on 29 December, after all readings, because one of our AI reviewers asked for it.

**max-unroll.** [This
unrolling](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0139/segments/max-unroll-20261228-vctomo/) of the whole
scroll came out after our tests. It was made on another scan. We carried it into ours with a shift measured from the two scans
alone, on 48 places, before any of its scores was read (dz = 1.75 − 0.0026 z, dy = −1.5, dx = −1 voxels; 90 % of the places within
0.6 voxels in z). Its low numbers have one cause: outwards from w034 it counts one winding less than the key, in all four slabs
and all the way round. The other three methods do not. In the two lower slabs half of the points on w033 and w034 lie more than 4
voxels from any of its surfaces, against 6 to 17 % on w028 to w032 and w036 to w040: there one of its turns seems to stand for two
sheets. In the upper two, where the sheets are pressed together, this does not show. With a constant of its own on each side of
w034, which forgives the step, it has **88.9 %** within half a winding. Counted that way pelurus has 88.3, VOLUTA 89.1 and
sheetwalk 87.5, so max-unroll is level with us: pelurus − max-unroll −0.6 [−3.2, +1.9]. We thought of this second count after we
had seen the step. The parts of its surface that its author calls trusted or most likely do no better: 57.4 %, and 88.4 with the
step forgiven. We scored it twice on this scroll, because our program that cuts its strip into turns had a fault
([RULES](RULES.md), 29 December, 04:12); no verdict changed.

### The price

`a = 0.5` against `a = 1`, within half a winding, common points:

| slices from | gain | CT coherence `a = 0.5` / `a = 1` | the coherence rule said beforehand |
|---|---|---|---|
| 4992 | −0.0 [−0.8, +0.8] | 0.3624 / 0.3657 | `a = 1`: cannot be told |
| 5376 | −0.4 [−0.7, −0.1] | 0.3587 / 0.3582 | `a = 0.5`: wrong, by 0.4 points |
| 7104 | +25.3 [+18.9, +31.6] | 0.2889 / 0.2772 | `a = 0.5`: right |
| 7488 | +24.5 [+19.8, +29.1] | 0.2912 / 0.2745 | `a = 0.5`: right |

The asymmetric price repairs one thing: a closed ring of pressed windings (30–37) that the two upper slabs have and the two
lower ones do not. There the symmetric price loses 0.7 windings all the way round. Where no such ring exists it costs a
little precision: within ¼ winding the lower slabs drop by 7 points. Outside PHerc. 139 it has not helped: on hand fibres the
symmetric price is 1.8 points better on PHerc. MANB, and on PHerc. 1451 the two cannot be told apart. On Scroll 1 we compared
them only in the first, faulty reading (39.6 against 39.2 within ¼ winding). On PHerc. 125, a window we had read before, sheetvote's judge
cannot tell them apart either: 81.8 and 82.0 % of the area with ATLAS-15k, 82.1 and 85.0 with ATLAS-30K, the symmetric one second.

On these four slabs and three scrolls the coherence rule (`pelurus choose`) said seven times beforehand which price would do
better: three times it was right, once wrong by 0.4 points, and three times the two came out the same. All seven were about the
price. About enlarging the CT we know only PHerc. 139 and 332. The first version of the rule was right on the first and wrong on
the second.

### Coherence as confidence

Share of points within half a winding, by the CT coherence of the cell. The classes were fixed on two other slabs.

| coherence | 4992 | 5376 | 7104 | 7488 |
|---|---|---|---|---|
| below 0.1 | 83.1 | 70.4 | 63.6 | 69.3 |
| 0.1–0.2 | 84.9 | 80.8 | 71.1 | 75.2 |
| 0.2–0.3 | 89.7 | 86.3 | 79.4 | 82.9 |
| 0.3–0.4 | 92.0 | 90.6 | 86.5 | 88.6 |
| 0.4–0.5 | 92.9 | 93.3 | 90.6 | 91.3 |
| 0.5–0.6 | 92.5 | 95.0 | 93.3 | 92.7 |
| above 0.6 | 87.6 | 95.4 | 93.1 | 93.8 |

It ranks places within three of the four slabs; in 4992 the best class falls back to 87.6. It is no certificate: 5–12 % of the
points in the best classes are wrong too.

### Two windings, unrolled

![Winding 38 of PHerc. 139, unrolled by five methods, with the published surface on top](images/pherc139_winding38.jpg)

**An easy winding.** One winding of PHerc. 139 unrolled by five methods, with the published surface (w039, and w040 at the left
end) on top as the reference. The colour maps show, over all 816 slices, which published sheet lies nearest to the drawn surface;
white means no surface (counted as wrong) or published sheets less than 4 voxels apart (not counted). This is the harder of our
two windows for all five methods: over all windings the two fits have 46 and 71 % of their points within half a winding of the
published number here, against 80 and 86 % in the other window. But it is an easy winding for the last three rows: of the 33
windings with at least 4,000 scored points it ranks 1st for pelurus and VOLUTA and 3rd for sheetwalk, and only 15th and 21st for
the two fits (50, 69, 96, 99 and 98 % by the same measure, top to bottom). The figures printed in the picture are another measure:
how much of the strip has the right one as its nearest published sheet. The fits are drawn at the fractional windings 53.55 and
52.90, where one constant per method puts this sheet; at a whole number the first would be right in at most 37 % of the strip and
the second in the same 78 %. How dark a strip is also depends on how deep in the sheet the surface runs (41 % of the published
surface itself is dark), so read the colours rather than the grey. The cuts on the right, outside up, are taken at 75.5° in every
row, where the first fit is furthest from the right sheet (two sheets); the last three rows are right there.

![Winding 31 of PHerc. 139, unrolled by the same five methods, with the published surface on top](images/pherc139_winding31.jpg)

**A hard one.** The same window, methods and treatment for a winding in a ring of sheets that are pressed together (published
surface w032). Of the 33 windings with at least 4,000 scored points it ranks between 23rd and 29th for all but the first fit
(10th), with 52, 66, 74, 76 and 76 % of the points within half a winding of the published number, top to bottom. Where sheetwalk,
VOLUTA and pelurus are wrong they are mostly one sheet too far in, in the left third and at the right end of the strip; on a tenth
of the strip all three lie on the same other sheet. Another tenth is white in every map and not counted, because published sheets
lie less than 4 voxels apart there. VOLUTA has no surface of this number on a further tenth, where it mostly gives the sheet the
next number; that counts as wrong. Where it has one, 82 % is right, the best of the five. The fits are drawn at the fractional
windings 46.55 and 45.90; at a whole number the first would be right in at most 41 % of the strip instead of 49, the second in 66
% instead of 64. Of the published surface itself 49 % is dark. The cuts are taken at 58.5°, again where the first fit is furthest
from the right sheet (almost two sheets); the other four rows are right there, so where they fail shows only in the colour maps.

In both pictures the grey is the CT, averaged over two voxels across the sheet and lightly sharpened, the same in all rows; no ink
model was run. pelurus is drawn from the field as it was solved, not aligned. sheetwalk's surfaces lie in the finer scan; of the
team's transform between the two scans only the matrix was used, and what it leaves out is about one voxel at most. CT: Vesuvius Challenge, CC BY-NC 4.0.

## 4b. PHerc. 139, hand fibres around the same four slabs

The key above was made from published surfaces, and the model may have been trained on those. So we also read the hand fibres
of the team in the two blocks that hold the four slabs: slices 4608–5759 and 6912–8063, 269 fibres in 374 pieces, 6.6 m. The
team may have used hand fibres when it made the published surfaces, so this test is not fully independent of test 1. Same
frozen field, opened once at 17:49. Share of the length that stays on one winding, with the public ruler of test 4:

| | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| sheetwalk 1.1.0 | 27.0 | 52.5 | 69.9 | 81.4 | 62.8 | 86.8 |
| VOLUTA 1.1 | 30.7 | 57.7 | 74.1 | 81.6 | 67.0 | 84.3 |
| max-unroll-20261228 | 33.5 | 59.4 | 75.3 | 84.4 | 66.4 | 88.2 |
| **pelurus** | 31.4 | 59.8 | **79.0** | 86.3 | 70.0 | 88.8 |
| villa's sheet graph, right sign, added later ([below](#villas-own-dense-field)) | 36.7 | **62.0** | 76.4 | 84.1 | 70.4 | 87.9 |

- Within ¼ winding: against VOLUTA +2.2 [+0.9, +3.5], against sheetwalk +7.3 [+5.5, +9.2]. **Better than both.** We had
  forecast no difference from VOLUTA.
- By block, against VOLUTA: +1.0 [−1.1, +3.2] in the lower one and +2.9 [+1.4, +4.5] in the upper one.
- **The lead over VOLUTA is coverage, not precision.** Of the samples that have a value, pelurus keeps 67.3 % within ¼
  winding and VOLUTA 68.4 %.
- max-unroll was added on 29 December and read once. Within ¼ winding it **cannot be told from pelurus:** +0.4 [−1.1, +2.0], and
  67.3 against 67.4 % of the samples that have a value. Within 0.1 it keeps 2.1 points more than pelurus [+0.8, +3.4]; within ½ pelurus
  keeps 3.8 more [+2.3, +5.3], within 42 µm 3.5 [+1.9, +5.3]. Its trusted and most likely parts alone keep 59.0 % within ¼.
- villa's sheet graph, read on 29 December, is ahead of pelurus within ¼ winding, +2.2 [+0.8, +3.5], and within 0.1, +5.3 [+3.8, +6.6],
  and behind it within ½, −2.6 [−3.8, −1.5]. Within ½ pelurus is ahead of all four; [the end of section 4](#within-half-a-winding-instead-of-a-quarter)
  says what that is worth.
- RectoBridge's edition of VOLUTA (see PHerc. 1451 below) keeps 2.5 points more than VOLUTA on the fibres of slices 5320–7980, by
  its author's count. If it gains as much here, it is level with pelurus too.

## 5 and 2b. The fitter in thick windows of PHerc. 139

816 slices, 20,000 steps, all papyrus. Scored on the slabs inside the window that have a key; common points.

| window | rays | 2–5 apart | 6–9 apart | within ¼ | within ½ winding |
|---|---|---|---|---|---|
| 5904–6719 (three slabs, among them the ones used for tuning) | from the model | 77.4 | 63.2 | 33.3 | 56.5 |
| | from pelurus | 80.9 | 74.5 | 62.7 | **89.1** |
| | gain | +3.5 [+0.5, +6.6] | +11.4 [+7.4, +15.3] | +29.4 [+17.6, +41.2] | +32.6 [+13.4, +51.8] |
| 4896–5711 and 7056–7871 (test 2b, the four slabs of test 1) | from the model | 76.7 | 65.9 | 39.2 | 62.9 |
| | from pelurus | 78.6 | 73.1 | 48.6 | 78.5 |
| | gain | +1.8 [+1.0, +2.7] | +7.3 [+2.5, +12.1] | +9.4 [−3.2, +22.0] | +15.6 [−0.2, +31.4] |

The condition was the same for both: at least 10 points more within half a winding, the widest interval above zero, and
the lines from winding 23 to 59 no worse.

- **Test 5 was passed.** Of those lines the fitter got 32.5 % exactly right with the model's rays and 77.8 % with ours.
- **Test 2b was not passed,** by 0.2 points: the interval reaches down to −0.2. (That is the jackknife over six sectors,
  the widest of ours. Both bootstraps stay above zero.) Slab by slab the share within half a winding goes from 77.0 to
  85.7, 82.5 to 86.3, 49.3 to 68.7 and 42.8 to 73.3. The lines go from 37.8 to 47.9 % together, but that is two slabs up
  (32.5 to 52.3 and 27.5 to 76.6) and two down (44.3 to 32.3 and 46.0 to 31.7).

![Error maps of the four slabs of test 2b, three rows: villa's fitter with the model's rays, the same with rays from pelurus, and pelurus itself.](images/pherc139_errors.png)

Per cent: points within half a winding of the published, hand-corrected surfaces.

### 2c. The same fits, read with the hand fibres

The four fits of test 2b, read once with the team's fibres in their two windows: 235 fibres, 339 pieces. Same ruler as in
test 4.

| rays | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| from the model | 16.2 | 35.3 | 55.8 | 73.7 | 41.1 | 94.0 |
| from pelurus | 23.4 | **51.9** | 77.1 | 88.3 | 62.8 | 93.2 |
| gain, paired by fibre | +7.2 [+5.8, +8.7] | **+16.6 [+13.9, +19.4]** | +21.4 [+17.7, +25.1] | +14.6 [+10.9, +18.3] | +21.6 [+18.5, +24.8] | −0.8 [−1.5, −0.1] |

**Better.** By window, within ¼: +17.0 [+12.6, +21.3] in the lower one and +16.3 [+13.0, +19.6] in the upper one. A
rehearsal in the window of test 5, whose fibres we had used before, had given +16.3 [+11.3, +21.4]. Everything but the
rays is the same in each pair.

- **A corner is missing in both.** The surfaces of the fits were written for the heights of the window in the fitter's straight spiral.
  Those differ from the slices of the scan by up to 84 voxels, so in the upper window 2.6 % of the papyrus with the model's rays and 3.0 %
  with ours lie beyond the last row and count as empty. We saw this on 29 December, in a picture of another scroll, and left the numbers as they are.
- **Not tried here:** the team's automatic fibre traces as an input of the fitter. On Scroll 1 there are published fits with them ([section 9](#9-scroll-1-a-public-benchmark-of-fitter-inputs)). spiral-fit-repair tried them on PHerc. 1451: 35.1 % within
  ¼ winding with them, 34.9 % without.

### 2d. The same fitter with rays through villa's own field

Does the gain of 2b and 2c come from pelurus, or from any dense field? We traced the same lines through the field of villa's sheet graph
([below](#villas-own-dense-field)), with the right sign in both blocks, and fitted both windows again: same normals, shell, seed, steps and
card. Rule and forecast were written before the rays were made, and everything was scored once, on 29 December at 12:48.

| rays from | the four slabs: 2–5 apart | 6–9 | 10–15 | within ¼ | within ½ | 235 fibres: within ¼ | ½ | 42 µm |
|---|---|---|---|---|---|---|---|---|
| the model's single cubes | 76.7 | 65.9 | 59.1 | 39.2 | 62.9 | 35.3 | 55.8 | 41.1 |
| pelurus | 78.6 | 73.1 | 71.9 | 48.6 | 78.5 | 51.9 | 77.1 | 62.8 |
| villa's sheet graph | 78.9 | 74.9 | 74.3 | **64.2** | **87.2** | 53.2 | 75.7 | 64.3 |
| sheet graph − pelurus | +0.4 [−0.4, +1.2] | +1.8 [+0.9, +2.7] | +2.4 [+1.3, +3.4] | +15.6 [+11.5, +19.6] | +8.7 [+4.5, +12.9] | +1.3 [−0.2, +2.8] | −1.4 [−2.8, −0.1] | +1.5 [+0.1, +2.9] |

**On the published surfaces better than pelurus,** which we had given a chance of 15 %. **On the hand fibres not to be told apart** within a quarter of a
winding, the measure fixed for them, and a little behind within a half. So the gain of 2b and 2c is not special to pelurus. It comes from a count that is
the same over the whole block, and villa's program makes one too, if its sign is right; as it ran, one of the two blocks had the wrong one.

The two fields are level in these slabs within half a winding, 88 % each; within a quarter the sheet graph has 77 against 73 %, and, if empty points count as wrong,
it is about 2 points ahead on pairs 6 to 15 windings apart. Most of the difference probably comes from the rays. villa's field also has values between
the sheets, so a line through it is one piece with 65 to 70 crossings. Our lines were broken at every gap of more than 4 voxels, into pieces of about 20.
The fitter compares crossings that lie 3 to 15 windings apart on one piece, and in the lower window it finds 45 % of its pairs at 10 to 15 windings with villa's rays and 24 %
with ours. That the breaks are the reason is likely, but not tested. The rays that `pelurus inputs` writes are laid out differently and run
on through gaps: in our first fit of PHerc. 332 half of them had 22 crossings or more, and 42 % of the pairs were 10 to 15 windings apart.
Since then they are cut, but only where the scan does not agree with the count or the number does not go up by one
([section 3](#villas-fitter-with-inputs-from-pelurus)).

## 3. PHerc. 332, hand-drawn lines

The team's 51 hand-drawn lines, 152,139 points, in slices 1700 to 4560 of the 2.4 µm scan at level 2, and its hand fibres: the 22 that scrollturns
keeps aside for scoring, 3,522 points, and the 172 others, 20,930 points. We had not downloaded any of them. When all arms were ready we wrote
their checksums into our notes, pushed them, and opened the lines once, on 29 December at 12:18. All scorers are scrollturns' own programs (commit
`0d5a2c2`), unchanged. Before we looked at our arms they had to give back what scrollturns had published for its own, for FR20 and for VOLUTA, and they did.

### The field

| 51 hand-drawn lines | within ¼ winding | within ½ | jumps per 1,000 points |
|---|---|---|---|
| **pelurus, CT at its own size** (the frozen settings) | 71.0 [69.1, 72.7] | 90.5 [89.1, 91.8] | 0.2 |
| the same, not aligned to the sheets | 68.1 | 92.0 | 0.2 |
| **pelurus, CT enlarged 1.5 times** (what `choose` had picked) | 76.7 [75.4, 78.0] | 93.7 [92.9, 94.4] | 0.5 |
| the same, not aligned to the sheets | 77.7 | 94.6 | 0.5 |
| scrollturns, CT at its own size ¹ | 77.8 | 92.1 | 13.8 |
| scrollturns, CT enlarged 1.5 times ¹ | 83.1 | 94.4 | 7.3 |
| villa's own program on the same model, whole turns cut by scrollturns ¹ | 75.2 | 87.8 | 20.0 |
| windvote ¹ | 65.3 | 88.9 | 0.6 |

The lines themselves lie about 18 µm, two of these voxels, to one side of the papyrus, all in the same direction, as
[protonjls](https://github.com/protonjls/villa/tree/pherc0332-slice-line-offset) found on 29 November. We scored every method on the lines as they are.

¹ As published: by scrollturns, and by [windvote](https://github.com/Polymindefinitivo/windvote)'s author, who tuned a part of it on these lines.

Two fields were entered by the rules. Within a quarter of a winding both are behind scrollturns, by 6 to 7 points,
within half a winding by 1.6 and 0.7. They jump from one winding to another 16 to 57 times less often. Enlarging the CT helps here, by 5.7 points [4.6, 6.9]
within a quarter. Aligning the count to the sheets helps only the field at the scan's own size, and only within a quarter (+2.9, but −1.5 within a half); with the
enlarged CT it costs a point in both.

### villa's fitter with inputs from pelurus

scrollturns' recipe, all of it: villa at `b294959`, slices 690–8395, 10,000 steps and then 15,000 more, one seed. In the second arm its rays, its patches and its
turn numbers were all exchanged for ours; nothing else. Both ran on the same RTX 3060.

| villa's fitter, no annotation | steps | within ¼ winding | within ½ | jumps per 1,000 points |
|---|---|---|---|---|
| with scrollturns' inputs, our run | 10,000 | 67.5 | 91.1 | 1.2 |
| with inputs from pelurus | 10,000 | 58.7 | 84.4 | 4.1 |
| with scrollturns' inputs, our run | 25,000 | **70.4** | **91.8** | 1.5 |
| with inputs from pelurus | 25,000 | 60.4 | 84.9 | 6.0 |
| *scrollturns' own runs, two seeds ¹* | 25,000 | 70.5, 70.2 | 91.8, 91.7 | 1.4 |
| *FR20, the team's fit with hand annotation* | | 60.0 | 88.0 | 1.1 |
| *[WrapLink](https://github.com/chnclsr/wraplink) (31 Dec), rays and strips made from villa's sheet graph, two seeds, by its own scores (fitted on slices 1600–4700 alone 63.0 / 88.7)* | 40,000 | 60.5, 59.9 | 86.5, 86.3 | 0.7 |

**Worse, clearly:** −10.1 points [−11.8, −8.4] within a quarter of a winding and −6.9 [−8.1, −5.8] within a half, on 49 of the 51 lines. The claim that we had
written down for this test, better than the best fit without annotation, is not met.

The same fits written out as surfaces with scrollturns' `published_fit.py` and measured with its `surfaces.py`, the share of the points that lie within 4 voxels
(38 µm) of the surface of the right turn:

| after 25,000 steps | 51 lines | 22 fibres kept aside | 172 fibres |
|---|---|---|---|
| with scrollturns' inputs, our run | 79.9 | 73.8 | 69.5 |
| with inputs from pelurus | 70.9 | 61.9 | 57.0 |
| difference | −9.0 [−10.3, −7.8] | −11.9 [−14.8, −8.8] | −12.5 [−13.9, −11.0] |

**Where it comes from.** Afterwards, with the lines open, we measured the inputs themselves:

| | scrollturns' inputs | ours |
|---|---|---|
| patches: points of the lines that have one within 4 voxels (scrollturns' `patches.py`) | 91 % | 76 % |
| patches: still on the same sheet 2 to 4 mm further along the line | 87 % | 88 % |
| area of patches that the fitter works with, from its log | 3,231 million voxels² | 1,829 million |
| rays: neighbouring sheets that are counted one winding apart (windcon's `store_vs_lines.py`) | 94.4 % | 91.9 % |
| turn numbers that the fitter dropped | 17 % | 34 % |

So the patches were as true as scrollturns', but there was far too little of them. We had left out all papyrus where the count agrees badly with the scan, a quarter of
it here. That tore holes and cracks into the patches, and the fitter works only with the largest connected piece of each. It also ignores a turn number that lies on what it
trims off. **The second run.** With the lines open we repaired the inputs. `inputs` now closes holes and cracks of up to 32 voxels in the patches, and it cuts a ray where the count agrees badly with the
scan. (Today it also cuts a ray where the number does not go up by one. That came on 30 December and is not in these runs; 0.9 % of the steps along the rays of the second run are such.) The field
was now aligned to the scan; for the first run it had been taken as it was solved. What each of these three changes brought we cannot say. The
threshold was chosen on short fits, 10,000 steps over slices 2280–3780, with the 34 lines that lie there:

| short fits, 34 lines (development) | within ¼ winding | within ½ | jumps per 1,000 points |
|---|---|---|---|
| the inputs of the test | 54.0 | 81.3 | 3.7 |
| repaired, threshold 0.15 | 58.4 | 86.2 | 3.6 |
| the same, rays not cut | 58.3 | 86.2 | 3.6 |
| threshold 0.15, patches, rays and numbers moved onto the sheets | 58.9 | 85.9 | 4.7 |
| **threshold 0.1, taken** | 64.7 | 91.1 | 0.8 |
| patches at threshold 0.1, rays cut at 0.3, all moved onto the sheets | 64.6 | 90.6 | 0.9 |
| scrollturns' inputs | 62.1 | 88.9 | 0.7 |

Then the whole recipe once more, one run, the rule and the forecast (63 to 67 % of the points within a quarter) written before it ([RULES.md](RULES.md), 29 December, 13:52 and 17:08):

| after 25,000 steps | first run | **second run** | scrollturns' inputs | second − scrollturns' |
|---|---|---|---|---|
| 51 lines, within ¼ winding | 60.4 | 67.4 | 70.4 | −3.0 [−3.7, −2.4] |
| – the 17 lines that had no part in the choice | | 66.9 | 69.6 | −2.7 [−3.6, −1.8] |
| 51 lines, within ½ | 84.9 | 91.7 | 91.8 | −0.1 [−0.6, +0.4] |
| – the 17 lines | | 91.7 | 91.1 | +0.6 [−0.3, +1.6] |
| jumps per 1,000 points | 6.0 | 0.9 | 1.5 | |
| surfaces within 4 voxels, 51 lines | 70.9 | 75.2 | 79.9 | −4.7 [−5.4, −4.0] |
| the same, 22 fibres kept aside | 61.9 | 70.8 | 73.8 | −3.0 [−4.9, −0.8] |
| – outside slices 2280–3780 | | 70.8 | 73.8 | −2.9 [−5.2, −0.1] |
| the same, 172 fibres | 57.0 | 66.2 | 69.5 | −3.3 [−4.5, −2.0] |
| – outside slices 2280–3780 | | 65.4 | 68.5 | −3.1 [−4.5, −1.6] |
| turns counted right, 22 / 172 fibres | 76.4 / 71.4 | 84.4 / 82.7 | 81.9 / 79.5 | +2.5 [+0.7, +5.0] / +3.2 [+1.9, +4.7] |

**Outside the slices on which we had chosen, the second run is behind the one with scrollturns' inputs**, on the lines (−2.7 [−3.6, −1.8]) and on the 22 fibres (−2.9 [−5.2, −0.1]). On the fibres that lie wholly outside those slices, 8 of the 22 and 84 of the 172, the differences are −3.9 [−7.7, +1.4] and −4.7 [−6.4, −2.9].
Within half a winding the two runs are level on the lines, and the second run of ours counts the turns right on more of the fibres. What it still lacks is exactness: its surfaces lie less often on the hand-traced sheet.
The first run remains the result of the test. Two more short fits that the rule had named, with our rays and scrollturns' patches and the other way round, were not run.

One mistake of ours was found on the way: the first export of the two fits as surfaces left out the ten outermost windings, and the control did not give back
scrollturns' numbers (63, 60 and 56 instead of 80, 74 and 70). The table is from the second export.

### 3b. The surfaces

scrollturns measures every published unrolling of the whole scroll with the same program. We gave it ours, cut from the field with enlarged CT, the only one of the two that
covers the whole scroll. Share of the points within 4 voxels of the surface of the right turn:

| | 51 lines | 22 fibres kept aside | 172 fibres |
|---|---|---|---|
| scrollturns 0.1.0 | 88.9 | 84.7 | 82.1 |
| **pelurus** | 85.3 | 83.5 | 79.2 |
| pelurus, second reading, with `--settle` | 87.0 | 86.0 | 81.9 |
| pelurus, not aligned | 87.1 | 78.4 | 76.0 |
| VOLUTA 1.1 ² | 88.3 | 74.3 | 75.1 |
| VOLUTA 1.0 | 85.2 | 71.7 | 70.0 |
| [nwc-spiral-20261222](https://dl.ash2txt.org/community-uploads/forrest/volcomp/PHerc0332/segments/nwc-spiral-20261222/) (SuperOptimizer) ¹ | 81.2 | 77.4 | 73.3 |
| villa's own program, whole turns cut by scrollturns ¹ | 80.6 | – | – |
| max-unroll-20261224 ¹ | 79.8 | 76.0 | 71.6 |
| TurnLinks ¹ | 72.1 | 59.7 | 55.7 |
| FR20 ¹ | 70.3 | 68.7 | 74.4 |
| sheetwalk ¹ | 68.5 | 60.2 | 56.5 |
| max-unroll-20261223 ¹ | 42.7 | 62.1 | 61.9 |
| pelurus − scrollturns | −3.5 [−4.4, −2.7] | −1.2 [−3.8, +1.5] | −2.9 [−4.6, −1.3] |
| the second reading − scrollturns | −1.9 [−2.7, −1.2] | +1.3 [−1.0, +4.0] | −0.2 [−1.5, +1.1] |
| pelurus − VOLUTA 1.1 | −2.9 [−3.9, −1.9] | +9.1 [+3.2, +16.5] | +4.1 [+1.4, +6.9] |
| the second reading − VOLUTA 1.1 | −1.3 [−2.2, −0.4] | +11.6 [+5.6, +19.1] | +6.8 [+4.3, +9.5] |
| pelurus − VOLUTA 1.0 | +0.2 [−0.9, +1.3] | +11.7 [+6.3, +18.2] | +9.2 [+6.4, +12.3] |
| the second reading − the first | +1.6 [+1.2, +2.0] | +2.5 [+1.4, +3.6] | +2.7 [+2.1, +3.3] |
| aligned − not aligned | −1.8 [−2.2, −1.3] | +5.1 [+2.4, +8.9] | +3.2 [+2.3, +4.1] |

¹ As scrollturns published it; the other rows are our runs of its program and give back its numbers for scrollturns and VOLUTA 1.0.<br>
² Released on 29 December, two hours after we had read our own. Every point was moved onto its sheet by a small network trained on hand fibres of two other scrolls, and the
fibres of this scroll helped to choose which points went back. We scored it afterwards, its finer grid as released, the best of three ways.

**On the fibres second, behind scrollturns; on the lines third,** behind scrollturns and the new VOLUTA. On the 22 fibres it is not to be told from scrollturns. Within 2 voxels the
gap to scrollturns is wider (56, 61 and 57 % against 67, 68 and 65), within 6 it is gone (94, 91 and 88 against 93, 91 and 89): the count is as good, the surface is
less exact. scrollturns moves every node onto the middle of its sheet; we did not. The fibres are the ones the team's annotators drew, and FR20 had read the 172.

**The second reading.** The rule of 29 December, 17:34, brought that step to pelurus as well (`--settle`) and named this as one of the surfaces to be read once more; the lines and
fibres were open by then. The same surfaces, every node moved onto its sheet, no number changed (the middle node moved 0.6 voxels, one in a hundred 6): better on all three. On both
sets of fibres they are now level with scrollturns. On the lines they stay third, and at 87.0 % they missed our forecast of 88–93. Within 2 voxels they
hold 60, 68 and 63 % of the points, scrollturns 67, 68 and 65. The first reading remains the result of the test.

### The team's newer model on one block

On 31 December 2026, when the scans had been read for all our other tests, the team published its [winding surface model v4](https://huggingface.co/scrollprize/winding_surface_model_v4). It looks at two cubes with the
same middle: the tile of 192 voxels, and one twice as wide from the next coarser level of the scan. We read slices 2880–3615 of the scan above with both models, at the scan's own size,
and solved both readings with the same frozen settings, without `--anchor`, once each ([RULES.md](RULES.md), 31 December, 12:00). 23 of the 51 lines lie wholly inside the block, 68,372 points:

| | within ¼ winding | within ½ | jumps per 1,000 points | has a value |
|---|---|---|---|---|
| pelurus on v4 | 39.6 | 58.6 | 0.2 | 99.7 |
| pelurus on v3 | 42.7 | 62.0 | 0.2 | 99.7 |
| v4 minus v3 | −3.1 [−5.1, −1.0] | −3.4 [−5.0, −1.5] | +0.1 [−0.1, 0.2] | 0.0 [0.0, 0.0] |
| the same on v4, not aligned to the sheets | 67.8 | 91.8 | 0.3 | 99.7 |
| the same on v3, not aligned to the sheets | 68.6 | 92.1 | 0.1 | 99.7 |
| the same on v4, aligned by the step as it is now | 72.7 | 91.4 | 0.2 | 99.7 |
| the same on v3, aligned by the step as it is now | 67.9 | 88.4 | 0.1 | 99.7 |

By the rule, which counts a quarter of a winding with the count aligned: **worse**. It is no blind test: the lines were open, the settings of pelurus were chosen with v3, and
whether either model was taught with these lines is not known. On a T4 the block took 50 minutes to read with v4 and 18 with v3. [`read_v4.py`](../evaluation/read_v4.py) makes the reading; `pelurus solve` takes it as it
is. We have not tried v4 on any other scroll, nor in villa's fitter.

**Why the first two rows are so low.** In this block the step that lines the count up with the scan put part of the roll a whole winding off, with both models:
23.7 % of the points with v4 and 22.5 % with v3 lie within ¼ winding of the next whole number instead. Without the step the two models cannot be told apart (−0.7 [−1.8, 0.3]). In our released field at the
scan's own size (slices 1712 to 4632, first two rows of the table [above](#the-field)) the same 23 lines have 70.3 % with the step and 67.4 % without it. So the step could work on a long piece of the roll and fail on a block cut out of it.

**We then changed the step** ([how](METHOD.md#taking-out-the-drift)), on this block and with its lines in sight. (On that field it changes next to nothing: 71.1 % of the points of all 51 lines within ¼ winding, 71.0 with the old step.) With it v4 is 4.8 points ahead within ¼ winding [3.2, 6.5]. That is no verdict. The three pairs of rows point three ways, so this
block does not settle which of the two models is the better one for pelurus. All other scores in this repository are from before the change; the example notebook was run after it.

## 4. Hand fibres in other scrolls

Share of the fibre length that stays on one winding, within the given distance of the fibre's own middle value. The ruler is
`score.py` of spiral-fit-repair. We scored sheetwalk and VOLUTA ourselves on the same fibres, except sheetwalk on PHerc. MANB, where
its published number is the higher one; rows marked as published or as the author's are quoted. The surfaces of
pelurus in tests 4 and 4b were cut along rays from the axis (`pelurus surfaces --columns 2880`). The package now follows
`W = k` instead; test 6 says why.

The ruler has a flaw that all rows share. VC3D stores about 3 mm of guessed line beyond the last point that a person set, at either
end of a fibre, and `score.py` counts it. [TurnLinks](https://github.com/marttibot/turnlinks/blob/main/docs/RESULTS.md) found this on
28 December and puts it at a fifth of the length.

### PHercParis4 (Scroll 1), slices 11000–12500, 473 fibres

| | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| villa's fitter, published by spiral-fit-repair (an earlier set, 351 fibres) | 14.3 | 33.5 | 57.5 | 80.5 | 45.4 | – |
| sheetwalk 1.1.0 | 19.4 | 43.4 | 66.7 | 85.6 | 58.5 | 94.5 |
| [VOLUTA](https://github.com/AndreasHad04/voluta-paris4) 1.1, and 1.2 of 28 December the same | 25.5 | 52.3 | 72.3 | 83.9 | 66.3 | 87.6 |
| pelurus, first reading (three pieces, averaged) | 18.0 | 39.6 | 61.4 | 79.7 | 53.4 | 95.5 |
| scrollturns 0.1.0, added on 29 December | 27.2 | 50.9 | 66.6 | 77.2 | 61.1 | 83.9 |
| **pelurus, second reading (one solve)** | 26.0 | **56.2** | 81.5 | 92.2 | 72.3 | 95.0 |

- **The first reading is the untouched test, and we lost it.** The cause was the way we joined pieces; RULES.md tells the
  story. The second reading came after we had seen these fibres' scores.
- Second reading − VOLUTA within ¼: +3.9 [+2.0, +5.7]. **That lead is coverage:** VOLUTA leaves 12 % of the samples empty.
  When each method is counted only where it has a value, the difference is −0.6 [−2.5, +1.2] within ¼ and +3.2 [+1.9, +4.6]
  within ½.
- Second reading − sheetwalk within ¼: +12.8 [+11.3, +14.3].
- scrollturns published its surfaces of this scroll on 25 December, made without fibres. They overlap at both ends of every turn; the row is without the overlap, with it they keep 47.4 and 63.2. Second reading − scrollturns within ¼: +5.3 [+3.4, +7.2], within ½ +14.9 [+13.3, +16.6].
- The team's own fit of this scroll (generation 19) keeps 65.0 % within ¼ on the earlier set, by the public table. These fibres were among
  its inputs, so it is no opponent here.
- The public table used an earlier set of 351 fibres, which is no longer hosted. On those 344 of today's fibres that are dated up to
  25 November, the set closest to it, pelurus keeps 54.3 % within ¼, VOLUTA 50.4 and sheetwalk 42.0: +4.0 [+1.8, +6.2] over VOLUTA.

### PHerc. 1451, slices 9000–12000, 85 fibres set aside by the public table

| | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| villa's fitter, published by spiral-fit-repair (mean of three seeds) | 12.9 | 30.2 | 52.7 | 76.5 | 35.5 | 93.4 |
| sheetwalk 1.1.0 | 13.1 | 30.7 | 52.9 | 74.4 | 40.6 | 88.7 |
| [VOLUTA](https://github.com/AndreasHad04/voluta-pherc1451) 1.0 | 20.0 | 42.9 | 61.9 | 73.8 | 53.8 | 83.2 |
| VOLUTA 1.0 with [RectoBridge's Rim](https://github.com/sqa2022/rectobridge/blob/main/RIM.md), its author's numbers | 21.8 | 45.1 | 62.2 | – | 55.1 | 83.0 |
| pelurus, first reading (pieces) | 18.4 | 41.7 | 63.7 | 77.8 | 50.6 | 86.0 |
| **pelurus, second reading (one solve)** | 20.3 | 44.8 | 67.5 | 79.9 | 53.9 | 86.4 |

First reading, within ¼: against VOLUTA −1.2 [−4.5, +2.1], against sheetwalk +11.0 [+6.3, +14.9], against the published fits
of villa's fitter +11.6 [+7.3, +15.1] and of spiral-fit-repair +5.7 [+3.0, +8.5] (seed 1; the other two differ by at most 0.2).

Second reading, within ¼: against VOLUTA +1.9 [−0.7, +4.7], so **still not to be told apart**; within ½ +5.6 [+2.6, +8.2].
Against sheetwalk +14.1 [+10.6, +17.4], against our first reading +3.1 [+1.0, +5.9]. Next to it, on all 282 fibres of the
window: pelurus 48.2 %, VOLUTA 45.8 %, sheetwalk 35.6 %; against VOLUTA +2.4 [+0.5, +4.4]. The two prices do equally well
(`a = 0.5` − `a = 1`: −0.7 [−1.9, +0.7]).

RectoBridge's edition of VOLUTA came out on 28 December, after our readings. Its surfaces are not published, so the row is its
author's, made with the same ruler on the same fibres. Within ¼ winding it is level with pelurus, within ½ pelurus keeps five
points more. The ruler favours a fine grid: VOLUTA has 41.4 within ¼ as published and 42.9 in our table, where we made the grid of
its surfaces and of sheetwalk's finer, as fine as ours. RectoBridge got 43.4 from a finer grid alone.

The author of max-unroll published it for this scroll on 28 December too. It follows another scan (8.64 µm), and we know of no published
transform from there to the scan of the fibres, so we have not compared it.

**Where the model probably has not learned.** For scrolls with labelled patches villa's training code leaves out the top third.
PHerc. 1451 is one of them, with its 8.64 µm scan; two thirds of that scan end near slice 10,600 of ours (placed by the outline of
the papyrus, ± 60 slices). No other window of ours reaches such a part; of PHerc. 332, read whole, we do not know. Of all 282
fibres of the window, those wholly above it (72, 2.7 m), second reading, within ¼: pelurus 46.1, VOLUTA 42.6, sheetwalk 33.1;
against VOLUTA +3.6 [−0.5, +8.3], against sheetwalk +13.1 [+8.4, +17.3]. Wholly below it (93 fibres, 3.2 m): 49.2, 47.9 and 38.9;
+1.3 [−2.1, +4.9] and +10.3 [+6.5, +14.3]. Of the 85 fibres in the table only 24 lie above it (1.0 m): 39.2, 40.6 and 28.8; −1.4
[−5.9, +4.7] and +10.4 [+3.7, +16.1]. So the lead over sheetwalk probably does not come from what the model had seen. We looked at this
after all readings. Earlier versions, from which version 3 was continued, may have seen more.

### PHerc. MANB, slices 4200–7200, 168 fibres

One reading, with the whole window in one solve. The first three opponents are the per-fibre files that spiral-fit-repair
published for this window. VOLUTA came out for this scroll on 29 December, after our reading. We scored it the same afternoon, by a rule
written before the download ([RULES](RULES.md), 14:46).

| | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| villa's fitter | 25.4 | 54.8 | 76.0 | 83.1 | 51.5 | 87.9 |
| villa's fitter + spiral-fit-repair 1.2 | 28.8 | 55.6 | 75.0 | 85.8 | 56.8 | 91.2 |
| sheetwalk 1.1.0 | 27.9 | 58.4 | 77.7 | 85.1 | 60.2 | 90.2 |
| [VOLUTA](https://github.com/AndreasHad04/voluta-phercmanb) 1.0, added on 29 December | 37.9 | **67.9** | 79.5 | 83.4 | 67.9 | 87.4 |
| **pelurus, frozen settings** | 30.1 | 61.8 | 81.1 | 86.3 | 63.1 | 90.1 |
| pelurus, picked by `choose` (`a = 1`) | 32.1 | 63.6 | 81.0 | 85.9 | 64.3 | 89.2 |

- Frozen settings, within ¼ winding: against sheetwalk +3.4 [+0.8, +5.9], against villa's fitter +7.0 [+4.3, +9.6],
  against the repaired fit +6.2 [+3.4, +8.8]. **Better than these three,** the only ones there were when we read. Scored again by us from its
  surfaces, sheetwalk keeps 56.4 %; we use the higher, published number.
- **VOLUTA is better within ¼:** pelurus − VOLUTA −6.1 [−9.0, −3.2], within 42 µm −4.8 [−7.4, −2.1]. Within ½ the two cannot be told
  apart, +1.6 [−0.5, +3.7]. Only where each has a value: −9.1 [−12.2, −6.0] and −1.0 [−2.5, +0.5]. These are its files with the finer
  grid; the others give 67.3 and 79.7, its sure points alone 47.4 and 55.0. Its author chose the settings for its numbers, out of about
  15, with the hand fibres of this scroll, and says that this is no blind test. Neither the settings nor the solver of pelurus saw a fibre
  of this scroll; the model that both read probably did.
- `a = 1` − `a = 0.5` within ¼ winding: +1.8 [+0.5, +3.0]. The coherence rule had said so before the fibres were opened (0.1590
  against 0.1541). We ourselves had forecast no difference.

### Within half a winding instead of a quarter

± ¼ was the measure we had fixed for the fibres, ± ½ a column beside it. ± ½ asks a coarser question: is the point still nearest to its own
winding? On 29 December, after all readings, we noticed that pelurus answered it best on all four scrolls. The same afternoon VOLUTA came
out for PHerc. MANB, and there the lead is gone: **it holds on three.** Nothing of ours was read again for this table. Per cent of the fibre length; differences paired by fibre.

| | pelurus | best other | difference | only where there is a value, closest other |
|---|---|---|---|---|
| PHerc. 139, 269 fibres | 79.0 | 76.4, villa's sheet graph with the right sign | +2.6 [+1.5, +3.8] | +1.1 [+0.1, +2.1], VOLUTA |
| Scroll 1, 473 fibres, second reading | 81.5 | 72.3, VOLUTA | +9.2 [+7.5, +10.9] | +3.2 [+1.9, +4.6], VOLUTA |
| PHerc. 1451, 85 fibres, second reading | 67.5 | 61.9, VOLUTA (62.2 in RectoBridge's edition) | +5.6 [+2.6, +8.2] | +3.7 [+0.3, +7.1], VOLUTA |
| PHerc. MANB, 168 fibres | 81.1 | 79.5, VOLUTA | +1.6 [−0.5, +3.7] | −1.0 [−2.5, +0.5], VOLUTA |

Read it with this in mind. The measure was picked after the fact, though it stands in every table above. In the first readings pelurus had
61.4 on Scroll 1, far behind VOLUTA, and 63.7 on PHerc. 1451. Two unrollings are missing: the team's own fit of Scroll 1 (generation 19),
which had read these fibres, and max-unroll on PHerc. 1451, which lies in another scan.

**On a fifth scroll it does not hold at all.** PHerc. 332 has hand fibres too. It has another ruler, in voxels, and there the surfaces
of scrollturns are ahead of ours: 84.7 against 83.5 % of the points of the 22 fibres kept aside, 82.1 against 79.2 % of the other 172
([section 3b](#3b-the-surfaces)).

### The count in five scrolls

![Slices of five scrolls at the same scale, with every tenth winding of pelurus drawn on them](images/five_scrolls.jpg)

Every tenth winding, orange and blue in turn, all at the same scale. The small steps are where the count begins a new turn. PHerc.
332 is drawn from the field that `choose` picked (enlarged CT, `a = 1`), the others from the frozen settings; none of them is
aligned. CT: Vesuvius Challenge, CC BY-NC 4.0.

## 6. Grand Prize scrolls, sheetvote's judge

Windows of 1,500 slices from sheetvote's own table. It has sixteen: one in each of eight scrolls, and eight in PHerc. 1447. We
took the eight scrolls and left PHerc. 1447 out, on 28 December, without writing down why. sheetwalk is strong there. On 29
December, before any window but the first two had been read, we added the first of its windows that has patches in both sets
([RULES](RULES.md), 08:58).

The patches of [ATLAS-15k](https://huggingface.co/datasets/Qualzz20/ATLAS-15k) and
[ATLAS-30K](https://huggingface.co/datasets/Qualzz20/ATLAS-30K), two data sets by Qualzz20, are pieces of sheet about 4 mm wide, traced by an
automatic method. *Right* is the share of their area that a surface meets within 6 voxels
and with the winding on which most of that patch lies. *Slipped* is the share of what it meets that lies on another winding.
Patches of this size show slips between neighbouring sheets, not a wrong total count. The model that pelurus, max-unroll and villa's sheet graph read was
taught with such patches ([below](#what-the-model-has-seen)). TurnLinks and sheetwalk do not read it; both start from the team's published surface prediction, the one that `--anchor` uses. Per patch:
[results/judge](../results/judge).

| window | patches | right: **pelurus** | sheetwalk | max-unroll | TurnLinks | villa's sheet graph | slipped: **pelurus** | sheetwalk | max-unroll | TurnLinks | villa's sheet graph |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PHerc. 1545, 8000–9499 | 131 of ATLAS-15k | 91.5 | 83.0 | 83.2 | 84.0 | 92.6 | 3.5 | 9.5 | 6.8 | 7.9 | 5.7 |
| PHerc. 1545, 8000–9499 | 200 of ATLAS-30K | 88.4 | 80.8 | 90.6 | 85.6 | 95.2 | 1.1 | 6.2 | 2.5 | 3.3 | 2.0 |
| PHerc. 1203, 6000–7499 | 153 of ATLAS-15k | 93.0 | 84.9 | 90.9 | 88.4 | 95.1 | 2.5 | 10.9 | 4.1 | 6.8 | 4.1 |
| PHerc. 1203, 6000–7499 | 24 of ATLAS-30K | 99.8 | 96.9 | 98.0 | 96.8 | 98.7 | 0.0 | 1.8 | 1.2 | 2.2 | 0.9 |
| PHerc. 826, 6000–7499 | 94 of ATLAS-15k | 77.4 | 75.9 | 86.9 | 73.0 | – | 6.4 | 16.8 | 4.4 | 9.1 | – |
| PHerc. 826, 6000–7499 | none of ATLAS-30K | | | | | | | | | | |
| PHerc. 1447, 4000–5499 | 203 of ATLAS-15k | 98.9 | 97.0 | 98.9 | 97.6 | – | 0.9 | 2.0 | 0.8 | 1.6 | – |
| PHerc. 1447, 4000–5499 | 494 of ATLAS-30K | 99.1 | 97.7 | 99.4 | 98.2 | – | 0.1 | 0.7 | 0.1 | 0.4 | – |

All surfaces went through the same judge on the same machine. sheetwalk is release 1.1.0 and comes within 0.2 points of the values
that sheetvote has published for it. max-unroll is, for each scroll, the newest release that there was when the rule was written (29 December, 03:45; for PHerc. 125, 05:00; for PHerc. 1447, 08:58) and that stays below the top third, which is reserved for
the ink prize: `max-unroll-20261228` for PHerc. 1545 and 826, `max-unroll-20261228-vctomo` for 1203 and 125, `max-unroll-20261227-vctomo` for
1447 and 1218. Those of 29 December run on into the reserved part, and we did not use them. For PHerc. 800 there was none then; one came out on 29 or 30 December, and we did not score it. We
cut its strips into turns about the judge's axis. For PHerc. 125, 1203, 1218 and 1447 its author worked on a newer reconstruction
of the scan, and we carried those into ours with [HARMOS](https://github.com/AndreasHad04/vctomo-align) (median error 0.05 to 0.17
voxel). The table counts all of its surface. The parts that its author calls trusted or most likely are right within 0.2 points of
that. [TurnLinks](https://github.com/marttibot/turnlinks) (marttibot) is scored with the closed windings that it had
[released](https://github.com/marttibot/turnlinks-data) by 30 December, 19:09 UTC (`be73ff6`), with every point in them, also those that only bridge a gap. Their names run from `w-066` to `w+072`; sheetvote's
program looks for `w001`, `w002` and so on, so we linked them under such names in the same order and changed nothing else. The release covers whole scrolls; we read from it only the slices of our windows.

Differences in points, paired by patch, with 95 % intervals over blocks of 1,500 voxels:

| pelurus minus | patches | sheetwalk: right | slipped | max-unroll: right | slipped | TurnLinks: right | slipped | villa's sheet graph: right | slipped |
|---|---|---|---|---|---|---|---|---|---|
| PHerc. 1545, 8000–9499 | ATLAS-15k | **+8.5 [+5.4, +12.5]** | **−6.0 [−10.1, −3.9]** | **+8.3 [+5.9, +9.8]** | **−3.3 [−5.2, −1.8]** | **+7.5 [+3.0, +11.9]** | **−4.4 [−8.8, −1.9]** | −1.1 [−3.4, +2.8] | **−2.2 [−4.6, −0.7]** |
| PHerc. 1545, 8000–9499 | ATLAS-30K | +7.6 [−0.3, +10.9] | **−5.1 [−8.0, −3.7]** | −2.2 [−4.1, +3.1] | **−1.4 [−3.6, −0.5]** | +2.8 [−0.6, +6.0] | **−2.2 [−2.7, −1.4]** | −6.8 [−10.7, +0.9] | **−0.9 [−1.2, −0.7]** |
| PHerc. 1203, 6000–7499 | ATLAS-15k | **+8.1 [+4.9, +11.3]** | **−8.5 [−11.6, −4.6]** | +2.1 [−0.4, +4.9] | **−1.6 [−3.7, −0.4]** | **+4.6 [+2.3, +7.2]** | **−4.3 [−7.3, −0.6]** | −2.1 [−3.5, +0.8] | **−1.6 [−4.4, −0.3]** |
| PHerc. 1203, 6000–7499 | ATLAS-30K | **+3.0 [+1.0, +7.2]** | **−1.8 [−5.1, −0.5]** | +1.9 [−0.0, +7.1] | −1.2 [−4.7, +0.0] | **+3.0 [+1.0, +7.7]** | **−2.2 [−6.3, −0.6]** | **+1.1 [+0.0, +3.4]** | −0.8 [−3.1, +0.0] |
| PHerc. 826, 6000–7499 | ATLAS-15k | +1.5 [−6.9, +7.1] | **−10.4 [−18.7, −5.4]** | **−9.5 [−29.9, −1.0]** | **+1.9 [+0.5, +6.0]** | +4.4 [−6.3, +12.5] | −2.7 [−4.1, +0.6] | – | – |
| PHerc. 1447, 4000–5499 | ATLAS-15k | **+1.9 [+1.4, +2.5]** | **−1.1 [−1.6, −0.8]** | −0.0 [−0.3, +0.3] | +0.1 [−0.1, +0.3] | **+1.3 [+0.7, +2.0]** | **−0.8 [−1.3, −0.5]** | – | – |
| PHerc. 1447, 4000–5499 | ATLAS-30K | **+1.5 [+0.6, +2.0]** | **−0.6 [−1.0, −0.2]** | −0.2 [−0.7, +0.1] | +0.0 [−0.1, +0.1] | **+0.9 [+0.2, +1.6]** | −0.3 [−0.6, +0.0] | – | – |
| PHerc. 800, 11000–12499 (first, not aligned) | ATLAS-15k | **−11.8 [−18.9, −4.7]** | −0.7 [−3.8, +1.4] | – | – | **−14.8 [−20.3, −9.9]** | **+2.1 [+0.8, +3.6]** | – | – |
| PHerc. 800, 11000–12499 (second, aligned) | ATLAS-15k | **+4.8 [+2.2, +7.8]** | **−3.7 [−6.1, −2.2]** | – | – | +1.8 [−0.2, +3.0] | −0.9 [−1.6, +0.1] | – | – |
| PHerc. 800, 11000–12499 (first, not aligned) | ATLAS-30K | −3.3 [−9.2, +3.1] | **−4.5 [−9.0, −1.5]** | – | – | **−8.8 [−12.5, −4.7]** | +0.2 [−1.1, +1.6] | – | – |
| PHerc. 800, 11000–12499 (second, aligned) | ATLAS-30K | **+10.5 [+7.2, +14.7]** | **−7.4 [−11.3, −4.8]** | – | – | **+5.1 [+3.4, +6.4]** | **−2.7 [−3.6, −1.8]** | – | – |
| PHerc. 1218, 11000–12499 (first, not aligned) | ATLAS-15k | **−12.5 [−27.1, −1.9]** | −0.9 [−3.9, +4.3] | **−21.6 [−37.4, −11.3]** | **+3.8 [+1.1, +7.7]** | **−17.5 [−32.9, −6.7]** | **+3.9 [+1.7, +8.7]** | – | – |
| PHerc. 1218, 11000–12499 (second, `W = k` followed, not aligned) | ATLAS-15k | +3.1 [−2.6, +8.0] | **−4.1 [−6.1, −1.8]** | **−6.0 [−10.1, −1.5]** | +0.7 [−4.4, +5.5] | −1.8 [−6.6, +1.8] | +0.7 [−0.6, +2.2] | – | – |
| PHerc. 1218, 11000–12499 (first, not aligned) | ATLAS-30K | −0.8 [−5.3, +2.5] | **−1.6 [−4.5, −0.5]** | **−6.4 [−15.5, −2.3]** | +0.5 [−4.6, +2.6] | **−4.4 [−9.8, −2.1]** | +0.7 [−0.2, +1.5] | – | – |
| PHerc. 1218, 11000–12499 (second, `W = k` followed, not aligned) | ATLAS-30K | +2.8 [−0.8, +13.1] | **−2.4 [−6.7, −0.9]** | −2.8 [−7.4, +5.5] | −0.2 [−6.8, +2.2] | −0.8 [−3.7, +6.2] | −0.0 [−2.0, +1.0] | – | – |
| PHerc. 125, 8000–9499 (first, aligned to the CT) | ATLAS-15k | −4.1 [−9.7, +1.1] | −3.2 [−6.6, +0.7] | **−11.3 [−15.3, −7.6]** | **+3.3 [+1.7, +5.2]** | **−5.5 [−10.5, −0.2]** | −0.5 [−3.6, +2.6] | – | – |
| PHerc. 125, 8000–9499 (first, the same field not aligned) | ATLAS-15k | −2.0 [−6.9, +2.6] | **−5.3 [−7.9, −2.8]** | **−9.2 [−13.9, −5.0]** | +1.2 [−0.7, +3.1] | −3.4 [−7.8, +1.6] | **−2.6 [−5.4, −0.5]** | – | – |
| PHerc. 125, 8000–9499 (second, `--settle`) | ATLAS-15k | −3.4 [−9.2, +1.8] | −3.5 [−7.0, +0.6] | **−10.6 [−14.7, −6.6]** | **+3.0 [+1.4, +4.9]** | −4.8 [−10.0, +0.4] | −0.8 [−3.8, +2.5] | – | – |
| PHerc. 125, 8000–9499 (third, aligned to the CT, no air) | ATLAS-15k | −2.1 [−8.0, +2.4] | −1.6 [−4.9, +2.0] | **−9.2 [−15.8, −3.9]** | **+4.9 [+1.3, +9.1]** | −3.4 [−8.8, +1.2] | +1.1 [−2.2, +4.7] | – | – |
| PHerc. 125, 8000–9499 (the third with `--settle`) | ATLAS-15k | −0.9 [−6.9, +3.6] | −2.5 [−5.8, +1.0] | **−8.1 [−14.8, −2.7]** | **+3.9 [+0.6, +8.1]** | −2.2 [−7.5, +2.3] | +0.1 [−2.9, +3.5] | – | – |
| PHerc. 125, 8000–9499 (fourth, the same with `a = 1`) | ATLAS-15k | −1.9 [−8.1, +3.1] | −3.1 [−6.0, +0.5] | **−9.1 [−15.5, −4.8]** | **+3.4 [+1.7, +6.4]** | −3.3 [−7.9, +1.2] | −0.4 [−3.4, +2.8] | – | – |
| PHerc. 125, 8000–9499 (last, no air, `--anchor`) | ATLAS-15k | +4.3 [−1.6, +9.0] | **−7.6 [−9.6, −5.6]** | −2.9 [−9.5, +2.3] | −1.2 [−3.0, +1.0] | +2.9 [−1.3, +6.8] | **−5.0 [−6.7, −3.6]** | – | – |
| PHerc. 125, 8000–9499 (the same with `--settle`) | ATLAS-15k | +4.4 [−1.5, +9.1] | **−7.7 [−9.7, −5.6]** | −2.8 [−9.3, +2.4] | −1.2 [−3.0, +0.9] | +3.1 [−1.2, +6.9] | **−5.0 [−6.8, −3.6]** | – | – |
| PHerc. 125, 8000–9499 (the first setting of the anchor, no `--settle`) | ATLAS-15k | +2.3 [−6.2, +8.5] | **−6.5 [−9.3, −3.2]** | −4.9 [−14.4, +2.0] | −0.0 [−2.5, +3.5] | +0.9 [−5.0, +6.1] | **−3.9 [−6.1, −1.7]** | – | – |
| PHerc. 125, 8000–9499 (first, aligned to the CT) | ATLAS-30K | −1.9 [−7.9, +0.5] | −0.9 [−3.3, +4.4] | **−10.0 [−17.0, −7.4]** | **+3.6 [+2.1, +7.9]** | **−5.0 [−9.1, −3.1]** | +1.3 [−2.0, +5.4] | – | – |
| PHerc. 125, 8000–9499 (first, the same field not aligned) | ATLAS-30K | **−4.2 [−6.0, −0.9]** | **−2.1 [−5.0, −0.8]** | **−12.4 [−14.3, −6.3]** | **+2.4 [+0.2, +3.6]** | **−7.4 [−9.4, −3.6]** | +0.1 [−4.1, +1.9] | – | – |
| PHerc. 125, 8000–9499 (second, `--settle`) | ATLAS-30K | −1.5 [−7.4, +0.7] | −1.0 [−3.5, +4.5] | **−9.7 [−16.0, −7.3]** | **+3.5 [+1.8, +8.0]** | **−4.6 [−8.6, −2.9]** | +1.2 [−2.3, +5.5] | – | – |
| PHerc. 125, 8000–9499 (third, aligned to the CT, no air) | ATLAS-30K | **−2.8 [−6.0, −0.2]** | **+2.6 [+0.1, +6.4]** | **−11.0 [−16.5, −5.2]** | **+7.1 [+2.5, +12.5]** | **−5.9 [−8.4, −2.4]** | **+4.8 [+1.8, +7.0]** | – | – |
| PHerc. 125, 8000–9499 (the third with `--settle`) | ATLAS-30K | **−2.2 [−5.7, −0.3]** | **+2.4 [+0.1, +6.6]** | **−10.4 [−16.2, −5.5]** | **+7.0 [+2.6, +12.7]** | **−5.3 [−8.1, −2.8]** | **+4.6 [+1.9, +7.2]** | – | – |
| PHerc. 125, 8000–9499 (fourth, the same with `a = 1`) | ATLAS-30K | −0.0 [−5.8, +2.0] | −0.8 [−2.5, +5.1] | **−8.2 [−14.9, −5.8]** | **+3.7 [+1.6, +9.9]** | **−3.1 [−7.1, −1.6]** | **+1.4 [+0.3, +5.8]** | – | – |
| PHerc. 125, 8000–9499 (last, no air, `--anchor`) | ATLAS-30K | **+9.0 [+6.8, +14.7]** | **−6.6 [−7.8, −4.8]** | +0.8 [−1.5, +4.7] | **−2.0 [−2.8, −0.9]** | **+5.9 [+3.3, +12.3]** | **−4.3 [−6.9, −3.4]** | – | – |
| PHerc. 125, 8000–9499 (the same with `--settle`) | ATLAS-30K | **+9.1 [+6.9, +14.9]** | **−6.6 [−7.9, −4.8]** | +0.9 [−1.4, +4.8] | **−2.1 [−2.8, −0.9]** | **+6.0 [+3.4, +12.5]** | **−4.4 [−7.0, −3.4]** | – | – |
| PHerc. 125, 8000–9499 (the first setting of the anchor, no `--settle`) | ATLAS-30K | **+8.1 [+7.6, +9.2]** | **−6.1 [−7.6, −4.2]** | −0.1 [−1.4, +2.6] | **−1.6 [−2.0, −1.1]** | **+5.0 [+4.1, +7.7]** | **−3.9 [−7.0, −2.5]** | – | – |

**All windows together,** as the rules of 28 December, 23:08 and 29 December, 02:40, 18:34 and 23:43 ask:

| windows, equal weight each | patches | right: ours | the other | difference | slipped: ours | the other | difference | right, all patches added up: ours | the other |
|---|---|---|---|---|---|---|---|---|---|
| **the windows with their first readings, as entered, against sheetwalk (the verdict)**: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 90.2 | 85.2 | **+5.0 [+2.6, +7.0]** | 3.3 | 9.8 | **−6.5 [−8.8, −4.8]** | 92.2 | 87.3 |
| the same without PHerc. 1447: 3 (1545, 1203, 826) | ATLAS-15k | 87.3 | 81.3 | **+6.0 [+2.8, +8.7]** | 4.1 | 12.4 | **−8.3 [−11.4, −6.0]** | 88.4 | 81.9 |
| the same windows with `--settle`: 3 (1545, 1203, 826) | ATLAS-15k | 87.2 | 81.3 | **+5.9 [+2.7, +8.5]** | 4.4 | 12.4 | **−8.0 [−11.2, −5.8]** | 88.3 | 81.9 |
| the same windows with the first setting of the anchor, without `--settle`: 3 (1545, 1203, 826) | ATLAS-15k | 88.5 | 81.3 | **+7.2 [+4.3, +9.5]** | 4.2 | 12.4 | **−8.3 [−11.4, −6.2]** | 89.4 | 81.9 |
| the entry of 29 December, 18:34 (aligned to the CT, `--settle`): 3 (1545, 1203, 826) | ATLAS-15k | 79.5 | 81.3 | −1.8 [−6.4, +1.4] | 13.1 | 12.4 | +0.7 [−1.9, +4.0] | 80.7 | 81.9 |
| that entry without `--settle`: 3 (1545, 1203, 826) | ATLAS-15k | 79.0 | 81.3 | −2.3 [−7.0, +1.1] | 13.2 | 12.4 | +0.8 [−1.8, +4.3] | 80.2 | 81.9 |
| **the windows with their first readings, as entered, against max-unroll**: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 90.2 | 90.0 | +0.2 [−4.6, +2.5] | 3.3 | 4.0 | −0.7 [−1.5, +0.3] | 92.2 | 91.4 |
| the same, against the parts its author calls trusted or most likely: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 90.2 | 90.0 | +0.2 [−4.6, +2.5] | 3.3 | 3.9 | −0.6 [−1.4, +0.5] | 92.2 | 91.4 |
| the entry of 18:34, against max-unroll: 3 (1545, 1203, 826) | ATLAS-15k | 79.5 | 87.0 | **−7.5 [−15.0, −3.3]** | 13.1 | 5.1 | **+8.0 [+5.6, +12.2]** | 80.7 | 87.1 |
| max-unroll (as "ours") against sheetwalk, the same windows: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 90.0 | 85.2 | **+4.8 [+2.0, +9.4]** | 4.0 | 9.8 | **−5.8 [−8.4, −4.0]** | 91.4 | 87.3 |
| **the windows with their first readings, as entered, against TurnLinks** (rule of 31 December, 02:57): 4 (1545, 1203, 826, 1447) | ATLAS-15k | 90.2 | 85.8 | **+4.4 [+1.4, +6.9]** | 3.3 | 6.4 | **−3.0 [−4.4, −1.6]** | 92.2 | 88.2 |
| TurnLinks (as "ours") against sheetwalk, the same windows: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 85.8 | 85.2 | +0.6 [−0.4, +1.9] | 6.4 | 9.8 | **−3.4 [−5.6, −2.1]** | 88.2 | 87.3 |
| TurnLinks (as "ours") against max-unroll, the same windows: 4 (1545, 1203, 826, 1447) | ATLAS-15k | 85.8 | 90.0 | **−4.2 [−8.3, −1.3]** | 6.4 | 4.0 | **+2.3 [+1.1, +3.7]** | 88.2 | 91.4 |
| the same windows, cut with `pelurus surfaces` as released, a later reading, against sheetwalk: 3 (1545, 1203, 826) | ATLAS-15k | 90.5 | 81.3 | **+9.2 [+7.0, +11.6]** | 4.3 | 12.4 | **−8.1 [−10.3, −6.1]** | 91.1 | 81.9 |
| that later reading against max-unroll: 3 (1545, 1203, 826) | ATLAS-15k | 90.5 | 87.0 | +3.5 [−1.3, +5.9] | 4.3 | 5.1 | −0.8 [−2.0, +1.5] | 91.1 | 87.1 |
| that later reading against TurnLinks: 3 (1545, 1203, 826) | ATLAS-15k | 90.5 | 81.8 | **+8.7 [+5.7, +11.3]** | 4.3 | 7.9 | **−3.6 [−5.4, −1.3]** | 91.1 | 82.9 |
| **PHerc. 1545 and 1203 (rule of 30 December, 14:36), against villa's sheet graph**: 2 (1545, 1203) | ATLAS-15k | 92.3 | 93.9 | −1.6 [−2.9, +0.9] | 3.0 | 4.9 | **−1.9 [−3.8, −0.9]** | 92.3 | 93.9 |
| the windows first read after the rule of 29 December, 02:40, first readings, against sheetwalk: 5 (125, 1545, 1203, 826, 1447) | ATLAS-15k | 88.1 | 84.9 | **+3.2 [+0.8, +5.2]** | 4.1 | 10.0 | **−5.8 [−7.9, −4.2]** | 89.6 | 86.6 |
| the same, against max-unroll: 5 (125, 1545, 1203, 826, 1447) | ATLAS-15k | 88.1 | 90.2 | **−2.1 [−6.4, −0.0]** | 4.1 | 4.1 | +0.1 [−0.7, +1.0] | 89.6 | 91.3 |
| the same, against TurnLinks: 5 (125, 1545, 1203, 826, 1447) | ATLAS-15k | 88.1 | 85.7 | +2.5 [−0.3, +4.8] | 4.1 | 6.7 | **−2.5 [−3.9, −1.2]** | 89.6 | 87.6 |
| all windows, first readings, against sheetwalk: 7 (800, 1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 83.4 | 84.6 | −1.2 [−4.0, +1.1] | 5.4 | 9.8 | **−4.4 [−6.0, −3.1]** | 82.5 | 88.0 |
| all windows, first readings, against max-unroll: 6 (1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 84.1 | 89.5 | **−5.3 [−9.6, −2.9]** | 5.5 | 4.8 | +0.7 [−0.1, +1.7] | 85.8 | 90.5 |
| all windows, first readings, against TurnLinks: 7 (800, 1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 83.4 | 86.3 | **−2.9 [−5.9, −0.5]** | 5.4 | 6.3 | −1.0 [−2.0, +0.2] | 82.5 | 90.3 |
| all windows, last readings, against sheetwalk: 7 (800, 1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 89.2 | 84.6 | **+4.6 [+2.7, +6.3]** | 3.8 | 9.8 | **−5.9 [−7.4, −4.8]** | 92.7 | 88.0 |
| all but PHerc. 1218, last readings, against sheetwalk: 6 (800, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 90.8 | 85.9 | **+4.8 [+2.9, +6.5]** | 3.0 | 9.2 | **−6.2 [−7.8, −5.0]** | 93.7 | 89.0 |
| all windows, last readings, against max-unroll: 6 (1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 88.1 | 89.5 | −1.3 [−5.1, +0.6] | 4.2 | 4.8 | −0.6 [−1.6, +0.5] | 89.6 | 90.5 |
| all windows, last readings, against TurnLinks: 7 (800, 1218, 125, 1545, 1203, 826, 1447) | ATLAS-15k | 89.2 | 86.3 | **+2.9 [+0.9, +4.5]** | 3.8 | 6.3 | **−2.5 [−3.4, −1.6]** | 92.7 | 90.3 |
| **the windows with their first readings, as entered, against sheetwalk (the verdict)**: 3 (1545, 1203, 1447) | ATLAS-30K | 95.8 | 91.8 | **+4.0 [+1.2, +6.0]** | 0.4 | 2.9 | **−2.5 [−4.1, −1.7]** | 96.8 | 93.9 |
| the same without PHerc. 1447: 2 (1545, 1203) | ATLAS-30K | 94.1 | 88.8 | **+5.3 [+1.1, +8.3]** | 0.6 | 4.0 | **−3.5 [−5.8, −2.2]** | 89.5 | 82.3 |
| the same windows with `--settle`: 2 (1545, 1203) | ATLAS-30K | 94.1 | 88.8 | **+5.3 [+1.5, +8.3]** | 0.7 | 4.0 | **−3.3 [−5.7, −2.1]** | 89.6 | 82.3 |
| the same windows with the first setting of the anchor, without `--settle`: 2 (1545, 1203) | ATLAS-30K | 93.9 | 88.8 | **+5.1 [+0.2, +8.1]** | 0.8 | 4.0 | **−3.2 [−5.4, −2.0]** | 89.1 | 82.3 |
| the entry of 29 December, 18:34 (aligned to the CT, `--settle`): 2 (1545, 1203) | ATLAS-30K | 89.6 | 88.8 | +0.8 [−3.1, +2.9] | 4.5 | 4.0 | +0.4 [−1.6, +2.5] | 85.8 | 82.3 |
| that entry without `--settle`: 2 (1545, 1203) | ATLAS-30K | 89.4 | 88.8 | +0.5 [−2.9, +2.6] | 4.5 | 4.0 | +0.5 [−1.7, +2.4] | 85.3 | 82.3 |
| **the windows with their first readings, as entered, against max-unroll**: 3 (1545, 1203, 1447) | ATLAS-30K | 95.8 | 96.0 | −0.2 [−1.3, +2.4] | 0.4 | 1.3 | **−0.9 [−2.4, −0.2]** | 96.8 | 97.4 |
| the same, against the parts its author calls trusted or most likely: 3 (1545, 1203, 1447) | ATLAS-30K | 95.8 | 96.0 | −0.2 [−1.3, +2.4] | 0.4 | 1.3 | **−0.8 [−2.3, −0.2]** | 96.8 | 97.4 |
| the entry of 18:34, against max-unroll: 2 (1545, 1203) | ATLAS-30K | 89.6 | 94.3 | **−4.6 [−6.6, −2.7]** | 4.5 | 1.9 | **+2.6 [+1.2, +4.2]** | 85.8 | 91.3 |
| max-unroll (as "ours") against sheetwalk, the same windows: 3 (1545, 1203, 1447) | ATLAS-30K | 96.0 | 91.8 | **+4.2 [+1.5, +5.5]** | 1.3 | 2.9 | **−1.7 [−2.6, −0.8]** | 97.4 | 93.9 |
| **the windows with their first readings, as entered, against TurnLinks** (rule of 31 December, 02:57): 3 (1545, 1203, 1447) | ATLAS-30K | 95.8 | 93.6 | **+2.2 [+1.0, +4.2]** | 0.4 | 2.0 | **−1.6 [−3.0, −0.9]** | 96.8 | 95.4 |
| TurnLinks (as "ours") against sheetwalk, the same windows: 3 (1545, 1203, 1447) | ATLAS-30K | 93.6 | 91.8 | +1.8 [−0.1, +2.5] | 2.0 | 2.9 | **−1.0 [−1.8, −0.4]** | 95.4 | 93.9 |
| TurnLinks (as "ours") against max-unroll, the same windows: 3 (1545, 1203, 1447) | ATLAS-30K | 93.6 | 96.0 | **−2.4 [−3.0, −1.4]** | 2.0 | 1.3 | +0.7 [−0.3, +1.1] | 95.4 | 97.4 |
| the same windows, cut with `pelurus surfaces` as released, a later reading, against sheetwalk: 2 (1545, 1203) | ATLAS-30K | 94.8 | 88.8 | **+6.0 [+1.6, +8.9]** | 0.5 | 4.0 | **−3.5 [−5.7, −2.3]** | 90.7 | 82.3 |
| that later reading against max-unroll: 2 (1545, 1203) | ATLAS-30K | 94.8 | 94.3 | +0.5 [−1.0, +4.0] | 0.5 | 1.9 | **−1.3 [−3.5, −0.4]** | 90.7 | 91.3 |
| that later reading against TurnLinks: 2 (1545, 1203) | ATLAS-30K | 94.8 | 91.2 | **+3.6 [+1.5, +6.3]** | 0.5 | 2.7 | **−2.2 [−4.2, −1.2]** | 90.7 | 86.7 |
| **PHerc. 1545 and 1203 (rule of 30 December, 14:36), against villa's sheet graph**: 2 (1545, 1203) | ATLAS-30K | 94.1 | 97.0 | −2.9 [−4.7, +1.2] | 0.6 | 1.4 | **−0.9 [−2.1, −0.4]** | 89.5 | 95.5 |
| the windows first read after the rule of 29 December, 02:40, first readings, against sheetwalk: 4 (125, 1545, 1203, 1447) | ATLAS-30K | 92.6 | 90.1 | +2.5 [−0.3, +4.1] | 1.8 | 3.9 | **−2.1 [−3.4, −0.7]** | 94.3 | 92.3 |
| the same, against max-unroll: 4 (125, 1545, 1203, 1447) | ATLAS-30K | 92.6 | 95.3 | **−2.6 [−4.6, −0.7]** | 1.8 | 1.5 | +0.2 [−1.0, +1.4] | 94.3 | 96.6 |
| the same, against TurnLinks: 4 (125, 1545, 1203, 1447) | ATLAS-30K | 92.6 | 92.2 | +0.4 [−1.2, +1.9] | 1.8 | 2.6 | −0.8 [−2.2, +0.3] | 94.3 | 94.1 |
| all windows, first readings, against sheetwalk: 6 (800, 1218, 125, 1545, 1203, 1447) | ATLAS-30K | 88.7 | 87.7 | +1.0 [−1.1, +2.7] | 3.1 | 5.5 | **−2.4 [−3.7, −1.4]** | 84.4 | 86.2 |
| all windows, first readings, against max-unroll: 5 (1218, 125, 1545, 1203, 1447) | ATLAS-30K | 90.3 | 93.7 | **−3.4 [−5.6, −1.7]** | 2.7 | 2.4 | +0.3 [−1.1, +1.3] | 91.7 | 94.8 |
| all windows, first readings, against TurnLinks: 6 (800, 1218, 125, 1545, 1203, 1447) | ATLAS-30K | 88.7 | 90.7 | **−1.9 [−3.4, −0.7]** | 3.1 | 3.5 | −0.4 [−1.4, +0.4] | 84.4 | 90.7 |
| all windows, last readings, against sheetwalk: 6 (800, 1218, 125, 1545, 1203, 1447) | ATLAS-30K | 93.5 | 87.7 | **+5.7 [+4.1, +8.0]** | 1.5 | 5.5 | **−4.0 [−5.2, −3.3]** | 94.7 | 86.2 |
| all but PHerc. 1218, last readings, against sheetwalk: 5 (800, 125, 1545, 1203, 1447) | ATLAS-30K | 95.3 | 88.9 | **+6.3 [+4.3, +8.2]** | 0.7 | 5.1 | **−4.3 [−5.6, −3.5]** | 95.3 | 86.5 |
| all windows, last readings, against max-unroll: 5 (1218, 125, 1545, 1203, 1447) | ATLAS-30K | 93.2 | 93.7 | −0.5 [−1.8, +1.9] | 1.4 | 2.4 | **−1.0 [−2.5, −0.3]** | 94.0 | 94.8 |
| all windows, last readings, against TurnLinks: 6 (800, 1218, 125, 1545, 1203, 1447) | ATLAS-30K | 93.5 | 90.7 | **+2.8 [+1.8, +4.6]** | 1.5 | 3.5 | **−2.0 [−2.9, −1.5]** | 94.7 | 90.7 |

*First reading* means the first scoring of a window. On PHerc. 1545, 1203 and 826 the entry was cut with our research code, and what the released command gives there was read later; on PHerc. 1447 the entry itself was cut with the released command, as a rule had fixed before that window was read, and the cut of our research code was scored first, with the same numbers ([which code made which numbers](#which-code-made-which-numbers)).

**The verdict, as the rule puts it: in the mean of the four windows, each with its first reading (PHerc. 1545, 1203, 826 and 1447), pelurus is better than sheetwalk.** Right area in %: 90.2 against 85.2 with ATLAS-15k (+5.0 [2.6, 7.0]) and 95.8 against 91.8 with ATLAS-30K (+4.0 [1.2, 6.0]); only three of the windows have patches of ATLAS-30K. Slipped, in % of what is met: 3.3 against 9.8 with ATLAS-15k (−6.5 [−8.8, −4.8]) and 0.4 against 2.9 with ATLAS-30K (−2.5 [−4.1, −1.7]).

**It cannot be told from max-unroll:** 90.2 against 90.0 with ATLAS-15k (+0.2 [−4.6, 2.5]) and 95.8 against 96.0 with ATLAS-30K (−0.2 [−1.3, 2.4]); slipped 3.3 against 4.0 with ATLAS-15k (−0.7 [−1.5, 0.3]) and 0.4 against 1.3 with ATLAS-30K (−0.9 [−2.4, −0.2]).

**It is better than TurnLinks:** 90.2 against 85.8 with ATLAS-15k (+4.4 [1.4, 6.9]) and 95.8 against 93.6 with ATLAS-30K (+2.2 [1.0, 4.2]); slipped 3.3 against 6.4 with ATLAS-15k (−3.0 [−4.4, −1.6]) and 0.4 against 2.0 with ATLAS-30K (−1.6 [−3.0, −0.9]). TurnLinks' windings of the prize scrolls came out on 29 and 30 December. We wrote the rule for this comparison before we had downloaded any of them, but when all our own scores were known ([rules](RULES.md), 31 December, 02:57). By the area that is right TurnLinks itself cannot be told from sheetwalk (+0.6 [−0.4, 1.9] and +1.8 [−0.1, 2.5]), whose windings it had used here as a witness; it slips less (−3.4 [−5.6, −2.1] and −1.0 [−1.8, −0.4]). It is worse than max-unroll (−4.2 [−8.3, −1.3] and −2.4 [−3.0, −1.4]). As a check of our reading: of the area that it meets, TurnLinks keeps 92.1 % on one winding and sheetwalk 89.4 (ATLAS-15k, medians over the seven windows of this section); its author [reports](https://github.com/marttibot/turnlinks/blob/main/docs/PRIZE_SCROLLS.md) 92.7 and 89.7 for the same share with ATLAS-15k, as medians of ten whole scrolls.

**That lead holds for these four windows, not for all.** In the three windows that we had lost at first, TurnLinks is ahead of our first readings: 94.0 against 79.2 on PHerc. 800, 81.7 against 64.3 on PHerc. 1218, 85.2 against 79.7 on PHerc. 125 with ATLAS-15k, and 90.0 against 81.2 on PHerc. 800, 85.3 against 80.9 on PHerc. 1218, 88.1 against 83.1 on PHerc. 125 with ATLAS-30K. So over all windows with their first readings it is ahead of pelurus, 86.3 against 83.4 with ATLAS-15k (−2.9 [−5.9, −0.5], seven windows) and 90.7 against 88.7 with ATLAS-30K (−1.9 [−3.4, −0.7], six windows); by the stricter count below only the one with ATLAS-30K stays beyond zero. With the last readings, three of which came after changes to our method, pelurus is ahead (+2.9 [0.9, 4.5] and +2.8 [1.8, 4.6]). On PHerc. 1218 TurnLinks is still higher than our last reading (81.7 and 85.3 against 79.9 and 84.5), too close to tell.

**Against villa's own sheet graph,** which we ran in two of these windows, PHerc. 1545 and 1203, afterwards ([rules](RULES.md), 30 December, 14:36), pelurus cannot be told from it: 92.3 against 93.9 with ATLAS-15k (−1.6 [−2.9, 0.9]) and 94.1 against 97.0 with ATLAS-30K (−2.9 [−4.7, 1.2]); slipped 3.0 against 4.9 with ATLAS-15k (−1.9 [−3.8, −0.9]) and 0.6 against 1.4 with ATLAS-30K (−0.9 [−2.1, −0.4]). The surfaces are the ones that `pelurus import` and `pelurus surfaces` cut from it, not aligned to the scan, the better of the two ways (92.6 on PHerc. 1545 and 95.1 on PHerc. 1203 with ATLAS-15k, 95.2 on PHerc. 1545 and 98.7 on PHerc. 1203 with ATLAS-30K); the other way gives 93.7 and 96.4 in the mean. They were cut with the released command; our own field, cut with the same command, has 93.1 and 94.8 in the mean there. On PHerc. 139 it was ahead of pelurus ([test 8](#8-pherc-139-atlas-patches-the-test-of-the-alignment-step)).

**The graph's surfaces next to the other three,** right area in the mean of the same windows, ATLAS-15k and 30K: they are better than sheetwalk's (+9.9 [7.0, 11.6] and +8.2 [5.0, 10.2]; slipped −5.3 [−7.2, −2.7] and −2.6 [−4.3, −1.7]), they are better than max-unroll's (+6.8 [2.9, 9.4] and +2.7 [1.3, 4.7]; slipped −0.6 [−2.1, 1.4] and −0.4 [−1.5, 0.1]), and they are better than TurnLinks' (+7.6 [5.0, 9.5] and +5.7 [3.5, 7.3]; slipped −2.5 [−4.3, 0.1] and −1.3 [−2.3, −0.7]). By the stricter count of the next paragraph these leads in right area hold: sheetwalk [7.6, 12.2] and [1.0, 15.3], max-unroll [2.8, 10.8] and [0.8, 4.7], TurnLinks [5.2, 10.1] and [2.3, 9.2]. This comparison was not in the rule. Of two neighbouring sheets the outer one has the larger number more often with the graph than with pelurus, because the graph more often has a surface on both; in the share with the same or a reversed number the two cannot be told apart ([below](#do-neighbouring-sheets-get-different-numbers)).

**Few blocks.** With ATLAS-15k a window has 5 to 8 blocks to draw from, with ATLAS-30K 4, and drawing so few again gives intervals that are too narrow. A jackknife over the same blocks, with the t distribution, gives for the mean, ATLAS-15k and 30K: against sheetwalk [1.4, 8.6] and [0.3, 7.8], against max-unroll [−4.7, 5.2] and [−2.5, 2.1], against TurnLinks [−0.3, 9.2] and [0.3, 4.1], against villa's sheet graph in PHerc. 1545 and 1203 [−3.6, 0.4] and [−6.9, 1.1]; slipped, against sheetwalk [−8.7, −4.3] and [−4.2, −0.9], against max-unroll [−1.8, 0.3] and [−2.3, 0.6], against TurnLinks [−4.9, −1.2] and [−3.2, 0.1]. The verdicts above are those of the rule; by this stricter count the smaller share of slips against max-unroll, TurnLinks and villa's sheet graph with ATLAS-30K and the lead over TurnLinks with ATLAS-15k are no longer certain. Single windows have as few blocks: of the 32 differences between the first readings of these windows and the other methods that are bold above, 15 reach across zero by it: on PHerc. 1545 the slips against TurnLinks (15k), villa's sheet graph (15k) and max-unroll (30K); on PHerc. 1203 the right area against sheetwalk (30K), TurnLinks (30K) and villa's sheet graph (30K), the slips against max-unroll (15k), TurnLinks (15k), villa's sheet graph (15k), sheetwalk (30K) and TurnLinks (30K); on PHerc. 826 the right area against max-unroll (15k), the slips against max-unroll (15k); on PHerc. 1447 the right area against TurnLinks (30K), the slips against sheetwalk (30K). (`judge_windows.py compare` prints both intervals. The ends of the drawn ones move by up to half a point with the draw.)

By the rule of 29 December, 02:40 the mean would also hold PHerc. 125, with its first reading. Then the difference is +3.2 [0.8, 5.2] and +2.5 [−0.3, 4.1] to sheetwalk, +2.5 [−0.3, 4.8] and +0.4 [−1.2, 1.9] to TurnLinks and −2.1 [−6.4, 0.0] and −2.6 [−4.6, −0.7] to max-unroll (ATLAS-15k and 30K): pelurus is better than sheetwalk with ATLAS-15k and cannot be told from it with ATLAS-30K, it cannot be told from TurnLinks, and it is worse than max-unroll. The field that this rule had named as the entry for the windows after PHerc. 125, aligned to the scan and with the air left in, was not judged.

PHerc. 813, for which our forecast was the lowest (66 to 82 % with ATLAS-15k), was given up on 30 December at 14:36, after PHerc. 1545 and 1203 had been judged, to make room for villa's sheet graph there, and PHerc. 358 at 20:13, before any of it had been read, for a fit with inputs from that graph ([rules](RULES.md)). By the list in the rules PHerc. 813 and 826 should have come before PHerc. 1203 ([the order](RULES.md#test-6-grand-prize-scrolls)).

The entry of 29 December, 18:34, aligned to the CT and settled, **would have got another verdict:** it cannot be told from sheetwalk on the three of these windows where we made it: 79.5 against 81.3 with ATLAS-15k (−1.8 [−6.4, 1.4]) and 89.6 against 88.8 with ATLAS-30K (+0.8 [−3.1, 2.9]). Next to TurnLinks it has 79.5 against 81.8 with ATLAS-15k (−2.3 [−7.6, 1.5]) and 89.6 against 91.2 with ATLAS-30K (−1.6 [−4.1, −0.2]); not settled, the difference is −2.8 [−8.2, 1.2] and −1.9 [−3.7, −0.4]. Our forecast for that entry was missed in all five values, each time too high: 86.2 on PHerc. 1545 with ATLAS-15k (forecast 88 to 95), 84.8 on PHerc. 1545 with ATLAS-30K (forecast 87 to 94), 83.8 on PHerc. 1203 with ATLAS-15k (forecast 88 to 95), 94.5 on PHerc. 1203 with ATLAS-30K (forecast 95 to 99) and 68.4 on PHerc. 826 with ATLAS-15k (forecast 82 to 92). Settling was to bring 2 to 8 points in a window (29 December, 17:34) and brought 0.1 to 0.5.

**What `--anchor` does here:** next to the same field lined up with the CT alone it helps, on the three of these windows where we made both, both cut with our research code: right area 87.3 against 79.0 with ATLAS-15k (+8.3 [6.4, 11.3]) and 94.1 against 89.4 with ATLAS-30K (+4.7 [2.0, 9.3]). The stricter count over few blocks gives [5.3, 11.3] and [−1.4, 10.9]. In PHerc. 1545, 1203, 826 and 1447 88, 86, 79 and 98 % of the tiles found a sheet in the prediction, with a median agreement of 0.36, 0.38, 0.36 and 0.61 (the rule asked for half of the tiles and 0.25).

With the first setting of the tie, and without `--settle`, the verdict is the same: 88.5 against 81.3 with ATLAS-15k (+7.2 [4.3, 9.5]) and 93.9 against 88.8 with ATLAS-30K (+5.1 [0.2, 8.1]).

Our forecast for what we entered (29 December, 23:43) held for 4 of 7 values of the right area; outside it are PHerc. 1545 with ATLAS-15k (91.5, forecast 82 to 90), PHerc. 1203 with ATLAS-30K (99.8, forecast 95 to 99) and PHerc. 1447 with ATLAS-30K (99.1, forecast 96 to 99). For the mean difference to sheetwalk we had said −1 to +7; it came to +5.0 and +4.0. For the mean difference to max-unroll we had said −2 to +10; it came to +0.2 and −0.2.

**What the last steps do** in these windows, right and slipped in %. The first column is what we entered. The others have the same field, solved in the same way, with another last step. On PHerc. 1447 the entry was cut with `pelurus surfaces` as released ([rules](RULES.md), 30 December, 17:07), the later columns with our research code.

| right, slipped | patches | as entered | the same, cut with our research code | with `--settle` | first setting of the anchor, no `--settle` | aligned to the CT instead of tied to the sheets, `--settle` | the same without `--settle` | as entered, but cut with `pelurus surfaces` as it was before 30 December, 17:07 | as entered, but cut with `pelurus surfaces` as released |
|---|---|---|---|---|---|---|---|---|---|
| PHerc. 1545, 8000–9499 | ATLAS-15k | 91.5, 3.5 | – | 91.3, 3.9 | 93.0, 4.2 | 86.2, 9.8 | 85.7, 10.0 | 91.1, 3.0 | 91.8, 3.1 |
| PHerc. 1545, 8000–9499 | ATLAS-30K | 88.4, 1.1 | – | 88.5, 1.3 | 88.0, 1.6 | 84.8, 6.7 | 84.4, 6.9 | 88.8, 1.0 | 89.6, 1.0 |
| PHerc. 1203, 6000–7499 | ATLAS-15k | 93.0, 2.5 | – | 93.1, 2.5 | 91.9, 3.3 | 83.8, 11.1 | 83.4, 11.2 | 94.3, 2.5 | 94.3, 2.5 |
| PHerc. 1203, 6000–7499 | ATLAS-30K | 99.8, 0.0 | – | 99.8, 0.0 | 99.8, 0.1 | 94.5, 2.2 | 94.3, 2.1 | 99.9, 0.1 | 99.9, 0.1 |
| PHerc. 826, 6000–7499 | ATLAS-15k | 77.4, 6.4 | – | 77.2, 6.8 | 80.5, 5.0 | 68.4, 18.5 | 67.9, 18.4 | 79.4, 7.4 | 85.3, 7.4 |
| PHerc. 1447, 4000–5499 | ATLAS-15k | 98.9, 0.9 | 98.9, 0.9 | – | – | – | – | – | – |
| PHerc. 1447, 4000–5499 | ATLAS-30K | 99.1, 0.1 | 99.1, 0.1 | – | – | – | – | – | – |

### Do neighbouring sheets get different numbers?

sheetvote's judge compares numbers inside one patch. If two neighbouring sheets both get the number 40, every patch on them stays on one winding, and the judge sees
nothing wrong. `--anchor` can make such double numbers ([METHOD.md](METHOD.md#tying-the-tiles-to-the-predicted-sheets)). So we counted two things ourselves. The rules were written before these numbers were known, but
after PHerc. 1545 and 1203 had been judged and before PHerc. 826 was ([RULES.md](RULES.md), 30 December, 10:45 and 11:08), and no setting was changed because of them.

**In our own field.** The share of the points of the ATLAS-15k patches whose neighbouring sheet, 0.75 to 1.5 windings further across the sheets in the field before the
tie, has the same number after it, or one in the wrong order: **17.4 % on PHerc. 1545 and 9.3 % on PHerc. 1203**, 9.4 % on PHerc. 826 and 1.3 % on PHerc. 1447, which were read later, and 14.1 % on
PHerc. 125, where the step was built. Our forecast for the first two was 10 to 18 and 5 to 12 %. This count cannot tell a sheet that lost its number from a winding that the model had invented and that is rightly gone.

**Pelurus, sheetwalk and max-unroll, at the patches** (villa's sheet graph and TurnLinks stand below the table)**.** Where two patches of ATLAS face each other across the sheets, 8 to 40 voxels apart, they lie on two different sheets, and the
outer one has to have the larger number. *Right* is the share of the points where it has. A point is wrong if the two numbers are the same or reversed, and also if one
of the two sheets has no surface. The judge's way of finding a number is used unchanged, with the patches of both sets; our surfaces are those of the research cutter in every window:

| % of the points | right: pelurus | sheetwalk | max-unroll | same or reversed, where both have a number: pelurus | sheetwalk | max-unroll |
|---|---|---|---|---|---|---|
| PHerc. 1545, 103,628 points | 80.7 | 77.6 | 80.4 | 2.2 | 1.7 | 4.2 |
| PHerc. 1203, 63,052 points | 92.9 | 90.4 | 87.4 | 0.1 | 0.3 | 1.6 |
| **mean of the two, the main number by the rule** | 86.8 | 84.0 | 83.9 | 1.2 | 1.0 | 2.9 |
| pelurus minus the other | | +2.8 [−3.3, +7.3] | +2.9 [−0.6, +8.2] | | +0.1 [−0.4, +0.4] | **−1.8 [−2.6, −0.8]** |
| PHerc. 826, 38,527 points, read later | 71.9 | 78.0 | 73.3 | 9.4 | 11.8 | 15.5 |
| PHerc. 1447, 394,862 points, read later | 98.6 | 96.9 | 98.7 | 0.1 | 0.2 | 0.4 |
| **mean of the four** | 86.1 | 85.7 | 85.0 | 3.0 | 3.5 | 5.4 |
| pelurus minus the other | | +0.3 [−3.4, +3.5] | +1.1 [−1.4, +4.1] | | −0.6 [−4.9, +0.5] | **−2.5 [−9.1, −0.3]** |
| *PHerc. 125, development, 104,374 points* | 87.5 | 83.0 | 88.6 | 1.2 | 2.3 | 3.2 |

- **The shares that are right cannot be told apart** in either mean. On PHerc. 826 alone sheetwalk is ahead of pelurus (+6.1 [0.3, 14.5]), on PHerc. 1447 pelurus is ahead
  of sheetwalk (+1.7 [1.1, 2.2]). Same or reversed numbers are rarer with pelurus than with max-unroll; against sheetwalk there is no difference that we can tell.
- **villa's sheet graph,** at the same points of PHerc. 1545 and 1203 ([rules](RULES.md), 30 December, 14:36): right at 95.9 %, pelurus 86.8 (means of the two), −9.0 [−12.0, −4.4]: the graph is ahead. The same or a reversed number at 0.8 against 1.2 %, +0.3 [−0.0, +0.5]: cannot be told apart.
- **TurnLinks,** at the same points of PHerc. 1545, 1203, 826 and 1447 ([rules](RULES.md), 31 December, 02:57): right at 80.6, 90.3, 66.0 and 97.7 %, in the mean 83.6 where pelurus has 86.1, +2.4 [−1.8, +6.3]: cannot be told apart. The
  same or a reversed number at 2.9 against 3.0 %.
- **Most of what is wrong is a missing surface** on one of the two sheets, except on PHerc. 826 with sheetwalk and max-unroll, where it is about half: 17.4 % of the points of PHerc. 1545, 7.0 % of those of PHerc. 1203, 20.6 % of those of PHerc. 826 and 1.2 % of those of PHerc. 1447
  with pelurus, 21.0, 9.3, 11.6 and 2.9 % with sheetwalk, 16.0, 11.2, 13.3 and 0.8 % with max-unroll. A double number mostly ends like that, because only one of the two sheets gets the surface.
- **Against us:** how many sheets lie between two patches is not known, so a step of two counts as right where one would be. Less than 7 voxels per number means too many
  numbers. That is so at 2.4, 2.6, 2.9 and 0.7 % of the pairs of PHerc. 1545, 1203, 826 and 1447 with pelurus, at 0.5, 1.5, 3.9 and 0.4 % with sheetwalk and at 0.6, 1.6, 0.9 and 0.7 % with max-unroll
  ([double_numbers.txt](../results/double_numbers.txt)).
- On PHerc. 826 the reversed numbers are mostly the same ones for the three methods of this table: of our 2,729 points 1,903 are reversed with all three. Probably the sheets fold back
  there, and then the outer of two points need not have the larger number.
- The forecasts for the share that is right held for the mean of the two (75 to 88 %, sheetwalk 72 to 86, max-unroll 78 to 90). Same or reversed numbers we had expected in 4 to 12 % with pelurus.

**How two sheets come to share a number, and what did not help.** Later we looked at the places on PHerc. 125 where a surface is missing. Just inside the lost sheet the
correction falls by 0.6 to 0.9 windings within 8 voxels, and that costs nothing: only whole windings between two boxes have a price, and the fall is spread over two of
them. We tried four remedies on this window, which is development data. The first line is the setting in use:

| points of the ATLAS-15k patches, % | right number | number shared with the next sheet | what else happens |
|---|---|---|---|
| as it is | 95.2 | 14.1 | |
| a fall of one winding costs three times as much | 94.3 | 9.0 | |
| a fall of one winding costs ten times as much | 93.7 | 1.6 | the count drifts by −6 to +9 windings from the axis to the rim |
| a price that grows with the size of the change (middle 40 % of the window; in brackets, as it is) | 94.1 (95.2) | 6.5 (17.2) | from one winding to the next the number jumps by two or more at 12.3 % of the places (6.3) |
| boxes between two sheets count less (one thin slab) | 97.6 (96.1) | 31.9 (12.3) | |
| places one winding apart are tied to each other | 92.7 | 12.9 | |
| the same, twice as strong | 92.7 | 11.1 | |

Fewer shared numbers were always paid for with fewer right ones, and in two cases with a count that drifts or numbers that are skipped. So the step stayed as it was.

### Three windows whose later readings stand in our tables

We repaired the method because of what we saw in these three. They are development, not a test, from their second reading on. PHerc. 826 was read again too
([below](#pherc-826-and-a-repair-of-the-cutter)); there the tables keep the first reading.

| window | reading | patches | right: pelurus | sheetwalk | max-unroll | TurnLinks | slipped: pelurus | sheetwalk | max-unroll | TurnLinks |
|---|---|---|---|---|---|---|---|---|---|---|
| PHerc. 800, 11000–12499 | first, not aligned | 855 of ATLAS-15k | 79.2 | 91.0 | – | 94.0 | 4.7 | 5.4 | – | 2.6 |
| PHerc. 800, 11000–12499 | second, aligned | 855 of ATLAS-15k | 95.8 | 91.0 | – | 94.0 | 1.7 | 5.4 | – | 2.6 |
| PHerc. 800, 11000–12499 | first, not aligned | 2,389 of ATLAS-30K | 81.2 | 84.5 | – | 90.0 | 5.1 | 9.6 | – | 4.9 |
| PHerc. 800, 11000–12499 | second, aligned | 2,389 of ATLAS-30K | 95.0 | 84.5 | – | 90.0 | 2.2 | 9.6 | – | 4.9 |
| PHerc. 1218, 11000–12499 | first, not aligned | 138 of ATLAS-15k | 64.3 | 76.8 | 85.9 | 81.7 | 12.1 | 13.1 | 8.3 | 8.2 |
| PHerc. 1218, 11000–12499 | second, `W = k` followed, not aligned | 138 of ATLAS-15k | 79.9 | 76.8 | 85.9 | 81.7 | 9.0 | 13.1 | 8.3 | 8.2 |
| PHerc. 1218, 11000–12499 | first, not aligned | 239 of ATLAS-30K | 80.9 | 81.6 | 87.3 | 85.3 | 6.3 | 7.9 | 5.8 | 5.6 |
| PHerc. 1218, 11000–12499 | second, `W = k` followed, not aligned | 239 of ATLAS-30K | 84.5 | 81.6 | 87.3 | 85.3 | 5.6 | 7.9 | 5.8 | 5.6 |
| PHerc. 125, 8000–9499 | first, aligned to the CT | 167 of ATLAS-15k | 79.7 | 83.9 | 91.0 | 85.2 | 7.4 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | first, the same field not aligned | 167 of ATLAS-15k | 81.9 | 83.9 | 91.0 | 85.2 | 5.4 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | second, `--settle` | 167 of ATLAS-15k | 80.5 | 83.9 | 91.0 | 85.2 | 7.2 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | third, aligned to the CT, no air | 167 of ATLAS-15k | 81.8 | 83.9 | 91.0 | 85.2 | 9.1 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | the third with `--settle` | 167 of ATLAS-15k | 83.0 | 83.9 | 91.0 | 85.2 | 8.1 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | fourth, the same with `a = 1` | 167 of ATLAS-15k | 82.0 | 83.9 | 91.0 | 85.2 | 7.6 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | last, no air, `--anchor` | 167 of ATLAS-15k | 88.1 | 83.9 | 91.0 | 85.2 | 3.0 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | the same with `--settle` | 167 of ATLAS-15k | 88.3 | 83.9 | 91.0 | 85.2 | 3.0 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | the first setting of the anchor, no `--settle` | 167 of ATLAS-15k | 86.2 | 83.9 | 91.0 | 85.2 | 4.1 | 10.6 | 4.2 | 8.0 |
| PHerc. 125, 8000–9499 | first, aligned to the CT | 198 of ATLAS-30K | 83.1 | 85.0 | 93.2 | 88.1 | 5.9 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | first, the same field not aligned | 198 of ATLAS-30K | 80.7 | 85.0 | 93.2 | 88.1 | 4.8 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | second, `--settle` | 198 of ATLAS-30K | 83.5 | 85.0 | 93.2 | 88.1 | 5.9 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | third, aligned to the CT, no air | 198 of ATLAS-30K | 82.1 | 85.0 | 93.2 | 88.1 | 9.5 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | the third with `--settle` | 198 of ATLAS-30K | 82.8 | 85.0 | 93.2 | 88.1 | 9.3 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | fourth, the same with `a = 1` | 198 of ATLAS-30K | 85.0 | 85.0 | 93.2 | 88.1 | 6.1 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | last, no air, `--anchor` | 198 of ATLAS-30K | 94.0 | 85.0 | 93.2 | 88.1 | 0.3 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | the same with `--settle` | 198 of ATLAS-30K | 94.1 | 85.0 | 93.2 | 88.1 | 0.3 | 6.9 | 2.3 | 4.7 |
| PHerc. 125, 8000–9499 | the first setting of the anchor, no `--settle` | 198 of ATLAS-30K | 93.1 | 85.0 | 93.2 | 88.1 | 0.7 | 6.9 | 2.3 | 4.7 |

- **On PHerc. 1218 we lost the first reading.** The second cannot be told from sheetwalk by the area that is right, and it slips
  less in both sets. max-unroll is better than either reading with ATLAS-15k.
- **On PHerc. 1218 the field is the same in both readings.** What we changed is how surfaces are cut from it. At first we walked along straight
  rays from the axis, which loses sheets that fold back or run along the ray. Now we follow `W = k` through every slice. We
  changed this after seeing the loss, so the second reading is weaker evidence.
- **On PHerc. 800 we lost the first reading as well,** cut the new way. Our surfaces met 83 % of the ATLAS-15k area and sheetwalk's
  96 %: the count ran away from the sheets by about one winding in a hundred, so that over wide stretches `W = k` lay between two
  sheets. The scan shows this without labels, and the [alignment step](METHOD.md#taking-out-the-drift) takes it out. It was built
  because of this window. Its second reading is therefore development and not a test; test 8 and the windows in the first table are
  the tests.
- **On PHerc. 125 we stayed behind in both readings that counted.** 79.7 % of the ATLAS-15k area stayed on one winding, then 80.5 with `--settle`;
  sheetwalk has 83.9, a gap that the interval leaves open, and max-unroll is eleven points ahead. Aligning the count to the scan
  had changed nothing that can be told (−2.1 [−6.1, +1.9] with ATLAS-15k, +2.4 [−4.6, +6.1] with ATLAS-30K, against the same field not aligned). From there on the window was development.
  First the count turned out short at the rim, where the network had read the air around the roll as papyrus. Without that air it was 81.8 %
  in place of 79.7, and with ATLAS-30K 82.1 in place of 83.1; neither change can be told from zero (+2.1 [−3.4, +8.1] and −1.0 [−3.4, +5.6]), and we kept the step
  because our rule for it was met, by a hair.
  What remained was a matter of position. Inside a patch the count was right at 98 % of the points, but the surfaces lay beside their sheets,
  because this scan gives the alignment next to nothing to hold on to (coherence 0.07). Tied to the predicted sheets it is 88.1 %
  (max-unroll 91.0), and 94.0 % with ATLAS-30K (max-unroll 93.2); neither difference can be told from zero. Both steps were fixed before any window of the first table had been judged.

### PHerc. 826, and a repair of the cutter

On PHerc. 826 max-unroll is far ahead of what we had entered, 87 against 77 % right. We looked for the reason with the same patches, so this window is
development from here on ([RULES.md](RULES.md), 30 December, 16:26 and 17:07).

| % of the area; in the first two rows of the points | met | right | slipped |
|---|---|---|---|
| the count itself, read at the 101,439 points of the patches | 99.6 | 84.5 | – |
| the lines `W = k` as they are drawn, in 14 slices | 92.6 | 86.7 | 6.4 |
| surfaces as entered, cut with our research code | 82.7 | 77.4 | 6.4 |
| `pelurus surfaces` before the repair | 85.7 | 79.4 | 7.4 |
| **`pelurus surfaces` as released** | 92.2 | 85.3 | 7.4 |
| max-unroll | 90.9 | 86.9 | 4.4 |
| sheetwalk | 91.3 | 75.9 | 16.8 |

*Right* in the first row: the count rounds to the number that most of the patch has, and the place where it is that whole number lies within 6 voxels across the sheet. By the number alone it is 89.9 %.

The lines had most of it, and the surfaces lost it. Two ways of tying the lines of neighbouring slices together, that of our research code and that of the package, dropped 7 to 10 % of the
area, each on other patches. In the package we found one reason. A column of a surface stays on its piece of papyrus from slice to slice. Where a fold grows, the sheet gets longer and its
columns drift apart, to 10 to 17 voxels in some patches, where 4 are meant. Nodes more than 12 voxels apart are dropped. Now a column is added wherever two are more than one and a half steps
apart, and the nodes are spaced so that nine slices out of ten have them close enough, not only the middle one. The field, the lines and their numbers did not change.

That is +6.0 [+1.7, +12.9] points against the command before, and +7.9 [+4.1, +14.2] against what we had entered; by the [stricter count](#6-grand-prize-scrolls-sheetvotes-judge) over six blocks [−1.0, +13.0] and [−0.2, +16.0]. With it pelurus cannot be told from max-unroll on this window by the area that is
right (−1.5 [−16.2, +3.8]), but it still slips more (7.4 against 4.4 %, +3.0 [+0.4, +10.5]). It is ahead of sheetwalk (+9.4 [+4.1, +15.0]). But
the repair was made on these very patches, so the tables and the verdict above keep the first reading. What is left lies in the count, as the first row shows.

### Which code made which numbers

The surfaces of PHerc. 1545, 1203 and 826 were cut with our research code, from fields that had been tied before `--anchor` was repaired (it had looked half a voxel beside the right place
in the surface prediction). The package that you install is newer. No window was solved again with it. But its command cut the same fields again and the judge read them once more, whatever would come out
([RULES.md](RULES.md), 30 December, 15:26 and 17:07). PHerc. 1545 and 1203 had no part in the choice of the repair.

| right, slipped, % | patches | as entered, in the tables above | `pelurus surfaces` before 30 December, 17:07 | `pelurus surfaces` as released | as released minus as entered, right |
|---|---|---|---|---|---|
| PHerc. 1545 | ATLAS-15k | 91.5, 3.5 | 91.1, 3.0 | 91.8, 3.1 | +0.3 [−0.8, +1.7] |
| PHerc. 1545 | ATLAS-30K | 88.4, 1.1 | 88.8, 1.0 | 89.6, 1.0 | **+1.3 [+0.0, +1.9]** |
| PHerc. 1203 | ATLAS-15k | 93.0, 2.5 | 94.3, 2.5 | 94.3, 2.5 | **+1.3 [+0.7, +2.3]** |
| PHerc. 1203 | ATLAS-30K | 99.8, 0.0 | 99.9, 0.1 | 99.9, 0.1 | +0.1 [−0.1, +0.3] |
| PHerc. 826, development from here on | ATLAS-15k | 77.4, 6.4 | 79.4, 7.4 | 85.3, 7.4 | **+7.9 [+4.1, +14.2]** |
| PHerc. 125, development | ATLAS-15k | 88.1, 3.0 | 93.0, 3.1 | 93.1, 3.1 | **+5.0 [+1.6, +10.2]** |
| PHerc. 125, development | ATLAS-30K | 94.0, 0.3 | 94.3, 0.3 | 94.6, 0.3 | **+0.6 [+0.2, +0.8]** |
| PHerc. 800, development | ATLAS-15k | 95.8, 1.7 | 95.8 | 95.8, 1.7 | +0.1 |
| PHerc. 800, development | ATLAS-30K | 95.0, 2.2 | 95.2 | 95.2, 2.3 | +0.2 |
| PHerc. 139, slices 5904–6767, aligned to the scan, development; difference to the command before | ATLAS-15k | – | 95.7, 1.9 | 95.8, 1.8 | 0.0 |
| PHerc. 139, slices 5904–6767, aligned to the scan, development; difference to the command before | ATLAS-30K | – | 96.3, 1.2 | 96.4, 1.1 | +0.1 |

In the mean of PHerc. 1545, 1203 and 826 the released command has 90.5 % with ATLAS-15k, and 94.8 % with ATLAS-30K, which PHerc. 826 does not have. That is ahead of sheetwalk and still not to be told from max-unroll with both sets ([all windows together](#6-grand-prize-scrolls-sheetvotes-judge)). It is no test: one of the three is the window on which the repair was made, and all three had been scored before.

PHerc. 1447 was cut with the released command from the start, by the rule of 17:07. Its field was tied with our research code, like those of the other windows, so it too comes from before the half-voxel repair. The surfaces have 98.9 % right with ATLAS-15k, 98.9 with our research code and 99.1 % right with ATLAS-30K, 99.1 with our research code.

PHerc. 1218 is not in this table: what the released command cuts there was not judged. On Scroll 1 the surfaces of test 10 were cut with the command as released, from a field that had been tied
before the half-voxel repair, and the rays of test 9 were written by `pelurus inputs` as it was before 17:07. Until the evening of 30 December `pelurus solve --anchor` also put the zero of some tiles at the
rim on the wrong side ([METHOD.md](METHOD.md#tying-the-tiles-to-the-predicted-sheets)). Our research code, which tied all these fields, never did.

`--settle` as a command had two faults until that evening: a winding with a hole in it was not moved at all, and on CW scrolls half of every winding was moved onto the next sheet inwards. No number here comes from the command. The settled
surfaces that were scored had been moved by a program of our own, which hands finished surfaces to the same step. Neither fault reached them: it leaves out the places without a surface, and the CW windings among them had been cut with our
research code, which begins them elsewhere.

But for the ready-made inputs of the dataset, the scored fits of villa's program had rays from before `pelurus inputs` began to cut them where the count is unsure (PHerc. 1545, 1203, 826, 800, 1218 and the first run on PHerc. 332), or rays of a
[script](../evaluation/window_inputs.py) that reads every arm along the same lines (PHerc. 139). The second run on PHerc. 332 had them cut almost as the command cuts them today. Of the ready-made inputs, those from villa's sheet graph have them cut
as the command cuts them, our own have them not cut (`--confidence 0`). The repair of the
cutter at 17:07 does not change what `pelurus inputs` writes.

### villa's spiral fitter in these windows

In five of them. The team's `fit_spiral.py` (villa `b294959`, 30,000 steps, one seed) gets patches and the numbers of their windings, made by
[sheetvote](https://github.com/samvsnvsn/sheetvote): `sheetvote spiral` cuts its patches wherever finished surfaces say that the winding changes, and tells the
fitter how many windings lie between the pieces. The patches are sheetvote's unless a table says otherwise. In the control the surfaces of sheetwalk 1.1.0 cut and
number them. In the second arm ours do, and nothing else changes. The third adds our rays and our outer shell, and learns the spacing of the windings from
the rays, with the counts and weights of the team's own ray recipe. *Right* is villa's own measure on the ATLAS patches: the share of their area that lies
within 0.45 winding and 6 voxels of the fitted spiral. By the rules a difference counts only if its interval leaves zero and it is at least 2 points.

**Two sets of patches.** sheetvote has published patches for the whole of each scroll (*published* in the table, `--patches`), and it can trace *new* ones in a
window, four to six times as many, lying over each other. Its own best fits have new ones. We had begun with the published ones, in the belief
that this was the same recipe, and saw the mistake on 30 December at 6 in the morning. From then on ([RULES](RULES.md), 30 December, 06:05) PHerc. 826, not yet
started, got new patches in every arm, and PHerc. 800 and 1218 were to be fitted a second time, with new patches in both arms and everything else as it was. PHerc. 1203 was to be
fitted as well; we gave that up to make room for two more fits of test 9, before any fit of it had begun ([RULES](RULES.md), 30 December, 07:57), and took it up again on 31 December for the comparison with villa's sheet graph below.

| window | patches in the input | judged on | sheetwalk's numbers (control) | **numbers from pelurus** | **numbers, rays and shell from pelurus** | numbers: difference | numbers, rays, shell: difference |
|---|---|---|---|---|---|---|---|
| PHerc. 800, 11000–12499 | new | 855 of ATLAS-15k | 84.8 | – | 88.7 | not run | **+3.9 [+2.3, +5.8]** |
| PHerc. 800, 11000–12499 | new | 2,392 of ATLAS-30K | 75.2 | – | 82.1 | not run | **+6.9 [+5.0, +9.5]** |
| PHerc. 800, 11000–12499 | published | 855 of ATLAS-15k | 83.3 | 84.9 | 88.4 | +1.6 [+0.7, +3.0] | **+5.1 [+3.2, +7.0]** |
| PHerc. 800, 11000–12499 | published | 2,392 of ATLAS-30K | 72.0 | 74.2 | 80.7 | **+2.2 [+0.9, +3.6]** | **+8.7 [+6.3, +11.2]** |
| PHerc. 1218, 11000–12499 | new | 135 of ATLAS-15k | 62.7 | – | 69.7 | not run | **+7.0 [+3.7, +11.5]** |
| PHerc. 1218, 11000–12499 | new | 235 of ATLAS-30K | 78.1 | – | 79.0 | not run | +1.0 [−5.9, +9.4] |
| PHerc. 1218, 11000–12499 | published | 135 of ATLAS-15k | 60.8 | 62.1 | 67.0 | +1.3 [−2.7, +4.1] | **+6.2 [+3.5, +8.4]** |
| PHerc. 1218, 11000–12499 | published | 235 of ATLAS-30K | 76.1 | 73.2 | 78.2 | −2.9 [−9.3, +1.8] | +2.1 [−4.2, +8.6] |
| PHerc. 1545, 8000–9499 | published | 129 of ATLAS-15k | 68.7 | – | 74.8 | not run | **+6.1 [+3.5, +11.7]** |
| PHerc. 1545, 8000–9499 | published | 200 of ATLAS-30K | 70.8 | – | 73.2 | not run | +2.4 [−7.6, +7.0] |
| PHerc. 1203, 6000–7499 | published | 153 of ATLAS-15k | 70.4 | – | 73.9 | not run | **+3.5 [+0.1, +7.3]** |
| PHerc. 1203, 6000–7499 | published | 24 of ATLAS-30K | 88.5 | – | 89.5 | not run | +1.1 [−3.7, +2.1] |
| PHerc. 826, 6000–7499 | new | 94 of ATLAS-15k | 60.3 | – | 61.7 | not run | +1.4 [−3.6, +6.4] |

**With new patches in both arms, the fit with our numbers, rays and shell is, on ATLAS-15k, better on PHerc. 800 and 1218 and not to be told apart on PHerc. 826**; on ATLAS-30K, better on PHerc. 800 and not to be told apart on PHerc. 1218.

**With published patches in both arms, the fit with our numbers, rays and shell is, on ATLAS-15k, better on PHerc. 800, 1218, 1545 and 1203**; on ATLAS-30K, better on PHerc. 800 and not to be told apart on PHerc. 1218, 1545 and 1203. With our numbers alone it is, on ATLAS-15k, ahead by less than the 2 points that our rule asks for on PHerc. 800 and not to be told apart on PHerc. 1218; on ATLAS-30K, better on PHerc. 800 and not to be told apart on PHerc. 1218. Our rays and shell add to our numbers +3.4 [+2.3, +4.4] on PHerc. 800 and +4.9 [+3.0, +7.0] on PHerc. 1218 (ATLAS-15k).

**With the team's own sheet graph as the source** ([rules](RULES.md), 30 December, 20:13). The prize page asks for a comparison with the team's inputs, and no fit of a Grand Prize window above has one. So on PHerc. 1545 we made the same kind of input, numbers, rays and shell, from the field of villa's `sheet_graph_sync.py`, carried over with `pelurus import`; patches, steps and seed are those of the other two arms, the settings those of our arm with rays and shell. It ran on a Tesla T4, the other two on an RTX 3060:

| PHerc. 1545, 8000–9499, published patches | from villa's sheet graph | **from pelurus** | pelurus minus sheet graph | sheetwalk's numbers (control) | sheet graph minus control |
|---|---|---|---|---|---|
| 129 patches of ATLAS-15k | 80.8 | 74.8 | **−6.0 [−7.9, −2.6]** | 68.7 | **+12.1 [+9.8, +16.1]** |
| 200 patches of ATLAS-30K | 85.4 | 73.2 | **−12.2 [−18.2, −9.9]** | 70.8 | **+14.6 [+8.9, +17.0]** |

Judged on ATLAS-15k and on ATLAS-30K alike, the fit with inputs from pelurus is worse than the one with inputs from the sheet graph, and the sheet graph's inputs are better than the control. sheetvote's own fit of this window has 74.3 with ATLAS-15k and 78 with ATLAS-30K (there read on the written surfaces), from an older villa and about five times as many patches; that is no paired comparison.

**A second window, PHerc. 1203** ([rules](RULES.md), 31 December, 06:06). We added it when the result above was known, because one window proves little, and wrote the rule before the inputs from the graph and from pelurus were made. The recipe is the same. The sign of the graph's phase and the version of its surfaces were fixed beforehand, so no score of this window chose anything. The control ran on a Tesla T4, the sheet graph's fit and ours side by side on an RTX 3060:

| PHerc. 1203, 6000–7499, published patches | from villa's sheet graph | **from pelurus** | pelurus minus sheet graph | sheetwalk's numbers (control) | sheet graph minus control |
|---|---|---|---|---|---|
| 153 patches of ATLAS-15k | 83.4 | 73.9 | **−9.5 [−12.9, −5.7]** | 70.4 | **+13.0 [+10.0, +15.7]** |
| 24 patches of ATLAS-30K | 91.8 | 89.5 | **−2.2 [−4.6, −0.4]** | 88.5 | +3.3 [−1.6, +5.3] |

Judged on ATLAS-15k and on ATLAS-30K alike, the fit with inputs from pelurus is worse than the one with inputs from the sheet graph. With ATLAS-15k the sheet graph's inputs are better than the control; with ATLAS-30K they are not to be told apart from the control. sheetvote's own fit of this window has 76.6 with ATLAS-15k and 93 with ATLAS-30K (there read on the written surfaces).

**The patches from the sheet graph too** ([rules](RULES.md), 31 December, 10:11). In the fits above the patches are sheetvote's. The dataset also has a complete input made from the graph: `fit_inputs/PHerc1545_z7960_villas_sheet_graph.tar.gz`, 6,108 patches that `pelurus inputs` cut along the graph's windings, 5,580 turn numbers, rays and shell. Nothing in it comes from sheetvote or sheetwalk; the axis and the team's sheet normals are the same as in every arm. We fitted it exactly as it is, with seed 1 and [the settings](../results/fitter/settings_nothing_but_the_graph.json) of the graph's arm, except that the turn numbers are absolute ones. It ran on an RTX 3060 Ti.

| window | judged on | the sheet graph with its own patches | minus the graph on sheetvote's patches | minus pelurus on sheetvote's patches | minus the control |
|---|---|---|---|---|---|
| PHerc. 1545, 8000–9499 | 129 patches of ATLAS-15k | 79.4 | −1.4 [−4.7, +5.6] | **+4.6 [+1.3, +10.5]** | **+10.7 [+5.6, +20.8]** |
| PHerc. 1545, 8000–9499 | 200 patches of ATLAS-30K | 86.8 | +1.3 [−2.1, +2.8] | **+13.5 [+10.3, +19.2]** | **+15.9 [+8.2, +19.8]** |

The fit is, with ATLAS-15k, not to be told apart from the graph's input on sheetvote's patches and better than ours on the same patches and the control, and the same with ATLAS-30K.

**By a stricter count,** a jackknife over the same blocks with the t distribution (`evaluation/judge_windows.py compare` prints it), three of the 19 verdicts *better* or *worse* on whole inputs in this section are not certain: our inputs over the control on PHerc. 1203 with ATLAS-15k, +3.5 [−2.3, +9.3], the graph's inputs over our inputs on PHerc. 1203 with ATLAS-30K, +2.2 [−0.6, +5.1] and the graph with its own patches over our inputs on PHerc. 1545 with ATLAS-15k, +4.6 [−1.1, +10.4].

**One fit an arm is little.** On 31 December we began to fit the three arms of both windows once more with a second seed, all on the RTX 3060. Two of these six fits have a score. By ATLAS-15k / 30K PHerc. 1545 has 80.6 / 85.6 with the sheet graph's inputs (first seed 80.8 / 85.4) and 74.2 / 73.1 with ours (first seed 74.8 / 73.2). The second seeds of PHerc. 1545 by themselves, both on one card, give pelurus minus sheet graph **−6.4 [−8.4, −2.6]** and **−12.5 [−18.6, −10.2]**: worse, the same verdicts as with the first. Until all six are scored, the numbers and verdicts above stay those of the first seed. The other four were stopped that evening, before they had a score, and are put off to a later day. The ready-made inputs of the dataset, the one from the graph on PHerc. 1203 and two from pelurus, will then get one fit each exactly as they are, with seed 1 ([rules](RULES.md), 31 December, 10:11 and 10:51). The scores will be added here, whatever they are.

**Where our count differs from the graph's.** We looked at this afterwards, without any label: at the crossings of the rays that our fits had (96,419 and 115,544 rays) we read the sheet graph's count as well ([numbers](../results/rays_and_sheet_graph.json)). Between two crossings 1 to 4 apart on one ray the two counts differ by half a winding or more in 32 % of the pairs on PHerc. 1545 and in 29 % on PHerc. 1203; 5 to 9 apart, in 52 and 48 %. The fitter compares the crossings of one ray with each other, so this may be why it does better with the graph. Our count tied with `--anchor` is further from the graph's at the same places (38 and 34 %, 57 and 54 %). These numbers do not say who is right, but the graph is also better at [the order of neighbouring sheets](#do-neighbouring-sheets-get-different-numbers).

![Grand Prize scrolls seen along the axis, a dot for every ATLAS patch, coloured by which input keeps it on one winding.](images/fitter_patches.png)

*Patch by patch: each dot is a patch of ATLAS-15k or 30K, seen along the axis (+). It counts as kept on one winding if at least half of its area is. Shown are the fits with new patches on PHerc. 800, 1218 and 826 and the published patches on PHerc. 1545 and 1203. PHerc. 800 and 1218 are development data.*

![The papyrus along ATLAS patches of Grand Prize scrolls, along the winding of villa's fitter with the control's input and with input from pelurus, and the middle slice with the three lines.](images/fitter_sheets.jpg)

*The two ends of the list, as papyrus: for each scroll the ATLAS-15k patch that gained most area with our numbers, rays and shell, and the one that lost most, by a rule older than any of these pictures ([RULES](RULES.md), 31 December, 02:23). From left to right: along the patch as ATLAS traced it, which no fit had as input; along the winding on which villa's measure puts it, in the control's fit and in ours; and the slice through its middle with the three lines. Where the fibres are those on the left, the fit is on the same sheet; where they bend, smear or stop, it lies between two sheets or has gone over to the next. On PHerc. 1545, 44 patches gained more than a tenth of their area and 18 lost as much; on PHerc. 800, 172 and 45; on PHerc. 1218, 51 and 19. CT: Vesuvius Challenge, CC BY-NC 4.0.*

- **The controls and sheetvote's own fits.** With new patches, sheetwalk's numbers and an older villa (`5a4388f`) sheetvote's table has, with ATLAS-15k, 87.8 (PHerc. 800), 66.3 (1218), 74.3 (1545), 76.6 (1203) and 62.3 (826).
  Our controls have 84.8 (PHerc. 800), 62.7 (1218) and 60.3 (826) with new patches; 83.3 (PHerc. 800), 60.8 (1218), 68.7 (1545) and 70.4 (1203) with published patches. We compare only within a row, where all arms ran the same code and, unless the table says otherwise, got the same patches. In the rows of PHerc. 1218 with published patches the arm with our rays ran on another card than its control. On PHerc. 1545 the fit with inputs from villa's sheet graph, and on PHerc. 1203 the control, ran on another card than the other two arms, as planned. The card of a fit with ready-made inputs stands beside its table. Everywhere else all arms of a row ran on the same card.
- Our surfaces had a node every 10 voxels, as the rule of 28 December, 22:15 asks, because the tool ran out of memory at 4. Two departures from it: every 7 on PHerc. 800,
  and every 8 on PHerc. 1218 with new patches. sheetwalk's have one every 18. That changes
  how many points the count is read from, and hardly the number of patches (published patches, PHerc. 800: 3,805 with our numbers, 4,112 with sheetwalk's; PHerc. 1218: 2,111 and
  2,009).
- **Which field.** On PHerc. 800 and 1218 our numbers come from the field aligned to the scan, on PHerc. 125, 1545, 1203 and 826 from
  the field tied to the predicted sheets, without the air around the roll. The alignment step was built because of PHerc. 800, the way
  surfaces are cut was changed because of PHerc. 1218, and the tie was built on PHerc. 125, so no row of these three scrolls is a test. On PHerc. 826 our numbers come from the surfaces of its first score. The repair of the cutter that they led to, 85 instead of 77 % there, is not in this fit. None of the surfaces went through `--settle`.
- **Which rays.** Those of the fits on sheetvote's patches were made by the version of 28 December, which did not yet cut a ray where the coherence with the scan is low.
  The dataset's ready-made inputs have the rays of the released command: from the sheet graph cut where that coherence is below 0.1, from our own count not cut.
  They run through the field aligned to the scan in all windows. For PHerc. 125, 1545, 1203 and 826 we chose that
  on PHerc. 125, by the surfaces of max-unroll and sheetwalk, and before any fit with our inputs there ([RULES](RULES.md), 30 December, 04:17).
- **Order and deadline.** The control and the arm with our rays ran first, the arm without them last, and everything had to be done
  by 09:00 on 31 December, PHerc. 826 by 10:30 and PHerc. 1203 by 13:00 ([RULES](RULES.md), 30 December, 01:02 and 07:57; 31 December, 06:06 and 06:25). Not run, for lack of time, with new patches: the arm without our rays on PHerc. 826. The arm without our rays on PHerc. 1545 was given up on 31 December to make room for PHerc. 1203. With published patches PHerc. 125 did not get as far as a comparison.
- The tool drops a patch that it cannot lay onto the spiral, and not the same ones in each arm. We counted over the patches that all arms
  kept and with a dropped patch as wrong, and each row has the one that is worse for the arm with our rays. It was so on PHerc. 1218, new patches, ATLAS-15k: one of 136 patches, and the other way gives +7.5 [+4.1, +11.9] with our numbers, rays and shell; on PHerc. 1218, published patches, ATLAS-15k: one of 136 patches, and the other way gives +1.3 [−2.7, +4.1] with our numbers and +6.6 [+4.1, +8.5] with our numbers, rays and shell; on PHerc. 1218, published patches, ATLAS-30K: two of 235 patches, and the other way gives −2.8 [−9.3, +2.2] with our numbers and +2.2 [−4.1, +8.9] with our numbers, rays and shell.
- **Patches at the axis.** The tool also leaves out patches whose angle around the axis does not close, in every arm: two on PHerc. 1545 with ATLAS-15k, two and four on PHerc. 1218 with ATLAS-15k and 30K, all close to the axis. They are in no row here,
  so PHerc. 1545 has 129 patches here and 131 in the table of the surfaces. On PHerc. 800 with ATLAS-30K there are three more here than there: scraps at the edge of the window with fewer than 12 vertices, which sheetvote's judge leaves out.

### PHerc. 800, unrolled

![Six neighbouring windings of PHerc. 800 as strips of papyrus; one of them again as traced by villa's spiral fitter, sheetwalk and pelurus, with close-ups that show the fibres; and slice 11750 with these surfaces drawn in.](images/pherc800_windings.jpg)

*Top: windings 61 to 66 of our aligned field, from the inside out, 11.0 to 11.8 cm long and 13 mm high. They are seen from the
axis of the scroll, and slice numbers grow downwards. Middle: winding 63 as three methods trace it. The fitter had sheetwalk's
winding numbers as input. Each tool counts from its own origin; the fitter's 81 and sheetwalk's 60 are the windings that lie
nearest to most points of ours. The fitter is drawn at a whole winding, as its own tool exports it, and not at the fraction that
would suit it best, as we did for PHerc. 139. The three strips are lined up by angle around the axis, so the same place lies at
the same position in each, at the scale along our winding. The axis bends every 150 slices or so, at its control points, and there
upright fibres get a kink in all three; the strips at the top are laid out by length and have none. White is where a method has no
surface; the white line in the fitter's strip is where its own turn begins. A dark strip mostly means that the surface runs along
the edge of the sheet or in the gap beside it, not that the winding is wrong: in the median the other two run about two voxels
further in than ours, and the sheets are 13 to 15 voxels apart here. Below: the white frames, enlarged. Bottom: slice 11750 with
our six windings, and the line of each method inside the small frame. The grey is the CT, averaged over two voxels across the
surface. The strips are lightly sharpened, all nine alike; the enlargements are not. No ink model was run. CT: Vesuvius Challenge,
CC BY-NC 4.0.*

[The rules](RULES.md) fixed the window and the six windings, the middle ones in the list that `pelurus surfaces` writes, on 29
December at 04:53, before there was any picture. The place of the frame, the middle slice on the side opposite to where the turns
begin, was in our own notes of the same minute, not in the rules. The enlarged strips we added afterwards, at that same place. The
score of this window is a second reading, as told above; the first was lost.

![Windings 2 to 126 of PHerc. 800 one after the other, from the inside out, as a ribbon broken into 32 lines.](images/pherc800_ribbon.jpg)

*The whole window: 125 windings from the same field, laid end to end on a ribbon of 13.6 m, 90 % of it filled, at 0.2 mm per
pixel. White is where there is no surface; the thin white arcs are places where ours moves by more than 48 voxels from one row to
the next, which we left blank. From about winding 103 on the scroll is no longer complete all the way round. Black, along the
edges and in patches of the outermost windings, is air, and the smooth grey patches there show no fibres and are probably not
papyrus. The small round hole near the end of windings 88 to 114, with a bright rim from 104 on, is one hole that runs through all
these sheets, not writing. We do not know what made it. No ink model was run. CT: Vesuvius Challenge, CC BY-NC 4.0.*

## 7. PHerc. 1667, the whole roll

The one scroll that the team's code of 11 December leaves out of the training ([what we know](#what-the-model-has-seen)). We read all of it at once, 9,269
slices of the 2.4 µm scan at level 2 (9.6 µm), 10,866 tiles, and solved it as one problem of 508 million cells, with the settings of all other
tests. The reference is 19 surfaces, w011 to w041, that people traced and the team published. scrollturns' `published_traces.py` puts them on one count and draws 1,349 lines
on them, 692,748 places; 465,436 of these lie on papyrus. One reading, on 29 December at 15:27.

| all places | right turn within 4 voxels | only another turn | no surface | number right ¹ | number wrong, of those that have one |
|---|---|---|---|---|---|
| **pelurus** | 57.6 | 1.8 | 40.6 | 63.1 | 7.1 |
| pelurus, not aligned | 48.4 | 1.9 | 49.7 | 41.8 | 30.4 |
| max-unroll-20261227 | 67.1 | 5.6 | 27.3 | 73.1 | 12.2 |
| the same, only what its author trusts or calls most likely | 66.2 | 2.9 | 30.9 | 71.8 | 7.1 |
| scrollturns 0.1.0 | 62.8 | 3.6 | 33.6 | 56.2 | 22.4 |

| places on papyrus | right turn within 4 voxels | only another turn | no surface | number right ¹ | number wrong, of those that have one |
|---|---|---|---|---|---|
| **pelurus** | 77.8 | 2.1 | 20.1 | 83.5 | 6.3 |
| pelurus, not aligned | 65.0 | 2.2 | 32.8 | 55.1 | 30.0 |
| max-unroll-20261227 | 88.8 | 2.7 | 8.5 | 93.2 | 4.7 |
| the same, only what its author trusts or calls most likely | 88.7 | 2.7 | 8.7 | 93.2 | 4.7 |
| scrollturns 0.1.0 | 85.2 | 4.7 | 10.1 | 74.1 | 22.3 |

¹ The number of the nearest surface within 8 voxels; no surface counts as wrong.

Paired by place, drawn again in blocks of 60° × 1,000 slices:

| pelurus − | places | right turn within 4 voxels | number right, none = wrong | number right, where both have one |
|---|---|---|---|---|
| max-unroll | all | −9.5 [−10.4, −8.7] | −10.0 [−11.1, −9.0] | −1.6 [−1.9, −1.3] |
| max-unroll | on papyrus | −11.0 [−12.2, −9.9] | −9.8 [−11.2, −8.4] | −1.7 [−1.9, −1.4] |
| scrollturns | all | −5.2 [−6.4, −3.9] | +6.8 [+5.3, +8.3] | +15.6 [+14.3, +17.0] |
| scrollturns | on papyrus | −7.4 [−8.8, −5.9] | +9.3 [+7.3, +11.5] | +15.9 [+14.6, +17.3] |
| not aligned | all | +9.2 [+8.1, +10.3] | +21.2 [+19.9, +22.7] | +21.2 [+19.4, +23.2] |
| not aligned | on papyrus | +12.7 [+11.1, +14.7] | +28.4 [+26.2, +30.6] | +21.8 [+20.0, +23.9] |

**The surfaces: worse than max-unroll's and scrollturns'.** They miss places, rather than follow another turn: on 40.6 % of the places we have no surface within 4 voxels, against 27.3 and
33.6 %. **The winding numbers: better than scrollturns', worse than max-unroll's** as long as an empty place counts as wrong; where both have a number we are 1.6 points behind max-unroll.
Without the step that aligns the count to the sheets, 30 % of the numbers would have been wrong instead of 7.

Why the surfaces lose, looked up after the reading: the count is right, the position is not. Parts of this scroll are loosely wound, with 40 to 60 voxels from sheet to sheet.
The field crosses such a gap smoothly, and the surface `W = k` then runs 5 to 15 voxels beside the papyrus. On 94.5 % of the places on papyrus the field has the right
number; only 77.8 % of them have our surface within 4 voxels. scrollturns ends by moving every node onto the middle of its sheet, and villa has a tool that does the same; we had no such step then.

**The second reading**, on 29 December at 19:02, after we had added such a step (`surfaces --settle`, [METHOD](METHOD.md#what-comes-out)). The same surfaces, moved onto their sheets, were scored once by the same
program; the first ones, scored again beside them, came out the same at every place.

| | all places: right turn within 4 voxels | number right ¹ | on papyrus: right turn within 4 voxels | number right ¹ |
|---|---|---|---|---|
| **pelurus, second reading, with `--settle`** | 58.9 | 64.3 | 80.3 | 85.3 |
| − first reading | +1.3 [+1.1, +1.6] | +1.3 [+1.1, +1.4] | +2.6 [+2.2, +3.0] | +1.8 [+1.6, +2.0] |
| − max-unroll | −8.2 [−9.1, −7.4] | −8.8 [−9.8, −7.8] | −8.4 [−9.6, −7.5] | −7.9 [−9.3, −6.7] |
| − scrollturns | −3.8 [−5.2, −2.5] | +8.1 [+6.7, +9.5] | −4.9 [−6.4, −3.2] | +11.2 [+9.3, +13.2] |

Better than the first, but the verdicts stay as they were, and our forecast (84 to 90 % on papyrus) was missed. Where a place on papyrus still has no surface within 8 voxels, the line `W = k` nearly always passes, 8 to 24
voxels beside it. The sheets are 34 voxels apart there, against 23 over all places (middle values).

The field itself, read where scrollturns reads its own (`score.py`; within ¼ and ½ winding of the middle value of each line, empty = wrong):

| | has a number | wrong, of those | within ¼ | within ½ | jumps per 1,000 |
|---|---|---|---|---|---|
| **pelurus**, all places | 77.7 | 5.9 | 66.3 | 73.6 | 3.5 |
| **pelurus**, on papyrus | 99.2 | 4.8 | 84.9 | 93.3 | 5.8 |
| pelurus, not aligned, all places | 77.7 | 22.1 | 64.3 | 73.3 | 3.5 |
| pelurus, not aligned, on papyrus | 99.2 | 21.3 | 82.4 | 93.0 | 5.9 |
| *scrollturns, as published*, all places | 94.4 | 32.9 | 65.8 | 74.6 | 25.5 |
| *scrollturns, as published*, on papyrus | – | 23.2 | 84.5 | 90.9 | – |

- The reference covers windings 11 to 41 of about 45. Nothing here says how well the others are counted.
- scrollturns' surfaces are release v0.1.0, max-unroll's are `max-unroll-20261227`. All were scored with the same program on the same machine.
- windvote reports 77.0 % of the numbers right on this scroll, 87.6 % at most one off. Its author developed it partly here, and we did not score it again.
- [VOLUTA](https://github.com/AndreasHad04/voluta-pherc1667) has 41 turns of this scroll since 27 December. By its README 63 % of the points of the 19 surfaces have the right turn within
  4 voxels, and those surfaces helped once to mend its count. We did not score it again either.

### The same spot, three methods

![Six windows of Grand Prize scrolls, one row each: the same piece of papyrus unrolled from the surfaces of pelurus, sheetwalk and max-unroll, and the middle slice with the three surfaces drawn in.](images/grand_prize_gallery.jpg)

One row per window of test 6, except PHerc. 800, which is shown above. What a row shows was fixed when only the row of PHerc. 1218 had been seen
([RULES.md](RULES.md), 29 December 07:10 and 07:20): the middle one of our windings, opposite the cut, 1,100 voxels wide (about 1 cm; the bars of 1 mm are drawn for voxels of 9.36 µm, those of PHerc. 1447 and 1218 are 8 % smaller) and 550
slices high around the middle slice; a quarter turn on, or else back, where our surface fills less than 80 % of that frame. Of the other two
methods we show the winding that is most often the nearest to ours over the whole turn, so a place where one of us changes sheets looks
different. The ticks at the sides mark the slice of the cut-out on the right. Grey is the scan, averaged over three voxels across the sheet,
on one scale within a row; white: we found no surface of that winding there. No ink model and no sharpening. Our surfaces are those that the judge read as the main
entry; those of PHerc. 1447 are cut from the same field with our research code; those of PHerc. 1218 are the ones of its second reading, moved onto the papyrus with `--settle` afterwards.

Share of our surface in the frame that has the other one within 5 voxels, and the median distance in voxels:

- PHerc. 1545: sheetwalk 75 % (3), max-unroll 88 % (1).
- PHerc. 1203: sheetwalk 46 % (5), max-unroll 59 % (3); in the middle third ours lies 7 voxels further out than both others, on the far side of a thin gap, and no ATLAS patch touches the frame to say who is right; sheetwalk's turns begin in the middle of this picture, hence the seam.
- PHerc. 826: sheetwalk 19 % (10), max-unroll 66 % (4); sheetwalk's surface lies about 10 voxels further out over most of the frame and has holes along the gaps; no ATLAS patch touches the frame.
- PHerc. 1447: sheetwalk 89 % (2), max-unroll 92 % (1); all three are on one sheet as far as the break on the right; beyond it they part by a few voxels.
- PHerc. 125: sheetwalk 21 % (14), max-unroll 86 % (2); again the seam where sheetwalk's turns begin, with holes in its surface on the right.
- PHerc. 1218: sheetwalk 8 % (11), max-unroll 49 % (5); a gap runs through the frame, and sheetwalk's surface follows its other side; the two large white places at the lower left are in our own surface; the straight black bars are a few slices in which the scan itself has no data at this place.

### One whole turn, three methods

![One whole turn of PHerc. 1545, 74 mm long and 14 mm high, unrolled from the surfaces of pelurus, sheetwalk and max-unroll, and below it the middle slice, straightened along the line of pelurus, with the lines of all three.](images/whole_turn_1545.jpg)

![The same for one whole turn of PHerc. 1203, 82 mm long.](images/whole_turn_1203.jpg)

![The same for one whole turn of PHerc. 826, 123 mm long.](images/whole_turn_826.jpg)

![The same for one whole turn of PHerc. 1447, 93 mm long and 13 mm high.](images/whole_turn_1447.jpg)

*For each window in the first table of test 6: a whole turn of the winding shown in the gallery above, over all 1,500 slices, seen from the axis. The columns are laid out by length along our winding
in the middle slice, and the other two methods are drawn at the same places, with the windings that lie nearest to ours over most of the turn (two for sheetwalk, whose turns begin
elsewhere, and on PHerc. 826 two for max-unroll). Below, the middle slice, straightened along our line and cut into four parts; the axis lies above. White: looking along the normal of our surface, we found no surface of that winding. The grey is the
scan, averaged over three voxels across the sheet; no ink model and no sharpening. CT: Vesuvius Challenge, CC BY-NC 4.0.*

This is a picture and no test ([RULES.md](RULES.md), 30 December, 10:45). What is to be seen:

- **PHerc. 1545.** In the middle slice max-unroll lies within 5 voxels of our line, measured across the sheets, on 63 % of the turn and sheetwalk on 29 %. sheetwalk runs further out than ours at the beginning and over the
  last 40 % of the turn, by 10 to 50 voxels, that is by one sheet or more; max-unroll runs further in over the last third, by 8 voxels in the middle value
  and by up to 28, at 82 % of the turn.
- **Our own line goes wrong there too.** In the third part, on the right, it is jagged: the count jumps by a whole winding between neighbouring cells, and our winding 43 lies between two
  sheets.
- **PHerc. 1203.** max-unroll lies within 5 voxels of our line on 74 % of the turn, sheetwalk on 50 %. Our own line is jagged here too, in small steps in several places, most between 19 and 25 and
  between 48 and 57 % of the turn; at 73 to 75 % it runs between the lines of the other two and ends in a loop.
- **PHerc. 826,** the window in which we are behind max-unroll. It lies within 5 voxels of our line on 50 % of the turn, sheetwalk on 37 %. On another 26 % of the turn, most of it between 43 and 56 %, we found none of max-unroll's two windings
  in this slice. sheetwalk runs further in by 12 to 17 voxels between 12 and 31 % of the turn and by 42 at 40 %, and further out by 32 to 45 between 43 and 56 %: two sheets or more. Our own line is jagged in several places in the
  first and in the middle part, where the gaps and the pressed sheets are.
- **PHerc. 1447,** the window that every method does well. max-unroll lies within 5 voxels of our line on 98 % of the turn and sheetwalk on 72 %; on another 21 %, in pieces between 15 and 97 %, we found none
  of sheetwalk's two windings in this slice. The lines part at 56 to 58 %, where the sheet crosses a gap: sheetwalk runs up to 21 voxels further in, max-unroll up to 18 further out, and ours goes
  between them, with small jags.
- **Who is right the picture cannot say** where the lines part. Of the patches of ATLAS, six come near our line in the slice of PHerc. 1545, all of them on sheets 30 to 44 voxels further in, one in the
  slice of PHerc. 1203, which lies on our line, and one in that of PHerc. 826, 40 voxels further in. In the slice of PHerc. 1447 there are 35: four run along our winding, over 15 % of the turn
  together, and all four lie on our line, to within a voxel in the middle value; the others are on the sheets beside it, more than 11 voxels away.
- **The upright line at two thirds of the turn of PHerc. 1545 is a fold:** our line turns by 141° within 60 voxels (0.6 mm) there. In all three strips the papyrus to the right of it is
  stretched.
- Horizontal streaks, for example just before the middle of the turn of PHerc. 1545 at the top, at 7 to 15 and 41 to 56 % of that of PHerc. 826, or at 19 to 23 and 55 to 58 % of that of PHerc. 1447, are stretched: the columns are 4 voxels apart in the middle slice, and in other slices, where a
  fold is shorter, only about 1.

## 8. PHerc. 139, ATLAS patches: the test of the alignment step

The judge of test 6 on patches that nobody here had opened: slices 4608–5759 and 6912–8063, the two blocks of test 4b. All surfaces
are in the scan that we read; max-unroll's were carried into it as told under test 1. Opened once, on 29 December at 03:00. The step tested here is the one with the spanning tree; the package has had [another one](METHOD.md#taking-out-the-drift) since
31 December, 13:52, which has not been scored on these patches. In % of the area, and in brackets the share of what is met that lies on another winding:

| | 392 patches of ATLAS-15k: met | right | (slipped) | 305 of ATLAS-30K: met | right | (slipped) |
|---|---|---|---|---|---|---|
| pelurus, not aligned | 91.7 | 87.9 | (4.2) | 97.9 | 96.6 | (1.4) |
| **pelurus** | 98.3 | 95.7 | (2.7) | 98.8 | 98.2 | (0.5) |
| sheetwalk 1.1.0 | 97.8 | 93.4 | (4.5) | 97.8 | 95.7 | (2.2) |
| VOLUTA 1.1 | 96.8 | 95.0 | (1.8) | 95.8 | 95.7 | (0.1) |
| max-unroll-20261228 | 98.3 | 96.7 | (1.6) | 96.5 | 96.1 | (0.4) |

| pelurus against | right, ATLAS-15k (the verdict) | slipped | right, ATLAS-30K | slipped | |
|---|---|---|---|---|---|
| the same, not aligned | +7.8 [+2.8, +12.1] | −1.5 [−2.4, −0.7] | +1.6 [+0.1, +7.0] | −0.8 [−3.6, −0.1] | **better** |
| sheetwalk | +2.3 [+0.9, +3.8] | −1.8 [−2.8, −0.9] | +2.6 [+1.5, +4.0] | −1.7 [−2.3, −1.3] | **better** |
| VOLUTA | +0.7 [−0.8, +2.4] | +0.8 [+0.2, +1.8] | +2.5 [+1.0, +5.1] | +0.4 [+0.0, +1.8] | not to be told apart; slips a little more |
| max-unroll | −1.0 [−2.9, +0.7] | +1.0 [+0.2, +2.3] | +2.1 [−1.1, +4.5] | +0.1 [−0.3, +1.5] | not to be told apart; slips a little more |

Without the step our surfaces would have been worse than all three on ATLAS-15k. Our forecasts held, except that the field without
the step came out 0.1 points below its range. A slip of a whole winding all the way round, like that of max-unroll at w034, does
not show here: the patches are too small.

**Added later: surfaces from villa's sheet graph.** `pelurus import` and `pelurus surfaces` cut them from the field of
[below](#villas-own-dense-field), with the right sign in both blocks. The rule is of 29 December, 10:31; the same judge read them
once, at 14:27.

| | ATLAS-15k: met | right | (slipped) | ATLAS-30K: met | right | (slipped) |
|---|---|---|---|---|---|---|
| villa's sheet graph | 99.5 | 97.6 | (1.8) | 99.7 | 99.6 | (0.1) |

| sheet graph against | right, ATLAS-15k (the verdict) | slipped | right, ATLAS-30K | slipped | |
|---|---|---|---|---|---|
| pelurus | +1.9 [+1.2, +3.0] | −0.8 [−1.6, −0.3] | +1.3 [+0.9, +2.7] | −0.4 [−1.7, −0.1] | ahead, by less than the 2 points that our rule asks for |
| sheetwalk | +4.2 [+2.7, +5.9] | −2.6 [−4.0, −1.7] | +3.9 [+3.1, +5.4] | −2.1 [−3.6, −1.6] | **better** |
| VOLUTA | +2.6 [+1.2, +4.3] | +0.0 [−0.3, +0.3] | +3.9 [+2.4, +6.1] | −0.0 [−0.0, +0.0] | **better** |
| max-unroll | +0.9 [−0.2, +2.1] | +0.2 [−0.3, +0.9] | +3.5 [+1.4, +5.5] | −0.3 [−0.5, −0.2] | not to be told apart; better on ATLAS-30K |

**These are the best surfaces we have scored on these patches, and the field behind them is villa's, not ours.** To align it changes
nothing (0.1 points at most): the sheet graph has moved its tiles onto the sheets already. Our own surfaces had been cut with an earlier
version of the cutter, which loses a few more nodes, and we did not score them again. At about 1 % of the places villa's field itself
jumps inside one of our cells. The forecast held, except that the area on ATLAS-30K came out above its range of 96 to 99 %.

### Onto the papyrus: what `--settle` changes

The last step of the method ([what it does](METHOD.md#what-comes-out)) came on 29 December, after the readings of tests 1 to 5, 7 and 8 and of
three windows of test 6. This is the open slab on which its settings were chosen, PHerc. 139, slices 5904–6767, so it is no test:

| % | aligned | aligned and settled |
|---|---|---|
| 156 hand fibres: points with a surface of the right turn within 2 / 4 / 6 / 8 voxels | 49 / 75 / 86 / 90 | 57 / 78 / 86 / 90 |
| patches of ATLAS-15k: the same | 88.0 / 96.7 / 98.2 / 98.8 | 90.1 / 97.0 / 98.1 / 98.8 |
| patches of ATLAS-30K: the same | 85.2 / 97.1 / 98.7 / 99.2 | 90.9 / 98.3 / 99.1 / 99.3 |
| sheetvote's judge: area that stays on one winding, ATLAS-15k / 30K | 95.7 / 96.3 | 96.8 / 97.9 |
| the fibre ruler of tests 4 and 4b: within ± ¼ / within ± ½ / with a value | 58.7 / 76.8 / 85.7 | 59.5 / 74.8 / 83.5 |

It brings a surface onto its sheet. It does not find a winding that the count has missed, and **on the fibre ruler it is not a gain:** 2 points less
within ± ½. That ruler gives a point a value only if there is a surface on both sides of it, each within 27 voxels. Once the surface lies on the
fibre, the next one has to be within 27 voxels too, and where the scroll is loose it is not. With 45 voxels instead of 27 it would be 65.8 → 67.8 % within ± ¼
and 84.6 → 83.9 within ± ½. All fibre tables in this file are of surfaces that were not settled.

### Tied to the predicted sheets: what `--anchor` changes

The newest step ([what it does](METHOD.md#tying-the-tiles-to-the-predicted-sheets)) came in the night to 30 December, after all readings but those
of the windows in the first table of test 6 and of test 10. It was developed on the window of PHerc. 125, where we had been behind, and looked at
once more on the open block of PHerc. 139, slices 5904–6767. So this is no test. What it does in windows that nobody here had opened stands
with [test 6](#6-grand-prize-scrolls-sheetvotes-judge):

| % | aligned to the scan | tied to the predicted sheets | sheetwalk 1.1 | max-unroll |
|---|---|---|---|---|
| PHerc. 125, 167 patches of ATLAS-15k: area that stays on one winding (slipped) | 81.8 (9.1) | 88.1 (3.0) | 83.9 (10.6) | 91.0 (4.2) |
| PHerc. 125, 198 patches of ATLAS-30K: the same | 82.1 (9.5) | 94.0 (0.3) | 85.0 (6.9) | 93.2 (2.3) |
| PHerc. 139, 124 patches of ATLAS-15k: the same | 95.7 (1.9) | 97.4 (1.3) | 94.4 | |
| PHerc. 139, 103 patches of ATLAS-30K: the same | 96.3 (1.2) | 99.3 (0.4) | 96.1 | |
| PHerc. 139, 156 hand fibres: points with a surface of the right turn within 2 / 4 / 6 / 8 voxels | 49 / 75 / 86 / 90 | 50 / 74 / 84 / 89 | 45 / 71 / 83 / 89 | |
| PHerc. 139, the fibre ruler of tests 4 and 4b: within ± ¼ / within ± ½ / with a value | 58.7 / 76.8 / 85.7 | 61.8 / 77.2 / 86.2 | | |
| PHerc. 139, two open slabs of the key: points of the field within ¼ / within ½ of a winding | 76.9 / 89.8 | 78.2 / 89.4 | | |
| PHerc. 139, the same: pairs of sheets 1 / 2–5 / 6–9 / 10–15 windings apart that are counted right | 90.5 / 81.0 / 76.2 / 78.5 | 89.1 / 80.2 / 75.3 / 78.0 | | |

- On PHerc. 125 most of the slips were not wrong counts but surfaces that lay between two sheets and changed over from one to the other. They are gone with
  ATLAS-30K, and with ATLAS-15k down to a third.
  What is still behind max-unroll there is mostly surface that is missing, where two neighbouring sheets got the same number.
- The patches of ATLAS are inner faces of sheets, and so is what the surface model predicts. So part of the gain on them comes from keeping to
  the same face. **The hand fibres do not favour a face:** they gain 3.1 points within ± ¼ [1.0, 5.1], and within ± ½ nothing that can be told from
  zero (+0.4 [−1.1, 1.7]).
- **Where the scan is sharp, the tie does not improve the count.** PHerc. 139 has a mean coherence (σ = 48) of 0.32, and there the key of the hand-corrected
  surfaces gives 1.2 points more within ¼ [0.3, 2.2], 0.4 less within ½ [0.2, 0.5], and 1.4 fewer right counts between neighbouring sheets
  [0.8, 2.0]: those are the sheets with a double number. The step is for scans like those of PHerc. 125 and 1545, with a coherence of 0.07.
- **Rays through a tied field are cut at double numbers.** Between two such sheets `W` comes back down through the same whole number, and that
  crossing lies on no sheet. It is 1.3 % of the steps along the rays on PHerc. 139, where the scan is sharp (0.1 % without the tie), but 13.3 % on PHerc. 1545, where it
  is soft ([RULES.md](RULES.md), 30 December, 04:17). So our rays for villa's fitter run through the field that is aligned to the scan. What made us look was the rays of PHerc. 1545, before any
  label was involved; the choice was made on PHerc. 125.
- `--settle` on top of it adds almost nothing on PHerc. 139: 97.6 and 99.4 % of the area instead of 97.4 and 99.3.
- The commands as they were before 30 December, 17:07, give the same as the programs behind the table: `pelurus surfaces` on the field of PHerc. 139 in its public form has 97.4 and 99.3 % of
  the area on one winding, and 61.9 and 77.1 % of the fibres within ± ¼ and ± ½.
- The table is made with the final setting. The first one, found the evening before, gives the same on PHerc. 139 and 86.2 and 93.1 % on PHerc. 125. It goes
  wrong where the count drifts by more than half a winding ([RULES.md](RULES.md), 30 December, 02:02 to 03:31).

## 9. Scroll 1, a public benchmark of fitter inputs

The prize page asks whoever makes inputs for the spiral fit to compare them with the team's fibre traces and winding inference.
[OneSheet](https://github.com/praysimanjuntak/onesheet/blob/6c82c3944cea/docs/unwrapping.md#evidence-from-fits) has built a public benchmark that does this, and sheetvote has published more than two dozen inputs on it: villa's fitter, always at commit `5a4388f`, with the same umbilicus, outer shell and sheet normals and 30,000 steps, gets one input after the other. Marks that people drew and no fit has seen give the score. A point counts if the fit has it within 0.45 windings and 6 voxels of its place. The main number is the mean over three kinds of marks: arcs along a sheet, fibres, and places between which people counted the windings.

We took one of its three windows, slices 9900–10899, with 35 arcs, 271 fibres and 34 sets of winding marks, and fitted with seed 1. Rule, settings and forecast were written before any field or input of ours existed there ([RULES](RULES.md), 30 December, 07:10). Per cent of the points on the right winding:

| the fitter gets | patches | mean | arcs / fibres / winding marks |
|---|---|---|---|
| *the team's inputs, fitted by [sheetvote](https://github.com/samvsnvsn/sheetvote/blob/844d129a1dfd/docs/SPIRAL.md#phercparis4)* | | | |
| the winding inference alone | – | 30.9 | 33 / 16 / 44 |
| and 52 fibres traced by hand | – | 28.3 | 29 / 14 / 42 |
| and the automatic fibre strips | 40,541 strips | 53.3 | 54 / 48 / 58 |
| and patches checked by people (two seeds) | 9,424 | 56.6 | 74 / 29 / 66 |
| *more of the team's inputs, fitted by [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/6c82c3944cea/docs/unwrapping.md#evidence-from-fits)* | | | |
| and patches grown by a program, checked by nobody (three seeds) | 4,537 | 46.7 | 59 / 28 / 53 |
| and every surface track, no patches (two seeds) | – | 60.1 | 71 / 39 / 70 |
| and patches checked by people with the unchecked ones | 9,174 and 4,537 | 63.0 | 82 / 37 / 70 |
| and patches checked by people with every surface track (three seeds) | 9,174 | 65.3 | 83 / 41 / 71 |
| *the strips and the checked patches, once a program has cut or numbered them* | | | |
| the strips that run round the scroll, cut and numbered by [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/6c82c3944cea/docs/unwrapping.md#against-the-teams-own-fibre-strips) | – | 60.0 | 73.4 / 42.1 / 64.5 |
| cut and numbered by sheetwalk's surfaces ([sheetvote](https://github.com/samvsnvsn/sheetvote/blob/844d129a1dfd/docs/SPIRAL.md#phercparis4)'s `VW`) | 9,321 | 66.0 | 71 / 40 / 87 |
| with the count of [OneSheet](https://github.com/praysimanjuntak/onesheet/blob/6c82c3944cea/docs/unwrapping.md#evidence-from-fits) | 9,174 | 66.7 | 76 / 40 / 84 |
| *published inputs without human tracing, patches from one program* | | | |
| sheetvote's patches with its own count, as `sheetvote spiral` writes them | 9,249 | 62.1 | 76 / 37 / 72 |
| the same, with votes of the team's winding model in the count | 9,278 | 62.8 | 77 / 38 / 73 |
| sheetvote's patches, cut and counted on the team's surface tracks (`SOM`) | 10,133 | 69.4 | 84 / 40 / 84 |
| sheetwalk's own patches with its numbers | 936 | 62.1 | 74 / 31 / 82 |
| [OneSheet's](https://github.com/praysimanjuntak/onesheet/blob/6c82c3944cea/docs/unwrapping.md) patches with its own count (two seeds) |  | 65.7 | 81 / 36 / 80 |
| *published inputs without human tracing, from several programs: the one of our control, and the highest* | | | |
| sheetvote's patches, cut and numbered by sheetwalk's surfaces (`WK`) | 11,318 | 70.6 | 86 / 41 / 85 |
| the same, and the fibre strips, and OneSheet's patches (`WKA`) | 39,035 | 73.0 | 86 / 46 / 86 |
| ***our fits*** | | | |
| control: `WK` again, from its published archive | 11,318 | 70.7 | 86 / 41 / 86 |
| the winding inference taken out, rays from pelurus in its place | – | 27.7 | 27 / 14 / 42 |
| sheetvote's patches, cut and numbered by the surfaces of pelurus, and its rays | 10,228 | 70.5 | 85 / 46 / 81 |
| all from pelurus: the patches, numbers and rays that `pelurus inputs` writes | 7,674 | 62.4 | 77 / 51 / 59 |
| the same, but patches and numbers from the field tied to the predicted sheets (`--anchor`); *added later, not a blind test* | 7,721 | **75.2** | 90 / 54 / 81 |
| everything: `WKA`, cut and numbered by the surfaces of pelurus, and its rays | 39,445 | **75.3** | 91 / 52 / 83 |

![Most of these numbers as bars: the inputs of the team, published inputs without human tracing, and our fits](images/scroll1_fits.png)

- The published rows are a choice. Of those left out, ten are more than 5 points above the 62.4 of our row *all from pelurus*: eight more inputs of sheetvote's table (67.6 to 71.2) and two of OneSheet's (67.8 and 71.2). Four of them, 70.5 to 71.2, are within 5 points of the 75.2 of *all from pelurus, tied*. Two rows of PatchTies, published on 31 December, are not in the table either; they are at the end of this section.
- **We score as they do:** the control gives 70.7, sheetvote published 70.6.
- **With numbers and rays from pelurus the same kind of patches cannot be told from the best input without human tracing that existed for them, sheetwalk's numbers and the team's rays:** 70.5 against 70.7, −0.2 points [−3.9, +3.4], paired by mark.
- **Our rays alone, without a patch, bring 27.7.** By our rule, more than 5 points either way, that is within 5 points of the team's winding inference (30.9), worse than its unchecked patches (46.7), its automatic fibre strips (53.3), patches checked by people (56.6), its surface tracks (60.1), checked and unchecked patches together (63.0) and checked patches with the tracks (65.3). These are numbers against numbers, because the values of the single marks are not public. The strips and the patches came on top of the winding inference, our rays took its place.
- **What the package writes by itself, patches, numbers and rays, brings 62.4.** By the same rule that is better than the team's winding inference (30.9), its unchecked patches (46.7), its automatic fibre strips (53.3) and patches checked by people (56.6), within 5 points of its surface tracks (60.1), checked and unchecked patches together (63.0) and checked patches with the tracks (65.3). Next to `WK`: 62.4 against 70.7 of the control, −8.3 points [−13.4, −3.2], worse. These rows of the team's inputs have no turn numbers, ours has. Against published strips and patches that a program has numbered it is within 5 points of the automatic fibre strips once OneSheet has cut and numbered them (60.0), the checked patches once sheetwalk has numbered them (66.0), the same patches with OneSheet's count (66.7), sheetvote's patches as its command writes them (62.1), those with votes of the team's model in the count (62.8), sheetwalk's patches (62.1) and OneSheet's patches (65.7), worse than sheetvote's patches counted on the team's surface tracks (69.4). They have the team's winding inference besides, ours has its own rays; all of them but OneSheet's came into the table after we had read our score.
- **With patches and turn numbers from the tied field, our recipe for soft scans, it is 75.2.** The rays are the same. We added this fit after we had read the others, and test 10 had shown that the tied surfaces find these very marks better, so it is no blind test ([RULES](RULES.md), 31 December, 00:20). Next to the fit before: +12.8 points [+7.8, +18.0], better. Next to `WK`: 75.2 against 70.7 of the control, +4.5 points [+0.4, +8.6], better. Against the published rows it is better than the team's winding inference (30.9), its unchecked patches (46.7), its automatic fibre strips (53.3), patches checked by people (56.6), its surface tracks (60.1), checked and unchecked patches together (63.0) and checked patches with the tracks (65.3); of those with turn numbers better than the automatic fibre strips once OneSheet has cut and numbered them (60.0), the checked patches once sheetwalk has numbered them (66.0), the same patches with OneSheet's count (66.7), sheetvote's patches as its command writes them (62.1), those with votes of the team's model in the count (62.8), sheetvote's patches counted on the team's surface tracks (69.4), sheetwalk's patches (62.1) and OneSheet's patches (65.7). The 70.6 that sheetvote published for `WK` and the 73.0 for `WKA` are within 5 points of it.
- **The richest published input with our numbers and rays brings 75.3**, with sheetwalk's numbers and the team's rays 73.0 were published, the highest value for this window until PatchTies' 74.6 of 31 December (below). They are less than 5 points apart, and each is one fit, so by our rule we do not call either better. Next to `WK`: 75.3 against 70.7 of the control, +4.7 points [+1.4, +8.1], better.
- Our forecast held for 5 of 6 fits (that for the fit with sheetvote's patches, 66 to 76, stood only in our notes; the rule had left it out); outside it: the fit with rays alone (27.7, forecast 48 to 68).

What to keep in mind:

- **One window and one seed.** Where sheetvote fitted an input twice in this window, the two scores lay 0.9 and 1.4 points apart. A second seed of the control and of *all from pelurus, tied* was begun and stopped on 31 December without a score. It is put off to a later day ([rules](RULES.md), 31 December, 10:51) and will be added here, whatever it shows.
- **The window favours sheetwalk and sheetvote, but not the team's checked patches and strips.** sheetwalk's weights were chosen on slices that include it, and sheetvote chose here how to cut patches. The checked patches have 56.6 here and 73.5 and 74.6 in the benchmark's other two windows, the strips 53.3 here and 62.8 and 65.5 there; the lead of sheetvote's patches with sheetwalk's numbers over the checked ones is 14.0 points here, 7.3 and 3.3 there. We made no fit in those two. We took this window because here, and only here, the team's winding inference, fibres, strips and checked patches all have a published row.
- **Four published rows that we had overlooked.** Until the morning of 31 December we compared ourselves with the team's inputs without the two rows with its surface tracks (60.1 and 65.3) and the two with its unchecked patches (46.7 and 63.0). OneSheet fitted them; sheetvote's table, from which we had copied the others, has none of them. By the same mark of 5 points our 62.4 is ahead of the 46.7 only. OneSheet's other mixtures of the same sources score lower than the 65.3. villa has the tracks switched off by default since 30 August ([#1651](https://github.com/ScrollPrize/villa/pull/1651)).
- **The checked patches in other hands.** OneSheet's own fits with them have 55.5 (three seeds). [A third run](https://github.com/thinkinginbinary-cmd/spiral-fair-test) by somebody else has 57.6, and 66.8 with every track (one seed each). Against that 57.6 our 62.4 would be 4.8 points ahead, just below the mark.
- **PatchTies, published after our fits.** On 31 December, at 13:03 of our clock, [PatchTies](https://github.com/mikulrai/PatchTies/blob/fe7a75e2b5/results/README.md#three-windows-of-1000-slices) added fits of this window with the checked patches and the team's winding inference: 68.1 (71 / 68 / 65) without and 74.6 (75 / 72 / 77) with its own links between the patches, means of two seeds. It has a newer set of these patches, some of them grown from hand-traced fibres that serve as marks here, a newer villa, and 352 marks where we have 340. By its rule only gains can be set side by side, not levels, and this window is not clean for its links, because the score that ranks them was trained on marks in it. Number against number, our 75.2 is 7.1 points above the first and within 5 points of the second, and our 62.4 is more than 5 points below both.
- **Whose patches.** In the control they are sheetvote's. The fit with our rays has none. In the rows *all from pelurus* and *the same* they are ours. In the row with sheetvote's patches they are traced anew by its program; ours are the places where they are cut, their numbers, and the rays. In the last row they are sheetvote's and OneSheet's, again with our cuts, numbers and rays, and the team's strips, which are cut by us but, as in `WKA`, not numbered. OneSheet's pieces and the strips had been cut by sheetwalk's windings before they were published, so they are cut twice.
- **Which field.** In the row with sheetvote's patches and in *everything* our cuts and numbers come from the field tied to the predicted sheets (`--anchor`), in *all from pelurus* from the field without the tie, in *the same* from the tied one. Our rays come from the field without the tie in every fit.
- **The model behind our rays has very likely learned from this scroll** ([below](#what-the-model-has-seen)). OneSheet notes the same kind of help on the other side: the team placed the rays of its winding inference with a fit that had checked patches.
- Our fits ran on one card, an RTX 3060 Ti.
- **Settings.** In the fits with everything from pelurus the turn numbers go in as absolute ones, not as differences, and the outer shell pulls at no winding, because the settings give it a number that does not come from our count ([rules](RULES.md), 30 December, 07:57).
- To score the fit with everything from pelurus, villa's program had to be told how many windings the model was built for (145 in place of the usual 144, because our outermost number is higher). Nothing else in the scoring differs.
### Where the rays lose it, and finished surfaces at the same marks (test 10)

**The count itself.** We read the winding field at the hidden marks, without a fit, with the two limits of the benchmark (0.45 windings, 6 voxels). The rule stood before any of these numbers
([RULES](RULES.md), 30 December, 17:33). The field that the rays were cut from is right at 74.3 % (87 / 66 / 69), the one tied to the predicted sheets with
`--anchor` at 84.6 (97 / 70 / 86). So the count is there, and with rays alone the fitter does not follow it. These are no scores of the benchmark, which rates fitted
spirals and not fields.

**Finished surfaces.** Then we put the same marks to the finished surfaces of four methods, all read in the same way: sheetvote's reader gives the numbers, as in test 6. A point of a mark is right if
the nearest surface lies within 6 voxels across the sheet and its number, followed along the mark, is the one that most of the mark has. A point without a surface is wrong. The mean is over the three
kinds of marks, the intervals come from drawing whole marks again. The rule (30 December, 17:42 and 17:45) was written after we knew the two numbers above, and that sheetvote had published about the same level for sheetwalk by another measure, which leaves
out places without a surface. No number of the others by this measure existed:

| finished surfaces | mean | arcs / fibres / winding marks | a surface is met | pelurus minus this |
|---|---|---|---|---|
| **pelurus**, `solve --anchor`, `surfaces` | 84.2 | 96 / 69 / 87 | 97 / 86 / 97 | – |
| pelurus, the same field aligned to the scan instead | 77.0 | 89 / 66 / 75 | 91 / 90 / 84 | +7.2 [+3.0, +11.4] |
| [sheetwalk 1.1.0](https://github.com/musicowololo-source/sheetwalk) | 77.9 | 88 / 54 / 92 | 93 / 86 / 99 | +6.2 [+2.4, +10.3] |
| [VOLUTA](https://github.com/AndreasHad04/voluta-paris4) 1.1 | 80.1 | 88 / 62 / 90 | 91 / 79 / 98 | +4.1 [+1.5, +6.9] |
| VOLUTA 1.2, wrong turns cut off by its author | 78.9 | 88 / 58 / 90 | 91 / 74 / 98 | +5.3 [+2.6, +8.2] |
| [max-unroll](https://github.com/SuperOptimizer/max-public), 29 December | 80.7 | 91 / 67 / 84 | 92 / 85 / 95 | +3.4 [+0.6, +6.8] |
| max-unroll, only what its author calls trusted or most likely | 77.3 | 90 / 61 / 81 | 90 / 77 / 91 | +6.8 [+3.8, +10.3] |

- **pelurus is better than sheetwalk (+6.2 [+2.4, +10.3]), VOLUTA (+4.1 [+1.5, +6.9]) and max-unroll (+3.4 [+0.6, +6.8])**; the rule asked for an interval on one side of zero and at least 2 points.
- **Without `--anchor` the surfaces are not to be told from sheetwalk (−0.9 [−6.0, +4.0]), VOLUTA (−3.1 [−7.6, +1.4]) and max-unroll (−3.7 [−8.6, +1.6]):** 77.0 %, read after the verdict. The anchor brings +7.2 [+3.0, +11.4],
  so here too it is what makes the difference, and what it needs is the team's published surface prediction.
- **Most of the lead over VOLUTA and max-unroll is cover,** about 3.6 of 4.1 and 2.6 of 3.4 points; over sheetwalk it is 1.0 of 6.2. Where a surface is met, its number is right at 98 / 81 / 90 % for pelurus, 99 / 79 / 89 % for max-unroll, 97 / 78 / 92 % for VOLUTA and 95 / 63 / 93 % for sheetwalk. In the mean of these
  shares pelurus is ahead of sheetwalk (+6.1 [+3.7, +8.6]) and not to be told from VOLUTA (+0.7 [−0.7, +1.9]) and max-unroll (+0.9 [−0.6, +2.7]).
- **Over sheetwalk and VOLUTA the lead comes from the fibres (+15.3 [+12.3, +18.2] and +7.8 [+5.6, +10.0]) and the arcs (+7.6 [−1.8, +17.6] and +7.5 [+2.2, +13.9]), not from the winding marks,** the only kind that counts from sheet to sheet. There
  sheetwalk (92) and VOLUTA (90) have higher numbers than pelurus (87); with 34 sets of marks that cannot be told from zero (−4.2 [−9.9, +1.8] and −3.0 [−8.5, +1.9]). Over max-unroll it is spread over all
  three kinds: arcs +4.3 [−1.6, +12.5], fibres +2.4 [+0.1, +4.8], winding marks +3.6 [−1.3, +9.8].
- **Other limits, tried after the verdict:** with 4, 5, 7, 8 or 10 voxels in place of 6 pelurus stays ahead of all three. Within 3 voxels the four cannot be told apart, and within 2 max-unroll has the highest number,
  3 points above pelurus (−3.2 [−6.6, +0.5]).
- One window of 340 marks, in a scroll whose fibres the model has very likely seen; pelurus, VOLUTA and max-unroll read that model, sheetwalk does not. The weights of sheetwalk were chosen on slices that include the window.
- The other two windows of the benchmark stay unread. They have 8 and 7 arcs where this one has 35, and arcs make a third of the score. From the spread in this window we put the chance that a lead as large as this one would show there
  at about one in three against sheetwalk and VOLUTA and one in five against max-unroll. We decided this after the verdict above and before any result there existed.
- Of VOLUTA the higher of two versions counts. Its author has cut the turns 86 to 144 off below slice 10,250 in 1.2, because their numbers were wrong there. max-unroll's strip was cut into turns as in test 6, bridges included.
- Our forecast held for all four.
## villa's own dense field

An added comparison, not one of the tests: the key and the fibres were open. On 29 December at 00:10 we wrote down that we would make it
and show whatever came out. `infer_volume.py` is villa's own program for a dense field from the same model (commit `c8f4980`). It ran
with its default tiles (192 voxels that overlap by 38) and weights, on slices 4608–5807 and 6912–8111 of PHerc. 139, two blocks computed
apart from each other. We set the level of the scan (9.4 µm, the scale it expects), the team's axis, and the branch cut at 180° instead
of 0°. It gives every tile one sign and one offset, from a robust fit to its overlaps with the neighbouring tiles, and blends them.
`sheet_graph_sync.py` of the same commit starts from the same tiles and chooses whole turns for pieces of sheet instead, in one convex
problem. Its optional input of traced fibres was not used.

**With its defaults villa's program is far behind pelurus. With the sheet graph, and the right sign, it is level with it within half a
winding, and ahead of it within a quarter** and, if empty points count as wrong, on pairs 6 to 15 windings apart. pelurus is ahead
within half a winding on the hand fibres and on common points.

| four slabs of test 1, a point without a value counts as wrong | pairs 1 apart | 2–5 apart | 6–9 apart | 10–15 apart | within ¼ | within ½ winding |
|---|---|---|---|---|---|---|
| `infer_volume.py`, defaults | 88.3 | 74.0 | 62.1 | 54.1 | 46.3 | 66.5 |
| the same, turns from the sheet graph as it runs | 86.6 | 76.5 | 72.5 | 72.6 | 71.6 | 81.4 |
| the same, with the right sign in both blocks | 87.4 | 78.6 | 75.1 | 75.0 | **77.4** | 88.0 |
| **pelurus** | 87.4 | 78.1 | 73.4 | 73.1 | 72.7 | 87.7 |

| 269 hand fibres of test 4b | within 0.1 | ¼ | ½ | 1 winding | within 42 µm | has a value |
|---|---|---|---|---|---|---|
| `infer_volume.py`, defaults | 17.5 | 34.5 | 52.9 | 70.4 | 40.9 | 88.2 |
| the same, turns from the sheet graph as it runs | 34.5 | 59.2 | 73.5 | 82.7 | 67.5 | 87.9 |
| the same, with the right sign in both blocks | 36.7 | **62.0** | 76.4 | 84.1 | 70.4 | 87.9 |
| **pelurus** | 31.4 | 59.8 | **79.0** | 86.3 | 70.0 | 88.8 |

Paired, sheet graph with the right sign − pelurus:

| | 1 apart | 2–5 apart | 6–9 apart | 10–15 apart | within ¼ | within ½ winding |
|---|---|---|---|---|---|---|
| key, empty = wrong | −0.1 [−1.7, +1.6] | +0.5 [−0.9, +1.9] | +1.7 [+0.7, +2.8] | +2.0 [+0.8, +3.2] | +4.7 [+2.8, +6.6] | +0.3 [−0.6, +1.2] |
| key, common points | −2.5 [−3.9, −1.1] | −1.8 [−2.5, −1.0] | −0.2 [−0.9, +0.4] | +0.1 [−0.7, +0.8] | +3.7 [+1.9, +5.5] | −1.0 [−1.7, −0.3] |
| hand fibres | | | | | +2.2 [+0.8, +3.5] | −2.6 [−3.8, −1.5] |

- **On the hand fibres the sheet graph is ahead of everybody within ¼ winding:** also of max-unroll by 2.6 points [1.3, 3.9], of VOLUTA by
  4.4 [3.1, 5.7] and of sheetwalk by 9.5 [7.9, 11.2]. Its lead over pelurus is largest within 0.1 winding, +5.3 [3.8, 6.6]. On the key VOLUTA is level with it or a little better within ½ winding (sheet
  graph − VOLUTA −0.8 [−1.9, +0.2], on common points −1.5 [−2.4, −0.7]).
- **Our forecast was wrong.** We had expected 72–84 % within half a winding and 50–58 % of the fibre within a quarter, with pelurus
  probably ahead.
- **The sign decides, and the program leaves it open.** Its first step makes the signs of connected tiles agree, but whether the phase
  then grows outwards or inwards hangs on one of them. AndreasHad04 reported that on 20 December and offers a repair of that step
  ([villa #3077](https://github.com/ScrollPrize/villa/pull/3077)): it settles the direction of the phase that is stored there, but hands the sheet graph the old
  signs, so that the graph stays as it is. scrollturns had run both signs on PHerc. 332: there the program's own
  choice was right, and with the other one 14 % of the points on the hand lines lay within a quarter turn
  ([its evaluation](https://github.com/NikhilGogu/scrollturns/tree/main/evaluation)). The sheet graph asks for one winding more on the upper side of the
  half plane θ = 0 than on the lower one wherever a sheet crosses it, whichever way the scroll is wound. On an ACW scroll such as
  PHerc. 139 that fits a phase that grows outwards, on a CW scroll one that grows inwards. With the other sign every turn round the axis
  is out by two windings, which the solver has to put somewhere. Our lower block came out with the right sign. The upper one grew
  inwards: 70.6 and 75.5 % of the points of its two slabs were within half a winding, and 85.0 and 87.5 % after we had turned the sign of
  every tile.
- **It can be told without a key.** The energy that the graph prints last (`E=`) is lower with the right sign: 3.5 against 4.6 million in
  the lower block, 7.3 against 8.4 in the upper one. Others had seen much the same: scrollturns (25 December) that the shares which
  the program prints are better with the right sign, and cohomowind (22 December) tells the sense of a scroll by the lower of two energies of its own graph. One of our AI reviewers ran 15 made-up scrolls of both senses with both signs, and the lower energy
  was the right one each time; in five of them the wrong sign did no harm, because the solver had undone every link at the half plane. In
  the finished field the count goes on across that half plane, as the spiral must, at 96 and 95 % of the places with the right sign and
  at none with the wrong one; `pelurus import` measures this. We chose the sign of each block after scoring both, which gives the program
  the better of its two answers. The energy leads to the same choice. CW scrolls had been tried only made up by then; PHerc. 1203, which we ran later with both signs, is a real one (below).
  An open pull request of 31 December ([villa #3241](https://github.com/ScrollPrize/villa/pull/3241), by chnclsr, who found this independently of us) makes the same
  choice inside the program: it solves the graph with both signs of the jump at the half plane and keeps the one with the lower energy. By its own table the sign
  that the program uses now was the wrong one on slices 1600–4700 of PHerc. 332 and on another block of PHerc. 139 (slices 2808–3192), and the right one on
  a block of Scroll 1. In scrollturns' run of nearly the same slices of PHerc. 332 it had been the right one, so it can differ from run to run. We have not run #3241.
- **What all of them leave over.** Where pelurus has a wrong number on the key, the sheet graph gives the same one at four points of five.
  Where pelurus is empty, the graph is right at 72 %. At 7.5 % of all points pelurus, the sheet graph, VOLUTA and sheetwalk are all
  wrong or empty, and at 6.5 % all four give the same wrong number.
- **What pelurus adds to it.** The winding sense is an input, so no sign is left open. And its field goes on: to rays, patches, turn
  numbers and a shell for villa's fitter, and to one surface per winding. `infer_volume.py` also writes small surfaces, which we switched
  off: those of every cube, numbered within that cube. We found no program in villa that makes rays, turn numbers or whole windings from
  the solved field. So [`pelurus import`](USAGE.md#with-villas-own-field) now takes the sheet graph's field in. Others carry it on
  as well: [fiber-sheet](https://github.com/jeff-j-chen/fiber-sheet) (jeff-j-chen, code of 21 December) cuts single windings from it,
  scrollturns cut whole turns from it before us, for its comparison on PHerc. 332, and [WrapLink](https://github.com/chnclsr/wraplink) (chnclsr, published on
  31 December) makes rays and strips for villa's fitter from it. By its own scores its fits of the whole of PHerc. 332 have as many points of the hand-drawn lines
  within ± ¼ winding as the team's fit with hand annotation, 60 %, and within ± ½ 86 against 88 % ([test 3](#3-pherc-332-hand-drawn-lines)).
- **What it gives when it is carried on.** Its surfaces, cut by `pelurus surfaces`, are the best we have scored on the ATLAS patches of
  these two blocks ([section 8](#8-pherc-139-atlas-patches-the-test-of-the-alignment-step), at the end). Rays through it helped villa's
  fitter more than ours on the key and as much on the hand fibres
  ([test 2d](#2d-the-same-fitter-with-rays-through-villas-own-field)).
- **Why it is ahead within a quarter.** The sheet graph first moves the phase of every tile onto the sheets. pelurus with lock-in, which does
  something of the kind at every point, comes within 1.2 points of it on the key [0.3, 2.2], but gains nothing on the fibres. The graph
  also keeps one value per 2 × 2 × 2 voxels, we keep one per 8 × 4 × 4. The rows of pelurus here are the field as solved
  (`--not-aligned`), as in tests 1 and 4b.
- **On Grand Prize scrolls** we ran it later, with its default settings: PHerc. 1545 (ACW, slices 7961–9538) and PHerc. 1203 (CW, slices 5961–7538), by [the rule](RULES.md) of 30 December, 14:36. In the finished field, as the program runs, the count goes on across the half plane at 64 % of the places on PHerc. 1545 and 74 % of the places on PHerc. 1203; with the sign of every tile turned it does so at 7 and 0 %. So nothing was turned. That is less than on PHerc. 139; the scan is softer. Its surfaces there, cut by `pelurus import` and `pelurus surfaces`, are in [section 6](#6-grand-prize-scrolls-sheetvotes-judge), next to ours and the three public unrollings (sheetwalk, max-unroll and TurnLinks), and [the neighbouring sheets](#do-neighbouring-sheets-get-different-numbers) as well.
- **What we had to change.** The option `--sheet-graph-phase` stops with an error at this commit
  ([villa #3031](https://github.com/ScrollPrize/villa/pull/3031) has the repair), so the sheet graph ran as a separate command on the tiles
  that the first run had kept. On our T4 the scan was normalised on the CPU, and the network ran in the half
  precision that card has (`float16` where the program asks for `bfloat16`): against full precision, on three tiles, the phase moved by
  at most 0.002 turns. The steps that align and blend the tiles ran with one process instead of eight, because each needs 20 GB.
  PyTorch 2.14.1, Python 3.13.
- **How we read it.** On the key, as for VOLUTA and sheetwalk, one jump of a whole turn per slab was put where it suits the method best.
  The defaults gain 5 points by it (61.5 without), the sheet graph with the right sign nothing. The upper block with the wrong sign can be
  read with the half plane θ = 0 taken either way; we show the better reading. The other one, which we had scored first, gives 57.0 and
  54.8 % in its two slabs. On a made-up scroll about 0.2 % of the
  graph's voxels, all of them half-way between two sheets, were one whole turn off, because the program rounds twice. We do not let such a
  voxel decide for its neighbours. One of our AI reviewers found this before we scored: there it would have cost the graph 3 points within ¼ winding.
- **Time.** One T4 needed 4.8 hours to read the 9,456 tiles of the two blocks, half an hour to align and blend them, and an hour for the
  sheet graph, and once more an hour to try the other sign. Pelurus read the same 1,200 slices of each block in 9,623 tiles, with a step of 144
  voxels instead of 154. On such a card villa's reader took 1.8 seconds a tile and ours, in the windows of test 6, 1.5 to 1.7.

Slab by slab: [pherc139_key_villa.txt](../results/pherc139_key_villa.txt).

## What the model has seen

What the file of the winding surface model v3, villa's training code and other people's notes say about its training data (of its successor v4 the published settings say that it was taught with ATLAS-30K, one of our two judges in tests 6 and 8):

- Its file names two sets of fibre lines. villa's `build_hfiber_cache_gpu.py` makes the one, `s3_sd2_traced`, from the scans of Scroll 1,
  PHerc. 332 and PHerc. MANB that we use, and from PHerc. 1299; `build_hfiber_cache.py` makes the other from twenty
  published files of fibres (AFV V2). max-unroll's notes on PHerc. 826 and 1218 say that v3 was taught with such lines there too.
- It was taught with labelled patches: villa's training code speaks of 28 scrolls, as many as ATLAS-15k has, and max-unroll's notes on
  PHerc. 139 and 826 name ATLAS-30K. Every scroll of tests 6 and 8 is among the 28 of ATLAS-15k. In scrolls with labelled patches the
  code leaves out cubes from the top third of the slices.
- The team's [code of 11 December](https://github.com/ScrollPrize/villa/blob/9d9d0bc34f0e887394b6469c040d62e6f40de7af/vesuvius/src/vesuvius/neural_tracing/winding_models/atlas_winding/build_esrf_unlabeled_pool.py)
  draws cubes without labels from the scan of PHerc. 139 used here, from PHerc. 1451 and from all Grand Prize scrolls. Which cubes is
  not published.
- The same code keeps PHerc. 1667 out:
  [build_pool_224.py](https://github.com/ScrollPrize/villa/blob/9d9d0bc34f0e887394b6469c040d62e6f40de7af/vesuvius/src/vesuvius/neural_tracing/winding_models/atlas_winding/build_pool_224.py)
  calls it "100% excluded as a pure zero-shot evaluation scroll". The file of the model names `pseudo_sheets_v14_224`, which is made from
  that pool, so for cubes without labels this seems to hold. For labelled patches it stays open: max-unroll's notes put a part of the
  scroll into ATLAS-30K. An older winding model of the team was trained on it ([tutorial](https://scrollprize.org/tutorial_spiral#winding-inference)).

So the model has very likely learned from every scroll here except, perhaps, PHerc. 1667. That can flatter whatever reads it:
villa's fitter through its rays, villa's sheet graph, VOLUTA, max-unroll, scrollturns and pelurus. It cannot flatter sheetwalk and TurnLinks, which start from the team's published surface prediction, the one that `--anchor` uses, and not from this model. Our one look at a
part that was probably held out is in [PHerc. 1451](#pherc-1451-slices-900012000-85-fibres-set-aside-by-the-public-table): the lead over
sheetwalk is as large there.

## Where the settings come from

One slab of PHerc. 139 (slices 6144–6335), which lies in the window of test 5 and of no other test; one round without coherence
weights, official model. These numbers were used to choose, so they prove nothing about other data.

| along the normal | along the sheet | 2–5 apart | 6–9 apart | within ¼ | within ½ winding |
|---|---|---|---|---|---|
| absolute, `a = 0.5` | absolute, target T | 84.3 | 77.1 | 72.3 | **90.8** |
| absolute, `a = 0.7` | absolute, target T | 83.7 | 71.9 | 51.2 | 82.7 |
| absolute, `a = 1` | absolute, target T | 81.1 | 61.5 | 47.7 | 59.8 |
| absolute, `a = 0.5` | absolute, no target | 76.4 | 60.3 | 54.4 | 85.1 |
| absolute, `a = 0.5` | squared (best of three weights) | 80.1 | 65.4 | 36.0 | 58.3 |
| squared, `a = 0.25` | absolute, target T | 81.0 | 69.8 | 66.3 | 89.1 |
| squared, `a = 0.25` | squared (λ 25) | 79.3 | 67.3 | 62.1 | 86.7 |
| squared, `a = 1` | absolute, target T | 79.2 | 58.1 | 42.1 | 55.1 |
| squared, `a = 1` | squared (λ 25) | 80.4 | 61.4 | 38.5 | 57.3 |

Most of the gain within half a winding is the asymmetry, in all three shapes of the penalty for which we tried both prices.
Absolute values add the rest, most of all within a quarter of a winding and for pairs far apart. The rows with a square on either
side have the best of three weights, and it was always the outermost of the three, so they may do better than shown. `a = 0.45`
gave 91.2 and `a = 0.3` 86.9.

Checked on two other slabs (5904, 6528), within half a winding, where the field has a value: `a = 1` 76.7 and 71.0, `a = 0.7` 90.8
and 88.4, `a = 0.5` 91.4 and 89.4, `a = 0.3` 89.7 and 88.2. Our own rule had asked for 15 points over `a = 1` in both slabs, and
the first gave 14.7; we went on with `a = 0.5` all the same ([RULES](RULES.md#settings-frozen-at-0820)). For these checks the
tiles were picked through the published surfaces, and in the second slab the field had a value at only 47 % of the points. Read
with all papyrus, as in the tests, and with empty points counted as wrong, `a = 0.5` gives 90.0 and 87.2.

## What we repaired after a loss

Each of these came from a reading that went against us. From then on that window counts as development, and a second reading is marked as one.

1. **Long windows are solved in one piece.** Pieces solved one by one and joined lost whole windings at the seams (first readings of Scroll 1 and PHerc. 1451, test 4).
2. **Surfaces follow `W = k`** from slice to slice instead of rays from the axis, which failed at the folds of PHerc. 1218 (test 6, first reading).
3. **The count is aligned to the scan.** A slow drift had carried whole surfaces off their sheets (PHerc. 800, test 6, first reading).
4. **`--settle` moves surfaces onto the papyrus.** Ours ran beside the sheets in loose places (PHerc. 1667, test 7).
5. **The air around the roll is left out.** Inside the scan's own mask up to a fifth is air, and the model gives it a phase too (PHerc. 125, test 6).
6. **`--anchor` ties the count to the predicted sheets,** for scans in which the sheets hardly stand out (PHerc. 125 again).
7. **`inputs` closes cracks in the patches and cuts rays where the count is unsure** (the fitter on PHerc. 332, test 3).
8. **Surfaces get new columns where a fold grows** ([PHerc. 826](#pherc-826-and-a-repair-of-the-cutter), test 6).
9. **The alignment of point 3 is made continuous by a convex problem** and no longer along a spanning tree, which had put part of a block of PHerc. 332 a whole winding off ([the trial of v4](#the-teams-newer-model-on-one-block)). Looked at on that block and on our released field of that scroll only, where it [changes next to nothing](METHOD.md#taking-out-the-drift).

## What we tried and dropped

- **The same asymmetric penalty inside villa's fitter,** with the model's own rays: 50.8, 50.2 and 46.2 % within half a winding
  for α 0.5, 0.3 and 0.2, against 45–47 % without it. So it is the field that helps, not the penalty alone.
- **Our own reader,** trained on published surfaces: no better than the team's model once the price is asymmetric.
- **Rays of 384 voxels** cut from the field: 16 % within half a winding in a thin slab. Use long ones there.
- **Averaging separately solved pieces:** 17 points lost on Scroll 1.
- **Cutting surfaces along rays from the axis:** as good on the hand fibres of slices 5904–6767 (59.7 against 59.9 %), 16 points worse on the
  ATLAS-15k patches of PHerc. 1218.
- **Moving every finished number onto the nearest ridge of the CT** ("lock-in" in our log): no gain on hand fibres and none within
  ½ winding. Within ¼ winding of the published surfaces it does gain: 72.7 to 76.2 % on the four slabs of test 1. The slow part of
  the same measurement is what the package takes out as drift.
- **Setting the price from the CT, without labels,** by any statistic we tried. The coherence rule above only ranks finished
  fields.
- **Native and enlarged CT together** on PHerc. 139: nothing gained over native alone.
- **On the way to `--anchor`,** all on the window of PHerc. 125, where its first setting gave 86.2 % (ATLAS-15k) and 93.1 % (ATLAS-30K) and the final one 88.1 and 94.0 %:
  - choosing the whole windings in blocks of the scan and not in the scroll's own coordinates: 85.3 and 87.1 %, and on PHerc. 139 it broke down;
  - numbering the predicted sheets first and moving our surfaces onto them: 70.2 and 82.4 %, worse than leaving them where they were;
  - four remedies against two sheets with the same number: none was better by every count ([the table](#do-neighbouring-sheets-get-different-numbers));
  - in the rays, counting a step between two sheets with the same number as a missed winding: on the open slabs of PHerc. 139 the
    number was right as it stood across most of these steps, so we cut the ray there.
