# Method

## The problem

The winding surface model (WSM v3) looks at one tile of 192³ voxels and returns a phase that grows by one from sheet to
sheet. Inside a tile the phase is good. It fails in two ways that matter for a whole scroll:

- **It misses sheets where they are pressed together.** Such a place is often a closed ring: every angle is pressed at the
  same winding, so every ray through it comes out one short, and a majority vote does not help.
- **Tiles do not know each other.** villa's `infer_volume.py` joins them by estimating a sign and an offset per tile, and a wrong
  offset moves everything behind it. Its sheet graph does better ([RESULTS](RESULTS.md#villas-own-dense-field)).

## One field

Pelurus needs no offset to solve. It looks for one function `W` over the whole block, the number of windings from the
inside, whose *slope* agrees with the slopes the tiles saw:

```
minimise over W    Σ_cells  w · price(n · (∇W − G))   +   λ · | (∇W)∥ − T |
```

| symbol | meaning |
|---|---|
| `G` | gradient of the model's phase, taken inside the tile in which the cell lies deepest |
| `n` | normal of the sheets, from the same gradients smoothed over 12 voxels |
| `(∇W)∥` | the part of ∇W along the sheet |
| `T` | the along-sheet part of G if G leans less than 20° from n, else 0 |
| `price(r)` | `a·r` for r > 0 (W counts more than the tile read), `−r` for r < 0; `a = 0.5` |
| `λ` | 16, the price of a change along the sheet |
| `w` | squared CT coherence of the first solution, normalised as described below; 1 in the first round |

The network cannot know which way is out, so its phase may grow or shrink outwards. Every tile gets the sign with which it grows away from
the axis. Where a sheet folds back that is the wrong one: on PHerc. 125 the other sign would agree clearly better with the solved field at 446 of
7,956 tiles, all but one of them more than 1,300 voxels from the axis. Only 5 % of the wrong ATLAS-15k points and none of the ATLAS-30K ones lie in
those tiles, so we have left the rule as it is.

The phase is the one that the network gives at half size (`phi_96`). villa's `infer_volume.py` adds a smooth correction to it, of up to 0.55 windings
and on a lattice of 16³ points per tile. We leave it out, and have not tested what it would change.

`W` is multivalued: one turn around the axis adds one winding. The cut lies at θ = ±π, and every difference that crosses it
carries the known jump of ±1.

**Along the normal** the tiles say how many windings go by. **Along the sheet** nothing should happen: a sheet keeps its
number. Splitting the residual into these two directions is what lets one winding that a pressed place lost be paid for in
few places instead of being smeared over the block. Both terms are absolute values, not squares, for the same reason.

**The price.** With `a = 1` the field takes the median of what the tiles around a winding read; with price `a` it takes the
quantile `1 / (1 + a)`, so `a = 0.5` is the two-thirds quantile. The model misses sheets far more often than it invents
them, so the median is too low in a pressed ring. Two things follow, and both are limits: the price only chooses among
readings that disagree, so it cannot repair a place that every tile reads short; and where the model reads too many, it
makes things worse. The value was set on one slab of PHerc. 139 against published surfaces and then frozen. On the other scrolls
where we tried both, `a = 1` was as good or better ([numbers](RESULTS.md#the-price)); `pelurus solve READING FIELD.npz
--price 0.5 1` writes both.

Others have seen the same lean. max-unroll reads with this model too, and its notes say for eleven scrolls how often a link that the
model makes from a sheet to the next asks for one winding more than the final count, and how often for one less. In ten of them it is
more on the first side, from .05 against .03 (PHerc. 1451) to .43 against .02 (PHerc. 813). On PHerc. 139, where we set the price, the
two are level (.063 and .065). The author of VOLUTA, which solves all of PHerc. 139 at once from this model, checked the turns with
hand fibres: in the upper part of the scroll the numbers are "one or two too low" on turns 91 to 118 and about two too low on turns
1 to 10; in the lower part about one fibre in three is one too high on turns 71 to 90. On PHerc. 332 wsm-winding-constraints-0332 found 248,127 pairs where the first version of
the model counts one winding and windcon's rays two; "neither a global solve nor a different peak threshold would remove it", it says,
and leaves open which of the two is right. Where all tiles read short, our solve cannot repair it either.

**CT coherence.** The scan is demodulated with the first solution: `Z = blur[(CT − local mean) · exp(−2πi W)]`. Where
`W` runs in step with the bright sheets, `|Z|` is large. Normalised to 0..1 it is a *local* measure of how well `W` fits
the scan, and it needs no labels. It drops where `W` skips a sheet, but beyond that place it cannot tell that a winding was skipped:
there `W` is a whole number off, `exp(−2πi W)` is the same as before, and the coherence is high again. So a high coherence
does not certify the absolute numbers, nor the difference between two places with a bad place between them.

In the second round it weighs the readings. With `q` the coherence (blur σ = 16 voxels) divided by its mean over the
papyrus and kept between 0.05 and 3, the weight is `w = q² / mean(q²)`. The coherence is also saved with the field. The mean
angle of `Z` sets the one free constant, so that on average integers of `W` lie on the sheets.

**Air around the roll.** A masked scan is zero outside a hull drawn around the scroll, but between that hull and the papyrus there is
air: 11 % of what the mask holds in the window of PHerc. 125, 12 % in that of PHerc. 1545. The network reads a flat phase there, and the
coherence takes smooth air for a perfect fit. In truth one sheet after the other ends at that rim; the flat air held `W` at one value all
along it, and windings went missing in the last 100 to 200 voxels of papyrus. So `solve` first looks for this air: blocks of 8³
voxels whose mean grey lies below Otsu's threshold, that are not in a gap of less than 64 voxels between sheets, and that hang together
with the outside of the hull. What was read there is dropped. Hollows inside the roll keep their readings, and `--keep-air` keeps all.
We found this on PHerc. 125, after its second reading. Every number in [RESULTS](RESULTS.md) is from before this repair unless it says otherwise
([RULES](RULES.md), 29 December, 18:34).

**Choosing between fields.** The same slices can be read at their own size and enlarged, and solved with other prices.
`pelurus choose` compares such candidates by their mean coherence, here with a wider blur (σ = 48 voxels), over the cells
that hold papyrus in all of them, and the one with the highest value is kept. The limits above hold here too: it tells
which candidate fits the scan in more places, not that its numbers are right.

## Taking out the drift

One constant is not enough. A small error in every winding adds up, and over a hundred windings the count can run a whole
winding fast or slow: in one part of the scroll the integers lie on the sheets, in the next between two of them. The count from one
sheet to the next is still right, but a surface cut at `W = k` then slides slowly from its sheet onto the neighbour. We found this
when somebody else's judge put our surfaces of PHerc. 800 behind sheetwalk's (test 6).

The scan shows the drift without labels. The angle of `Z`, here with the wider blur (σ = 48 voxels), is the distance between the
integers of `W` and the sheets, up to whole windings. It is

1. averaged over blocks of 32 voxels,
2. made continuous from block to block, with as few jumps and as little drift as the scan allows (see below),
3. smoothed over one block (Gaussian) and carried on into the empty ones, and
4. added to `W`.

Step 2 is a second convex problem. Where a sheet was skipped or counted twice, the phases around its end do not close, and the drift has
to jump by a whole winding somewhere near. We take the drift `d` with the least sum of `w·|Δd − Δφ| + 0.1·|Δd|` over all pairs of neighbouring
blocks. `Δφ` is the difference of their phases, wrapped into ± ½ winding, and `w` the smaller of their two weights, divided by the mean of all (weight:
squared length of the mean `Z` times the share of papyrus; blocks with less than 10 % papyrus are left out). Both costs are rounded off below 0.02 winding, and 30 rounds of re-weighted least squares solve the problem. So the jumps lie
where little was measured, on as small a face as possible, and a drift that nothing calls for costs, too. Each block then gets its own phase back, on the branch next to `d`.

The size of the blocks and the smoothing are the first numbers we wrote down, and we did not tune them. `solve` stores the drift beside the count. `inputs` and
`surfaces` take it out unless they are told `--not-aligned`.

Only a fraction of a winding is measured. A sheet that was skipped or counted twice stays so, and where the drift changes by half a
winding within a block, or no sheets are to be seen, the result can settle on the wrong one. And where `w` is below about 0.1, that is where the coherence is less than about a third of the usual, step 2 holds the drift still
rather than follow the phases. If the count really drifts by more than half a winding across such a place, what lies beyond it ends up a whole winding off, even if the phases there are clean.

**Until 31 December 2026, 13:52, step 2 was another one:** it went along a spanning tree that began with the neighbours that were measured best. In [one block of PHerc. 332](RESULTS.md#the-teams-newer-model-on-one-block)
that put part of the roll a whole winding off: within ¼ winding were 42.7 % of the points of hand-drawn lines with the step, 68.6 % without it and 67.9 % with the step as it is now. We found the new way, and its 0.1, on this very block, out of ten variants of two
ways, with the lines in sight. On our released field of that scroll at the scan's own size (slices 1712 to 4632, more than a third of the roll) the two hardly differ: with the new step, run on the phases that its drift still holds, 99.5 % of the blocks come out within half a winding of the old result, and 71.1 and 90.6 % of the points of all 51 lines lie within ¼ and ½ winding, 71.0 and 90.5 % with the old one (looked at after the change).
**Every aligned score in this repository is from the spanning tree, except the rows of that section that say otherwise, and so is the drift that the released fields hold.**
The example notebook, and the coloured slice of PHerc. 332 in the README, were made with the new step, and a field that you solve yourself gets it.

The rays of our fits in the Grand Prize windows and on Scroll 1, and of our second fit of PHerc. 332, were lined up by the old step, too; those on PHerc. 139 and of our first fit of PHerc. 332 were not lined up at all.
What the old step does to rays we have measured on the benchmark window of Scroll 1 only: it changes the difference between two crossings of one ray, 3 to 15 crossings apart, by half a winding or more in 5 % of the pairs.

Why does the count drift at all? We think that the price is the cause: the two-thirds quantile counts a little too much wherever the readings scatter around the
right value. It fits what we see in PHerc. 332, where the field with `a = 0.5` drifts by half a winding and the one with `a = 1`
does not. But those two also differ in the enlargement of the scan, so this is no proof.

## Tying the tiles to the predicted sheets

The solver uses the slope of a tile's phase and throws its zero away. The step above looks for the sheets in the scan instead, and for
that they have to stand out in it. In the windows of PHerc. 125 and 1545 they hardly do: the mean coherence (σ = 48) is 0.07 there,
against 0.32 on PHerc. 139. On PHerc. 125 the count was right at about 98 % of the points inside a patch of the judge, and we were still
behind, because the surfaces lay beside the sheets.

The network knows better where they are, and for most scans the team has published where its surface model sees the inner face of a sheet
(`surface-m7`, April 2026). With `pelurus solve --anchor` the tiles get their zeros back:

1. **The zero of a tile** is the mean angle of its phase on the predicted sheets (above 0.45, weighted by the square of the prediction, the
   outer 10 voxels left out). The length of that mean, 0 to 1, tells how well tile and prediction agree. A tile below 0.15 gets no zero.
2. **How far `W` is off** in a cell is then the angle of phase + zero − `W`, averaged over the tiles that reach it. It is known only up to
   whole windings. Rounding every cell by itself would tear a sheet wherever `W` is about half a winding off.
3. **The whole windings are chosen in the scroll's own coordinates.** The block is folded into boxes of 16 slices, half a degree and a quarter
   of a winding, and after a full turn a row of boxes goes on as the next winding. In this grid a sheet is a plane. The whole numbers of the
   boxes are those that cost least: 16 for every winding by which the correction changes along a sheet, 1 for every winding by which it
   changes from one quarter to the next, each weighted by how well the tiles in the boxes agree. A change along a sheet tears it. A change
   across it is a winding that the count had missed or made up, and that is what we are after. A third price, 0.002 for every winding of
   correction, only breaks ties. It has to be that small: it is paid in the whole volume, the others only on a surface. With 0.2, our first
   setting, made-up scrolls with a slowly drifting count got a closed ring of double numbers instead of the right ones
   ([RULES.md](RULES.md), 30 December, 02:02). This is a linear program whose corners are whole numbers. It is solved like the field, by
   ADMM and FFT, until 99.8 % of the boxes hold whole numbers, and rounded. Near the axis, where a box is narrower than a cell, a cell counts for every box it covers. A box that
   no tile with a zero reaches carries on the correction of the nearest one along the sheet.
4. **A cell** is moved by the mean of its own angle and that of its box, on the branch that the box has chosen.

If fewer than half of the tiles find a sheet, or their median agreement is below 0.25, `W` stays as it is and the drift is taken out as above.

The published predictions keep every second voxel; they do not average, as the scans do. The program that made the fields of test 6 had looked half a voxel beside the right place. The package does not, since 30 December. On the open block of PHerc. 139 this puts 91.9 % instead of 91.0 % of the ATLAS-15k points within 2 voxels of the right turn, and no measure got worse. The fields that we release for test 6, that of PHerc. 1447 among them, are the ones that were judged. That program tied them, so they do not have this repair.

A second fault was in the package alone, until the evening of 30 December. `solve --anchor` measured the zero of every tile with the sign that the tile had while the air around the roll was still in, and used it with the signs that
came out without that air. Near the rim some of these signs turn, and there the zero went the wrong way: on a made-up roll at 8 % of the tiles, none of them further in. The program that made the released fields takes both from the same readings.

The signs at the rim had a fault of their own, and the released fields have it. A tile that keeps hardly any papyrus once the air is gone was given a plus without being judged. Now the judging goes right up
to the edge of the tile, and a tile with next to nothing gives no reading. On PHerc. 125 this turns 161 of 8,479 tiles and leaves out 491, together 0.3 % of all readings. At 140 of the 161 the new sign is the one that the
solved field has. In the same place a cell could lose its reading to an empty neighbour that has no part in it; it keeps it now, which in a made-up roll is 1 % of
the cells, all at the rim.

This came last, in the night to 30 December. The settings were found on the window of PHerc. 125, which we had read four times by then, and
looked at once more on the open block of PHerc. 139 ([what it changes](RESULTS.md#tied-to-the-predicted-sheets-what---anchor-changes)). The test came
afterwards, on windows that had not been opened ([test 6](RESULTS.md#6-grand-prize-scrolls-sheetvotes-judge)). Two limits:

- **Two neighbouring sheets can end up with the same number,** where the tiles read one winding too few. One of the two is then missing from
  the surfaces. The price does not prevent it: it counts whole windings between two boxes, and a fall of the correction that is spread over two
  boxes is free. Dearer prices made other faults ([what we tried](RESULTS.md#do-neighbouring-sheets-get-different-numbers)). Shared numbers concern 14 % of the points of the ATLAS-15k patches on PHerc. 125, and 17, 9, 9 and 1 % on PHerc. 1545, 1203, 826 and 1447
  ([how that was measured](RESULTS.md#do-neighbouring-sheets-get-different-numbers)).
- **The judge of test 6 is not neutral here.** The predicted sheets are inner faces, so are the patches of ATLAS, and network and
  prediction have learned from such surfaces. A part of the gain there is that we now keep to the same face. Hand fibres do not favour a
  face. They gain too, but less.

## Solving it

The problem is convex. ADMM splits it into

1. a Poisson equation for `W`, solved by FFT on a grid of 8 × 4 × 4 voxels, and
2. a closed-form step in every cell: a shifted soft threshold along the normal (with two different thresholds, one per
   side) and a shrinkage of the along-sheet vector towards `T`.

150 iterations with over-relaxation 1.7, two rounds.

**A whole scroll is one problem.** The field takes 4 bytes a cell and has to fit on the graphics card. The solver's state
(6 bytes) and the readings (12) stay in main memory when the card is too small, and pass through it in slabs.

**Do not solve pieces and average them where they overlap.** We did that first, and it cost 17 points on the hand-traced
fibres of PHercParis4. Three pieces of 768 slices agreed with the whole window to 0.01 winding outside a radius of 2,000
voxels, but inside 1,000 voxels the upper one was 2.5 windings off and the lower one 1.7, in opposite directions: near the
axis the count depends on everything around it. One solve of the whole window needs no new setting and has no seam.

## What comes out

- `field.npz`: `W` as it was solved, its drift, papyrus mask and coherence, with the volume, level, winding sense and
  umbilicus they belong to.
- `pelurus inputs`: the three inputs of villa's spiral fitter that carry winding numbers, and an outer shell.
  - *Rays* have the format of the official `winding_inference_crossings` store; a crossing is a place where `W` passes an
    integer. A ray is cut where the CT coherence is low, and where the number does not go up by one. The count goes wrong there most often, and the fitter compares every
    crossing of a ray with every other.
  - *Patches* leave out places where the coherence is low, but cracks and holes up to 32 voxels wide are closed along `W = k`.
    The fitter goes on with the largest connected piece of a patch, so that one crack costs all that lies beyond it.
  - *The number* of a patch is written at a node that the fitter keeps: it also shaves the rim off every patch, and drops
    numbers that lie elsewhere.
- `pelurus surfaces`: one tifxyz per winding; with `--settle`, on the papyrus itself.

**A surface is the line `W = k`, followed through every slice.** We first cut the surfaces along straight rays from the axis.
That loses a sheet where it folds back or runs almost straight away from the axis, and we saw the size of it only when
somebody else's judge measured the surfaces of PHerc. 1218 (test 6). Now the line is traced with marching squares on a 2-voxel grid.
It crosses gaps on values filled in from around, and beyond the outermost papyrus `W` is carried on at one winding per 16
voxels, so that an outer winding can close. In both places it is only a path: a node is written where there is papyrus within
6 voxels whose own `W` agrees with it, and not within 6 voxels of the axis or 4 of the block's edge.

The nodes of a slice are carried to the next one: each goes to the nearest place on the new line, they keep their order, and weak springs
between neighbours keep them from crowding. So a column stays on its piece of papyrus, and a picture painted on the mesh is not smeared.
Where a fold grows, the sheet gets longer; a column is added wherever two of them are more than one and a half steps apart, and the nodes are spaced for nine
slices out of ten, not for the middle one (both since 30 December, [why](RESULTS.md#pherc-826-and-a-repair-of-the-cutter)).

In every slice one line per winding is kept, the longest that goes once around. Closed loops, and pieces that leave the cut and
come back to it on the same side, are in no surface. On the two to five slices per field that we counted, that was 0.1 % of the length
on papyrus or less in PHerc. 139, PHerc. 800 and Scroll 1, up to 0.6 % in PHerc. 332, 0.7 % in PHerc. 1451, 3.5 % in PHerc. MANB and
4.1 % in PHerc. 1218. In PHerc. 1218 these are, where we looked, windings of the pressed core that close beside the axis.

**Onto the sheet (`--settle`).** `W = k` tells which sheet a surface belongs to, but not exactly where that sheet lies. Where the
scroll is wound loosely, the field is a smooth bridge from one sheet to the next, and the line runs 5 to 15 voxels beside the papyrus.
With `--settle` the scan is read once more, along the normal of every node, 24 voxels to either side, and the node moves to the centre
of the grey values there: the phase of their first Fourier term, summed over the neighbours on the sheet. First over half a winding to
either side, which finds the sheet, then over 12 voxels at most, which finds its middle when splinters float beside it. Half a winding is
as far as a node can go, so its number stays. The patches of `inputs` can be moved the same way. scrollturns ends with such a step, and
others had it too (below); ours came last, after we had seen why we lost on PHerc. 1667 ([RESULTS.md](RESULTS.md#7-pherc-1667-the-whole-roll)).

**Winding numbers.** `W` has one free integer. It is set by extrapolation: the windings between 230 and 575 voxels from
the axis are taken to go on inwards at the spacing they have there. When the fitter is to be tied to these numbers,
`--shift start` takes instead the integer that puts the sheets closest to the spiral it starts from. The fitter begins a
turn at θ = ±π on ACW scrolls, like `W`, but at θ = 0 on CW ones. On those the written numbers are therefore one lower
than `W` says where θ < 0, and the surfaces are cut at θ = 0.

## What is ours and what is not

The reader is the organisers' network, unchanged. Almost every part around it had been used before. The last paragraph says what we
did not find.

**A dense field of winding numbers**

| who | from what, and how |
|---|---|
| [scroll-interferometry](https://github.com/ianonuska/scroll-interferometry) (ianonuska, Aug 2026) | the phase of the scan itself, one slice or five at a time, convex least squares |
| [winding-field](https://github.com/LimeGS/winding-field) (LimeGS, since Oct 2026) | fibres and the model's surfaces, squared costs, some of them one-sided; in December [two for all of PHerc. 1447](https://huggingface.co/datasets/LimeGS/PHerc.1447-winding-field), one from this model alone and one with fibres |
| [vesuvius-phase-field-winding](https://github.com/7jycwjmbfn-eng/vesuvius-phase-field-winding) (7jycwjmbfn-eng, 8 Oct 2026) | the phase from a network of its own, unwrapped tile by tile, whole numbers between the tiles at the least absolute cost; its surfaces are level sets of the field |
| [winding-auto](https://github.com/Doreen1113/winding-auto) (Doreen1113, Nov 2026) | surface predictions, slice by slice, least squares |
| [HercUnwrap](https://github.com/jimmylomro/hercUNet/blob/main/docs/hercunwrap.md) (jimmylomro, Nov 2026) | a field of its own, whose solver is not public; it cuts every winding out of it, or out of a field by somebody else, as a surface |
| villa's `infer_volume.py` (Dec 2026) | this model, with a sign and an offset for each tile, or with whole numbers from a minimum cut between pieces of sheet (`sheet_graph_sync.py`); `infer_v15.py` (31 Dec 2026) for models of its next architecture, with a sign and a whole number for each tile |
| [windsync](https://github.com/mevlanayalcin/vesuvius-windsync) (mevlanayalcin, Dec 2026) | this model, a Poisson equation |
| [fiber-sheet](https://github.com/jeff-j-chen/fiber-sheet) (jeff-j-chen, 21 and 30 Dec 2026) | this model: a field put together with the solver of villa's sheet graph, and for one loose piece of PHerc. 9B a Poisson equation on the slope of the phase |
| [VOLUTA](https://github.com/AndreasHad04/pherc139-unrolled) (AndreasHad04, Dec 2026) | this model, all steps of a whole scroll solved together, on points of the sheets instead of a grid |
| [max-public](https://github.com/SuperOptimizer/max-public) (SuperOptimizer, `tools/uw/uwfield.c`, 25 Dec 2026) | this model, symmetric L1 |
| [max](https://github.com/SuperOptimizer/max) (SuperOptimizer, `tools/uw/uwvol.c`, 31 Dec 2026) | the votes of this model and the strip that max-unroll has unrolled, the holes filled by a spline |
| [scrollturns](https://github.com/NikhilGogu/scrollturns) (NikhilGogu, Dec 2026) | this model, a whole scroll |
| [spiral-ct-init](https://github.com/iamwangxi/spiral-ct-init) (iamwangxi, 28 Dec 2026) | the direction of the sheets in the CT, coarse, least squares, as a start for the spiral fitter |
| villa's [fibre pipeline](https://github.com/ScrollPrize/villa/blob/25e29a451/vesuvius/docs/wgraph-unwrap-pipeline.md) (`vc_winding_map`, in villa since 29 Dec 2026) | the winding numbers of traced fibres, a smooth field, coarse to fine |

Two whole-roll unrollings that came out on 29 December number points or patches of the sheets, not a grid:
[turnfield](https://github.com/CarlQLange/vesuvius-turnfield) (CarlQLange) with a small network of its own, and
[vesuvius-pipeline](https://github.com/daviddemeij/vesuvius-pipeline) (daviddemeij), which reads this model on four shifted grids, as max-unroll does.

Four that came out in the last days of December cut the published surface prediction into pieces and give each piece a whole number, by methods whose minimum is proven:
[TurnLinks](https://github.com/marttibot/turnlinks) (marttibot, 27 December, whole prize scrolls on 29 and 30 December) as a network flow, with fibres as constraints and another unrolling as a witness;
[Monograph](https://github.com/yigitkucuk/monograph) (yigitkucuk, 30 December) as a minimum cut, around a continuous count on the same pieces that it finds first with an asymmetric absolute cost;
[SpiraFolia](https://github.com/saksham-loonker/SpiraFolia) (saksham-loonker, since 25 December) as a minimum cut; and [DETOUR](https://github.com/let-the-dreamers-rise/detour)
(let-the-dreamers-rise, since 25 December) in one exact optimisation for all heights, along rays that bend with the sheets, after boosted trees have judged every step.
[lattice-unroll](https://github.com/mrwatts88/lattice-unroll) (mrwatts88, 11 November) had done so with the team's surface tracks, by minimum cuts.
[AxWraps](https://github.com/axquiles/AxWraps) (axquiles, since 25 December) starts one step earlier: it marks the sheets of the scan anew with a newer network, asks the winding model as well,
and solves the numbers of millions of small patches at once, with least absolute violations. It finds the axis by itself, writes one surface per winding, and rays for
villa's fitter without an earlier fit. By its own tables its surfaces are ahead of scrollturns' on the hand-drawn lines of PHerc. 332, and
scrollturns' count is ahead of its own there.

**Absolute costs** for winding numbers on a graph: winding-sync (abundantjoe, July 2026), scrolls (tf-kelly, Oct), vesuvius-phase-field-winding (Oct), sheetfit (mstege,
Nov), villa's `vc_wgraph` (Nov), HoloLock (HassamGani, Dec), turncount (YKZidan, Dec), jury (RaduGoga, Dec), TurnLinks and Monograph.

**The asymmetric penalty.** Phase unwrapping has priced positive and negative corrections differently since at least Carballo &
Fieguth (2000), and SNAPHU does so too. For scroll windings
[HerculeX](https://github.com/adambetka2/HerculeX/blob/2a57289/README.md) (adambetka2, Nov 2026) already charged half price in the
same direction because a ray "can miss a faint sheet". **villa's `sheet_graph_sync.py`** (15 Dec 2026), which starts from this model's
tiles too, solves one convex problem for the whole volume with an absolute cost along the sheet and one across it that is 4.5 times as
high where the count has a turn fewer than the tile read as where it has one more: the same direction as ours. [RectoBridge](https://github.com/sqa2022/rectobridge) (sqa2022, 28 Dec 2026) does the like
from surface predictions, with four units against one. TurnLinks has two prices as well, for a sheet that was seen twice and for one that is hidden, taken from steps counted on PHerc. 139,
and Monograph an asymmetric absolute cost for its first, continuous count. All four number pieces of sheet; we put the same kind of cost on
the gradient of a continuous field. villa's `vc_wgraph`, **spiral-fit-repair**, **VOLUTA** and **KOLLEMA**, **winding-field**,
**scroll-tools**, **AxWraps** (until 29 December vesuvius-wraps) and **windvote** use similar costs.

**The alignment.** Both halves were there before us in **winding-field-cli** (LimeGS, Dec 2026): a phase of the count that is read
from the scan, one for the whole spiral, and a slow, smooth correction of the field, fitted to traced fibres or verified patches.
villa's `sheet_graph_sync.py` moves the phase of every tile onto the sheets before it joins them, and villa's `snap_to_sheet.py` moves a
fitted spiral onto the model's sheets by a smooth shift. **sheet-ridge-audit** (landonking0808, Oct 2026) measures the same angle along the normals of a
finished mesh and unwraps it over the mesh, to find faults. Ours measures the slow correction itself in the scan and applies it to
the whole field.

**Tying to the predicted sheets.** Every part of `--anchor` has been there before.

- *A zero for each tile, read on the sheets:* villa's `sheet_graph_sync.py` (15 Dec 2026), windsync, scrollturns and max-public read it on the
  sheets that the winding model itself shows. Fractions of a winding read on published predicted sheets are in villa's branch
  `winding-field-exps` (13 Oct 2026), [sheetfit](https://github.com/mstege/sheetfit) (mstege, 6 Nov), winding-auto (27 Nov) and restack (25 Dec).
- *The mean angle of phase minus count, added to the count:* [ufsm](https://github.com/SuperOptimizer/ufsm/blob/23c6f743c80204575128352e2e92e0ec3ecccd39/src/countfield.c#L1-L18)
  (SuperOptimizer, 26 Oct 2026). In radar interferometry that is the congruence step (Pritt 1997).
- *Whole windings added at the least cost to something that has numbers already:*
  [ScrollFiesta](https://github.com/Hob3rMallow/scrollfiesta_public/blob/2eff02240fb131f8248ebc43079235ca980cd57f/src/whole/atlas_overlap_fix.h#L30-L45) (Hob3rMallow, 31 Jul 2026) and
  [restack](https://github.com/mucunfo/scroll-tools/blob/609ece0c6aa1f170f13389acf87bc9d3f3a092d7/restack/src/winding.cpp#L1-L10) (mucunfo, 25 Dec) pay for the same three things
  as we do, for pieces of surface: a tear, a double number, and the size of the change.
  [vesuvius-scrolling](https://github.com/Jashann/vesuvius-scrolling/blob/4f4997adcccaa9124ab5af02605233f7e3388c69/pcu/regionsync.py#L1-L82) (Jashann, 29 Sep) does it for regions of a dense count, with a linear
  program whose corners are whole numbers; so do ufsm, winding-auto, [Threadline Surface](https://github.com/threadline-dev/threadline-surface) (28 Dec) and
  max-unroll for pieces of sheet. For radar images it goes back to minimum-cost flow (Costantini 1998) and to Chen & Zebker (2002). VOLUTA's
  notes describe a price on numbers that no sheet carries, and one on leaving a first count; its code is not out yet.
- *A grid that runs on along the spiral:* the team's spiral fitter has one (2024). [Spiral
  Refine](https://github.com/Wangzhonghan311/spiral-refine) (Wangzhonghan311, 15 Dec 2026, with ADMM), [ScrollJoin](https://github.com/MuhittinYilmazer/ScrollJoin) (20 Dec) and Threadline Surface, with a
  knot every half turn, correct a finished fit on one.
- **tifxyz-mesh-correct** (Kaymue-commits, 6 Dec 2026) and **layerslip** (cwklurks, 25 Dec) use the same published prediction to put finished
  surfaces back onto the sheet that they had left.

Ours does all this to a dense field, before any surface is cut. We found no earlier public work, as of 31 December 2026, that combines these three
steps: a zero for each tile, read on the predicted sheets; the angle of phase + zero − `W`; and whole windings chosen at the least cost on a
grid that runs on along the spiral.

**Surfaces that are moved onto the papyrus at the end:** villa's `snap_to_sheet.py` (a branch, 23 Dec 2026), **scrollturns** (`settle`, 25
Dec 2026; it takes the grey values along the normal as well, on the surfaces of any method), **RectoBridge** (28 Dec), **VOLUTA** 1.1 of
PHerc. 332 (29 Dec), with a small network that has learned from hand fibres, and **rollcall** (passhatk, 30 Dec), which moves the windings of a finished fit.

**The CT enlarged 1.5 times:** **max-public** (24 Dec 2026) and **scrollturns** (25 Dec 2026). A pull request to villa ([#3236](https://github.com/ScrollPrize/villa/pull/3236),
AndreasHad04, 31 Dec, closed by its author the same day) went the other way: it read every tile at the scan's own size and shrunk to 0.85 and 0.75 of it, and kept the middle value.

**Rays that are cut where the count is unsure:** **scrollturns** (25 Dec 2026) breaks its rays where the count jumps and leaves out the
passages it is not sure of. Ours are cut where the coherence with the scan is low and, like theirs, where the count jumps.

**Whole windings out of villa's own dense field,** which `pelurus import` leads to: **fiber-sheet** (code of 21 Dec 2026) cuts single windings from it, and **scrollturns** made whole turns on
PHerc. 332, for its comparison with the team's program. villa's `fast_multiseam_engine.py` (Dec 2026) traces whole turns from the same model's single tiles, not from
that field: slab by slab (its own example is 160 slices 57 µm apart), and it can save one line per turn and slice. We have not run it.

**Fitter inputs out of that field,** as `pelurus import` and `pelurus inputs` make them: [WrapLink](https://github.com/chnclsr/wraplink) (chnclsr, 31 Dec 2026) makes rays from it, filtered by a small
network of its own, and strips that stay on one sheet (`same_windings`): round the scroll, some for more than a whole turn, and along it.

**Winding numbers of one's own making for the official fitter:** **windings** (SirProdigle, 7 Dec 2026), **sheetlock-unwrap** (stantheman0128,
9 Dec), **wsm-winding-constraints-0332**
(TAUIL-Abd-Elilah, 13 Dec), **HoloLock** (HassamGani, 19 Dec), the S4 recipe of LynnHenry (21 Dec), **wsm-v3-bridge** (ToukoUrsin,
22 Dec), **windcon**, **windsync**, **scrollturns**, **spiral-fit-repair**, **sheetwalk**, **sheetvote**, **sheetstack**,
**turncount**, **OneSheet** (praysimanjuntak, `link_windings.py`, on the count of **lattice-unroll**), **TurnLinks**, **Monograph**, **SpiraFolia**, **DETOUR**, **AxWraps**, **gyre** (conjfrnk, 29 Dec: turns counted between points of the scan, without this model),
**PatchTies** (mikulrai, 30 Dec: turns counted between checked patches, from fields that the team publishes); without this model also
**vesuvius-phase-field-winding** (8 Oct), **vesuvius-spiral-chains** (CanadaApollo6, 28 Oct), **windcert** (Raj037, 18 Dec), **cohomowind** (ybkim95, 22 Dec), **sheet-guard** (archie-fox, 22 Dec, between finished surfaces that lie next to each other),
**wraplink** (rotem4997, 24 Dec, not the one above) and **layercount** (arandomhooman, 25 Dec). There are more.

What we have not found elsewhere, as of 31 December 2026: solving a dense field straight from the slope of this model's phase, in one convex problem with the
asymmetric penalty along the normal and an absolute penalty along the sheet, with the conditional target `T`, by ADMM and
FFT. We could not check Discord or unpublished work.
