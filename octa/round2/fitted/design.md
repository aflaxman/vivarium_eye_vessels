# Design "fitted" (round 2): the beds as foams between islands of tissue

The pattern replaces the superficial (1), intermediate (2) and deep (3) bed and the terminal ring of the prototype "units". Units' layer model, zone outline, drawn vessels with depth, units, nerve-fibre bed (0) and exchange format are kept. No flow is solved. Lengths in mm unless um is written. Code: `proto/` (README there), numbers: `measured.json`, log: `log.md`.

## 1. What the measurements said

On the hand tracings (regions 1 to 30 only; `proto/graphstats.py`, one code for tracings and for drawings of a network):

- Loops are long: elongation (square root of the ratio of principal second moments) median 1.94, 47 % over 2; neighbouring loops share a direction (0.26 on a scale from 0 to 1).
- Three-way junctions are nearer a T than a Y (angles 152 and 91 degrees).
- Thin vessels run round the avascular zone, not towards it: mean cos 2(direction - radial) is -0.18, -0.23, -0.12, -0.08 at 0 to 60, 60 to 120, 120 to 200, 200 to 300 um from its border. Relative to the nearest wide vessel there is no preferred direction (|value| under 0.05 out to 220 um).
- A honeycomb cannot give this (tried, `log.md` 08:10): the cells of stretched points zigzag, they do not form rows.
- Histology (An 2020, Figure 5; looked at only): superficial loops long and narrow; intermediate bed sparse and curly; in the deep bed five to eight long capillaries run side by side into each venule from 200 to 300 um away.
- Real pictures show less than is there: OCTAGON deep slabs have 0.14 of the dark ground in closed loops and 0.44 of their skeleton in pieces with a free end.

## 2. The generator (`pattern.bed_mesh`): fields in, a planar graph out

A bed is the foam between islands of tissue. An island is the tissue nearer to one short straight line (its centre line) than to any other; where the bed has no direction the line is a point and the foam a honeycomb. Rows, shallow forks and short cross pieces follow by themselves.

Inputs at every place: islands per area n, aspect q (length over width, 1 or more), axis, kind (0 island of the bed, 1 empty island, 2 no centre); and seams: lines given by the caller that are cells of their own whatever happens.

1. Candidates: jittered triangular lattice of 23 um at absolute coordinates; a candidate stays when a hash of its lattice cell is below 3 n' / (lattice points per area), n' = n / yield(q).
2. Island: width w = 1 / sqrt(n' q); centre line of length (q - 1) w u about the candidate along the axis there, u uniform in 0.4 to 1.6 by hash, half length at most 90 um; gap g = 0.5 w, at most 60 um.
3. Hard core: two islands clash when their centre lines are nearer than the mean of their gaps; a seam point keeps islands at its own gap. Priorities are hashes; three passes of growth's `keep_apart`. Places are rounded to 1 nm first.
4. Foam: points every 0.4 w (10 to 24 um) along each centre line, the seam points, Delaunay, circumcentres; an edge stays when its two sides belong to different cells that are not both empty. An edge between an empty cell and a cell of the bed is a border.
5. `yield` and the length of the foam per sqrt(islands per area) were calibrated on uniform fields by aspect (1: 1.43 and 1.97; 2: 0.98 and 2.11; 4: 0.81 and 2.39; `work/calibrate_yield.py`); n follows from the length asked for.

Then (`field.make_bed`): blind ends go; vertices with two edges move half way to the middle of their neighbours, junctions 0.15 of the way, eight rounds; at a junction the two edges that make the straightest pair run on into each other and the third ends there (a T, as measured); every edge is a Hermite curve with those tangents, displaced by a tissue-fixed warp (5 um times 0.8 / 2.2 / 1.0 in beds 1 / 2 / 3, wavelengths 60 to 200 um), cut into pieces of at most 10 um.

## 3. The beds

Common to the three beds. Length asked for: `length` x eye and bed density traits x units' fall with eccentricity x sqrt(units' foveal rise) x exp(s m), m a noise of 0.25 to 0.7 mm. Direction where nothing else gives one: a smooth random field (two noises of 0.5 to 1.2 mm as a vector of twice the angle); the aspect is 1 + (`aspect` - 1) x its strength (0 to 1.8, mean 1). Within 50 um outside the inner edge of a bed (fading to 250 um) the islands lie along the edge with weight 0.4 and aspect `aspect_edge`.

**Superficial bed.** Every point of a drawn vessel (pieces of 12 um) that lies in the sheet (units' rule: sheet at most about 50 um below its lower wall) is a seam, an empty cell: the bed cannot run over a drawn vessel. Its clearance is radius + units' capillary-free zone (arteries) or + 4 um (veins); a clearance over 18 um gets a line of seam points on either side, 12 um inside it, so that the islands beside an artery are as wide as any. Where a capillary reaches a vessel cell it enters the vessel (a tie to that point of the vessel, lumen 1.22 or 1.42 capillary lumens) unless the vessel is an artery of 15 um or more: there the border stays as an arcade at the edge of the free zone. 
**Terminal ring.** The zone is one empty seam cell laid along units' outline, 18 um inside it. A row of cells of the bed stands on the outline: straight lines of 45 to 100 um (hash), 12 um apart, 14 to 31 um outside the outline (hash), left out where a drawn vessel is. The borders between the zone and the cells of the bed are the ring (role "terminal ring"): a closed polygon of straight sides with a notch between sides, on the planned outline (median 3 um off). A capillary of the ring that reaches a drawn vessel enters it. The zone label is the polygon through the ring.

**Intermediate bed.** No seams. Inside its inner edge (units' line of critical thickness + 20 um) and on the nerve head stand empty islands, so the bed ends in a ragged border of its own. Aspect 1.6, the most waviness. A venule or arteriole between beds arrives at the nearest junction of three capillaries within 160 um (30 um from another such place, an arteriole 60 um from a draining one); the capillaries that meet there are 1.22 or 1.42 lumens wide.

**Deep bed.** Each collecting venule of units' plan (3 to 9 per mm2) gets a stem in the plane of the bed: units' bowed line from where it begins to its foot, two arms of 80 to 160 um at the far end (three when the line is under 60 um) and one side branch of 60 to 120 um, none into the hollow; lumens from 9.4 um at the tips to 17.8 um at the foot. The stem is a seam; every capillary that reaches it enters it. Within 150 um of a stem (fading to 320 um) the islands point at the nearest point of the stem, turned by 10 to 35 degrees to one side per venule (a vortex), with aspect 4; the bed is 1.25 times as dense at a stem as the mean and 0.85 beyond its reach; capillaries are 12 % wider at a stem (fading over 60 um). Inner edge at critical thickness + 32 um, empty islands inside it. Feeding as in units, on junctions at least 60 um from a stem.

**Between beds**: units' vessels (roles descending arteriole, ascending venule, capillary between beds), on junctions of the foams. **Lumens**: eye lumen x exp(0.13 z), z a hash of the two cells of the wall, 0.62 to 1.45. **What stays** (`assemble.settle`): blind ends go, then every connected part of made vessels that does not touch both a drawn artery and a drawn vein.

## 4. Rules kept

- **Randomness**: every choice of the new beds is a hash (splitmix64) of whole numbers: lattice cell indices, the pair of cells of a wall, the three cells of a vertex, the tissue site of a unit, the number of a ring side. Noises are 24 plane waves whose parameters are such hashes. No generator is made. Exceptions, said in the code: a point of a drawn vessel is named by its place in nanometres; units' kept parts still hash floating-point places (crossing order, nerve-fibre bed) and draw kinds and traits from generators seeded per stream.
- **Reach**: hard core three passes of at most 0.3 mm (in a dense bed about 0.1 mm); a vertex at most 0.5 mm; rounding 0.12 mm; stems 0.42 mm from a venule's tip, their field 0.32 mm more. Built on field + margin 0.6 + 0.3, saved on field + margin.
- **Same place, same bed**: the 3 mm field of eye 6001 in its 6 mm field: all 132,426 pieces of the field proper are there with the same ends (1 nm, depth too), lumen and labels, and nothing is added (`work/m/same_place.json`). One fix was needed: where an arterial and a venous twig of the node table lie on one line, one seam point per place (the venous).
- **Trees unchanged**: drawn vessels are units' pieces of the node table.
- **No blind ends, no islands**: 0 blind ends inside eight fields; parts without a way are removed (700 to 2,100 links per field: the rim of the built box, patches enclosed by arteries).
- **Cost**: section 7.

## 5. Parameters (`beds.FITTED`, `pattern.PATTERN`)

| name | value | from |
|---|---|---|
| length svp / icp / dcp | 42.5 / 23.2 / 25.7 mm/mm2 asked | calibrated on Chan 2012 at 2 mm nasal, 8 eyes |
| aspect svp / icp / dcp | 2.2 / 1.6 / 1.8 | tracings (elongation 1.94 matched); OCTAGON deep pictures; An 2020 |
| aspect_edge; edge_weight; edge_reach | 2.0, 1.8, 1.6; 0.4; 50 to 250 um | tracings (direction round the zone) |
| axis_waves | 0.5 to 1.2 mm | tracings (alignment 0.26); by eye |
| patch sd svp / icp / dcp; waves | 0.18 / 0.15 / 0.30; 0.25 to 0.7 mm | picture statistics; by eye |
| cell_gap; candidates; passes | 0.5 widths; 3; 3 | synthetic foams against tracings (loop-area spread) |
| cell_length_spread | 0.4 to 1.6 | by eye |
| cell_lattice, jitter, foam_radius | 23 um, 0.45, 2.6 | growth |
| ring_inset; ring_side; gap | 18 um; 45 to 100 um; 12 um | measured zone area and Tam 2010 band; by eye |
| vein_wall; flank | 4 um; 12 um | numerical |
| free zone, kept_from | units' taper; 15 um | units; specification section 4 |
| join artery twig / artery / vein | 1 / 0 / 1 | assumed |
| stem arms; branches; widen | 2 of 80 to 160 um; 1 of 60 to 120 um; 12 % over 60 um | by eye against OCTAGON (round 7) |
| stem_reach; stem_aspect; swirl; density | 150 to 320 um; 4; 10 to 35 degrees; 1.25 and 0.85 | An 2020 Figure 5 C; by eye |
| place_reach | 80 um (160 um where places are kept apart) | assumed |
| relax_rounds; warp; waviness; wavelengths | 8; 5 um; 0.8 / 2.2 / 1.0; 60 to 200 um | tracings (tortuosity 1.08); An 2020 (curly intermediate bed) |
| lumen_sd | 0.13 | target SD 0.9 um |

**Data that shaped the pattern.** Giarratano: regions 1 to 30 only, from the first measurement on (the list is written out in `work/measure_giarratano.py`; no glob); nothing was set on 31 to 55 and nothing had to be set again. From them: superficial aspect, edge rule, axis waves, cell gap, warp. OCTAGON (in no test): aspects of beds 2 and 3, patch noise, stems. Chan 2012: lengths. An 2020: deep aspect and reach. ROSE, OCTA-500: not opened.

## 6. Against the specification

- 3.1 (pattern): honeycomb between hard-core points replaced by the foam between line-shaped islands; the contract (fields in, bounded reach, no flow) is kept, and `always` centres are generalised to seams. Why: section 1.
- 3.2 step 3 (capillary-free zone): same idea (empty cells on the vessel), but every drawn vessel in the sheet is a seam, and capillaries enter twigs and veins as ties. Why: raters named capillaries lying over trunks.
- 3.2 step 4 and 2.4 (ring): one row of cells on units' outline instead of two rows on a smoothed outline; the ring is a polygon. A vessel in the way is an empty cell that joins the zone, so the outline need not be moved.
- 3.2 step 7 (cross vessels by a score): not taken; no vessel is removed.
- D12 (deep bed): stems are laid as seams and the islands point at them, instead of marking ways of a honeycomb.
- Sections 4 and 5 (cut by flow, lattice of places, flow): not touched; units' units are used.

## 7. Numbers

All rows and definitions: `measured.json`, `work/table.md`. Capillary: not drawn, lumen under 10 um. Tracing: the superficial slab drawn as a tracer draws (binary, 9.9 um, lines of 15 um or more), four windows of 0.9 mm per eye. Picture: through the instrument copy, binarised by Otsu. Loss: `see.crude_loss`, runs of 55 um of capillary dropped by a hash, thin ones first (share of capillary length). Fitted: 8 eyes; units: round 1's prototype on eye 6001 (`work/units_ref`).

| quantity | real or target | fitted | units | verdict |
|---|---|---|---|---|
| capillary length at 2 mm nasal, beds 1 / 2 / 3 (mm/mm2) | 26.9 / 23.6 / 21.7 | 26.8 ± 4.7 / 23.8 ± 2.1 / 23.9 ± 3.7 | 23.3 / 23.8 / 22.1 | meets (calibrated; deep +10 %) |
| capillary lumen, mean; SD (um) | 6.5; 0.9 | 6.91; 1.04 | 6.1 to 6.4 | near |
| loop area, beds 1 / 2 / 3, eye 6001 (um2) | 3,954 / 5,424 / 6,867 | 1,505 / 5,932 / 3,627 | 3,258 / 6,069 / 6,573 | misses / meets / misses |
| junctions of four or more, beds 1 / 2 / 3 | at most 0.10 | 0.05 / 0.01 / 0.05 | 0.16 / 0.10 / 0.11 | meets |
| length over chord | at least 1.10 | 1.09 / 1.12 / 1.11 | 1.33 / 1.14 / 1.16 | near |
| blind ends inside eight fields | 0 | 0 | 0 | meets |
| zone area as written (mm2) | 0.278 ± 0.101 | 0.290 ± 0.083 | 0.291 | meets |
| ring inside the planned outline, at most (um) | 0 | 22 ± 11 | 14 | misses (straight sides cut bumps) |
| superficial length, first 45 um outside the outline | 30.3 to 34.0 | 30.1 ± 2.2 | 23.5 | meets |
| beds 1 + 2, first 200 um over plateau | 0.78 ± 0.08 | 0.90 ± 0.11 | 0.77 | misses (too full) |
| beside arteries of 20 to 70 um: length within 20 um of the wall over that at 80 to 140 um | at most 0.10 | 0.01 | 0.11 | meets |
| collecting venules per mm2; lumen at the foot | 3 to 9; 19 um | 4.3 ± 0.7; 18.2 | 3.7 | meets |
| 3 mm field in the 6 mm field: same pieces | all | 100 % of 132,426, every bed | 99.96 % of places, 66 % of lumens (judge) | meets |
| 3 mm field: time, memory; 6 mm | seconds, under 2 GB | 4.2 to 9.1 s, 406 to 581 MB; 16 to 25 s, 945 MB | 1.5 s, 308 MB; 4.6 s | meets |
| TRACING skeleton (mm/mm2) | 29.6 | 35.5; loss 0.4: 30.2 | 29.4 | meets with the loss |
| TRACING loops per mm2 | 142 | 209; 135 | 163 | meets with the loss |
| TRACING loop area, mean; median (um2) | 2,608; 1,470 | 1,497; 784 (loss: 2,369; 980) | 1,882; 980 | near; misses |
| TRACING loop elongation, median | 1.94 | 1.94; 1.88 | 1.98 | meets |
| TRACING neighbours share a direction | 0.26 | 0.32; 0.21 | 0.27 | near |
| TRACING direction round the zone, four bands | -0.18 / -0.23 / -0.12 / -0.08 | -0.24 / -0.06 / -0.13 / -0.13 | -0.15 / +0.13 / -0.12 / -0.01 | near |
| TRACING density between 300 um windows, SD over mean | 0.16 | 0.23 | 0.14 | misses (patchier) |
| DEEP PICTURE dark ground in closed loops | 0.14 | 0.93; loss 0.6: 0.22 | loss 0.6: 0.05 | only with the loss |
| DEEP PICTURE skeleton in pieces with a free end | 0.44 | 0.08; 0.41 | 0.47 | only with the loss |
| DEEP PICTURE direction order, 150 um windows | 0.27 | 0.17; 0.21 | 0.27 | misses |
| DEEP PICTURE density between windows, SD over mean | 0.53 | 0.34; 0.41 | 0.50 | misses |

Three things the numbers say that pictures do not. (1) On tracings at 10 um, with two beds and the trees over each other, elongation, alignment, angles and tortuosity come out alike for this foam and for units' forest: they do not discriminate, and a design must not be chosen on them. (2) One crude loss (0.4 superficial, 0.6 deep) brings skeleton, loop count and openness to the real values: the gap between a closed bed and an open picture is the instrument's. (3) The superficial loops are 2.6 times too small against Chan because the bed is calibrated to Chan's length although drawn vessels take a quarter of the ground (6.6 mm/mm2 at 2 mm nasal); length and loop area cannot both be met on these trees.

## 8. What a rater would still name, plainly

1. **Deep slab: a net** of closed cells of one line width. The fans show in the line drawing (`sheets/beds_6001_detail.png`), not in the picture: the intermediate bed lies over them and a blind loss does not favour the capillaries that converge. Stems are short bright Y shapes.
2. **The hollow of the deep slab** has two crisp polygonal rims (the borders of beds 2 and 3) where a real one is soft.
3. **Superficial slab**: the engine's many straight spokes and few calibres (not this round's); a bright closed net; patches of very fine mesh where patch noise and long islands meet; an unbroken capillary along both sides of every artery of 15 um or more (the border of the free zone); the ring a thin clean polygon.
4. **Long straight capillaries of the nerve-fibre bed** (units', unchanged, 22 % over target on these eyes) cross the nasal half of the superficial slab without joining.
5. **Lines**: smooth unbroken tubes (the instrument).

Other weaknesses: no flow, so what a device would show rests on a stated loss; how many capillaries enter a twig or a vein was not measured against pathway counts; near a venule the intermediate bed loses its direction (side effect of a switched-off rule); "parts without a way" are judged on the built box, not by a rule of bounded reach; a field costs four times units' time.
