# Running log: round 2, design "sprouts"

Kept while the work runs, newest entry last (3 December 2026). Correction, 07:50: the times in the headings up
to "Same tissue in two fields" were set from memory and run ahead of the machine's clock; by the file times of
the pictures those entries cover 04:43 to 05:50. From "05:55" on the headings are the clock (`date`).
Folder: `round2/sprouts/` (`proto/` the prototype, `work/` scripts and pictures of the way,
`sheets/`, `networks/`). H marks a hypothesis, -> what came of it.

## 04:43 Start

Read: the task; the specification (sections 0, 2, 3, 6, 7, 10); `units/design.md` and its
`proto/` (field.py, beds.py, assemble.py, plan.py, tissue.py); `growth/design.md`; the panel
(`panel.md`), the engineering judge on units, the note on loops and junctions; the README of the
instrument prototype and the judging instrument's `render_lib.py` and `measures.py`.

Copied `units/proto/*.py` to `proto/`. Eyes 6001 to 6008 are grown with the pinned engine and
cached in `cache/` (as units' `grow.py` does).

## 04:50 First look at real slabs (`work/look_real.py`, `work/look_giar.py`)

OCTAGON 3 mm (Topcon), four superficial and four deep slabs at 3x, two crops at 6x; twelve
Giarratano regions with their tracings at 5x. What I see, and what a pattern has to give:

Superficial slab
- Capillaries are not a honeycomb. Locally they are *combed*: several run side by side for 100
  to 300 um, 25 to 50 um apart, and are tied by short cross pieces. The meshes are long (two to
  four times as long as wide), of very unequal size, and meet in T junctions.
- The comb has a direction: across the gap from an arteriole to the venule beside it, and
  towards the fovea in the last 300 to 500 um before the zone.
- Round the zone there are one to three arcs that run *along* the edge, tied by radial pieces;
  the innermost arc is the ring. It is a polygon of arcs, not a smooth curve.
- A dark margin on both sides of every arteriole; capillaries run along its edge.
- The real slab of a Topcon or Zeiss device holds the superficial *and* the intermediate bed
  (its lower boundary is 15.6 um below the IPL/INL border): about 50 mm/mm2 in projection.
  The panel's simulated superficial tiles held beds 0 and 1 only: "bed missing or thin" is in
  part this.

Deep slab (Topcon: 15.6 to 70 um below IPL/INL, so the deep bed alone)
- Built of lobules 300 to 500 um across. In each, capillaries run towards a centre: six to ten
  of them reach it, curved, 100 to 250 um long, and they take side branches at acute angles on
  the way in (a feather, not a star).
- Between the fans the meshes are small and many-sided; inside a fan they are long along the
  fan. Density is visibly uneven between lobules.
- The zone is a soft hollow: capillaries end at different distances from the centre.

H1: all of this is what one gets from sprouts that (a) start at tissue-fixed places with a
direction taken from a field (artery to vein, towards the fovea, towards the collecting
venule), (b) keep their heading with a wobble, (c) fuse with the first vessel that comes into
the reach of their filopodia, and (d) are stopped and turned by what they may not enter (the
zone, the capillary-free margin of an arteriole). Parallel sprouts make the comb, converging
sprouts merge into the stems of a fan, sprouts turned at the zone make the arcs of the ring.

## 05:10 How a growth process can have bounded reach (decision)

Considered: (1) tiles with fixed borders and ports (seams where vessels cross a border at
right angles and none runs along it: rejected); (2) a first network made by a strictly local
rule whose meshes are the tiles of a second, free growth (reach small, but the first network is
a honeycomb again at a coarser scale: rejected); (3) synchronous growth in a fixed number of
rounds from seeds on a tissue-fixed lattice, every decision a hash of whole-number names
(lattice cell, arm number, branch number), every tip reading only what lies within the reach
of its filopodia. In (3) information travels at most (step + filopodia reach) per round, so
after N rounds a place depends on at most N x (step + reach) of tissue around it: a strict
bound, like a light cone. Chosen: (3). The field is built with a halo of that width (plus the
reach of the pruning rules) and the result is compared piece by piece between the 3 mm and the
6 mm field.

## 05:40 to 07:30 The engine, and the first field (rounds of looking 1 and 2)

Written: `proto/hashing.py` (splitmix64 on whole-number names; smooth noise from hashed plane
waves), `proto/sprout.py` (seeds on a jittered lattice with a one-pass hard core; synchronous
growth; graph tools: crossings, vessels between junctions, meshes of the plane, regression),
`proto/bedgrow.py` (one bed of a field), and `field.py` changed so that the three beds are
grown instead of made by `beds.forest` (units' places, arms, collecting venules and ties are
kept as the things sprouts leave from and fuse with).

Synthetic tests (`work/synth1.py`: a box with one axis, a round zone, a barred strip; and a box
with five centres that the axis points to):
- H1 holds in kind: the comb field gives long unequal meshes with T junctions and a ring of arcs
  round the zone; the centre field gives fans with stems and ribs. 0.03 s per mm2.
- Voids: where sprouts miss each other large holes stay. -> second wave: after round 12 every
  lattice site that is farther than `far` from all vessels (distance transform of the occupancy
  lattice) and has the highest rank among such sites within `far` sends out two sprouts.
- Slivers and stubs in the drawings were meshes of 20 to 80 um2: a sprout that fused with its
  own branch, or two pieces crossing. -> a parent ignores its newborn branch for three steps;
  crossings get a node; of a mesh under 600 um2 the longest side regresses.

First field of eye 6001 (3 mm, fovea):
- Look 1 (`work/look/beds_6001_r0.png`): lines like crumpled wire. Cause found: the axis that is
  "the tissue's own" was pi times a noise, which turns by 30 degrees per step. -> the two parts
  of the doubled angle are two smooth noises (an orientation field with defects, like a
  fingerprint).
- A bug: a tip that sidestepped a barred place was then ended as if it had entered it (the
  depth of the first try was kept). 14 % of the superficial sprouts died of it. Fixed.
- Look 2: the superficial ring had bays and hooks; its label covered half the field. Causes:
  (a) the mesh is open along every drawn vessel, so "the mesh that holds the fovea" runs up the
  capillary-free zones; (b) the radial axis pulled tips that ran along the rim away from it;
  (c) twigs that reach the rim interrupted the ring. -> (a) the ring is, along each of 720 rays
  from the fovea, the first vessel within 80 um of the outline; (b) within 15 to 55 um of an
  inner edge the axis runs along the edge, outside that towards the fovea; (c) the nodes of a
  terminal twig near the rim can be fused with.
- Crossings without a junction: 4 to 10 % of junctions at first. Found by classifying them
  (`work/dbg_cross.py`): (1) a new sprout ignored everything within 30 um of its birth; (2) a
  tip that had turned towards a vessel 17 um ahead landed in the same lattice cell, its own node
  replaced the other in the cell, and it walked on. -> (1) a sprout ignores only its birth node
  and, for three steps, its parent and siblings; (2) whatever the filopodia reach is fused with
  at once (the filopodium becomes the vessel); (3) a fusion that would run through a barred place
  tries the next nearest vessel; (4) a sprout may fuse with its own course where that is older
  than six steps. Left: 0.3 to 1 % of junctions; each becomes a node, and a node of four
  vessels is split into two of three (`split_junctions`).

Through the instrument copy (`work/renderlib.py`, slabs by the device's depth rule on the layer
file; `work/look/inst_r3_*.png`): for the first time the simulated slabs are of the kind of the
real ones: a superficial slab with a full, irregular bed, capillaries running to the fovea, a
ring; a deep slab of lobules with stems and fans. Named for the next rounds: lines too clean
and even; deep border too sharp; superficial bed too dense in the Triton slab.

## 07:30 Slabs: what is in a real "superficial" and a real "deep" slab?

By the Triton rule (Li 2018: the boundary is 15.6 um below the IPL/INL border) units' layer
model puts the whole intermediate bed into the superficial slab and leaves the deep bed alone
in the deep slab. Rendered so, the simulated superficial slab is fuller than real ones and hides
the capillary-free zones (the intermediate bed has none), and the deep slab is sparser than
real ones. Cut by label (beds 0 + 1; beds 2 + 3, as the panel of round 1 was cut) the
superficial slab shows the free zones as real ones do, and the deep slab is as dense as real
ones but two patterns lie over each other. The truth is probably between (a real intermediate
bed lies in and under the IPL/INL border and the devices' boundaries wander by 5 to 10 um).
Both cuts are drawn on the look sheets. Not mine to decide (question 4 of the specification).

## 07:50 Density does not follow the number of seeds (hypothesis and measurement)

H2: length per area goes with the root of the seeds per area. -> No. Seeds x 2.25 gave length
x 1.18: with fewer seeds each sprout runs farther and branches more ("branch where there is
room"), and the second wave fills what is left. Length is set by the rules of crowding.
-> the room that a branch asks for and the distance of the second wave are tied to the wanted
length of the place, like the seeds. Then length follows the wanted length by a power of 0.55
(18, 24, 30 mm/mm2 asked: 0.85, 1, 1.13 of the middle value, alike in all three beds), because
step and reach of the filopodia do not scale. -> growth is driven for the wanted length raised
by 1 / 0.55 (`response`), times a calibrated factor per bed (`drive`).

## 08:20 Same tissue in two fields (eye 6001, 3 mm in 6 mm; `proto/same_tissue.py`)

First run: beds 1 to 4 identical piece for piece; 1,064 of 19,990 pieces of the nerve fibre
layer bed (units' code, kept) differed, and 68 pieces had another lumen.
- The nerve fibre layer capillaries join "the first" node of the superficial bed in reach, in
  the order of a search tree; with my dense nodes that order decides. -> the nodes in reach are
  ordered by distance and place.
- 34 capillaries lay exactly on a twig: a sprout born at a place of a twig fused with the next
  place of the same twig. -> a sprout takes one step before it can fuse.
- 34 venules of the intermediate bed differed by 0.3 % in lumen up to 0.2 mm inside the saved
  edge: "what a vessel gathers" counted places 1 mm away at the edge of the built box.
  -> only places within 0.45 mm along the vessels are counted.
Result: 151,098 of 151,098 pieces of the 3 mm field (with its margin) have the same two ends to
1 nm, the same lumen, kind, bed and role in the 6 mm field, and the 6 mm field has no piece
there that the 3 mm field lacks.
How far a missing halo reaches (`work/reach_test.py`, same comparison with a smaller halo):
halo 0: 7,105 pieces differ, up to 0.86 mm inside the saved edge; halo 0.3 mm: 670, up to 0.45
mm; halo 0.6 mm: 28, all of the nerve fibre layer bed (none of the grown beds), and 55 lumens;
halo 1.0 mm (the default): none.

## 05:55 Calibration on eight eyes; the deep bed answers the eye's density differently

`work/calib8.py` (the judge's `m1` in its 1 mm window at 2 mm nasal). H3: one response (0.55) serves all
beds. -> No: the deep bed followed the density trait of an eye too strongly (SD between eyes twice that of
the others), because most of it is made by the second wave, whose distance scales directly with the wanted
length. -> `response` 0.78 for the deep bed. Lumens were 5 % under the eye's lumen: the number of a vessel
was the least hash of its pieces (biased low) -> the least hash names the vessel and is mixed again.

## 06:00 Measuring drawings against the hand tracings (`work/trace_measure.py`)

One code for the 55 traced regions of Giarratano (39 without, 16 with a part of the zone) and for drawings of
my superficial bed with a pen of the traced stroke width (16 um): skeleton length, meshes (area, length over
width), vessels between junctions (length, length over chord), free ends, junctions, alignment in 300 um
blocks, variation of density over blocks, direction against the radius near the zone.
First result: direction, mesh shape, vessel length between junctions agreed; my bed had more and smaller
meshes, hardly a free end (0.07 against 1.44 per mm), and ran towards the fovea near the zone (cos^2 0.55)
where the traced vessels run round it (0.30).
H4: free ends of a tracing are capillaries that leave the plane. -> sprouts whose (hashed) life is over
leave their plane where the bed below stands and go on in it as one-armed sprouts, tied by a capillary
between the beds ("dives"). With lives of 4 to 12 steps: 0.5 free ends per mm, but see 06:20.
H5: the rim of the zone needs a wider band in which the axis runs along the edge. -> band 120 to 180 um, then
200 to 300 um: cos^2 0.30 as traced, but see 06:35 (the onion).

## 06:10 The ring was leaky (judge's `m24`, `work/fovea_cmp.py`)

Eye 6001: the zone of the graph was 1.6 times the declared outline; the superficial bed alone closed no ring;
36 % of the innermost ring was intermediate bed. Cause: two tips that arrive side by side and turn away from
each other leave a bay as deep as the next cross tie.
- Tried: sprouts set on the edge line every 70 um, running both ways until they meet. Zone 1.05 of the
  outline, but the ring was one even loop drawn on the outline (`work/look/zoom_6001_cur.png`): dropped.
- Kept: a rule for tips. A tip that arrives at the inner edge of its bed (30 % into the margin, at more than
  20 degrees) sends a branch the other way along the edge; and a place on the edge that is still 45 um from
  every vessel after the first wave sends a sprout each way (the rule of the second wave, on the edge).
  The ring is then a polygon whose corners are the vessels that come in (`zoom_6001_r7.png`): zone 1.05 of
  the outline, largest circles 555 / 634 / 713 um, 99 % of the ring superficial.

## 06:15 Note from the coordinator (05:55) read

Real pictures do not show a closed mesh; tracings are tracings of pictures; the instrument copy draws every
capillary. Consequences here: (1) H4 was aimed at the wrong thing: the free ends and large meshes of a
tracing are losses of the picture, not anatomy. Dives stay as what they are in development (the lower beds
are fed by sprouts from above) but few: lives of 12 to 30 steps. (2) Comparisons with pictures and tracings
are made on loss-robust quantities, or after a stated crude loss (`work/renderlib.crude_loss`; it is not part
of the generator).

## 06:20 How closed the mesh is (target A4, at least 0.85)

Two eyes, judge's code: without any dive 0.75 / 0.87 / 0.87 (superficial / intermediate / deep); lives 4 to
12: 0.53 / 0.75 / 0.73; lives 12 to 30: 0.74 / 0.82 / 0.88. The superficial bed does not get above 0.75 with
or without dives: its meshes open on the drawn vessels that carry another label, as in units (0.74).
-> lives 12 to 30 in both upper beds, and units' capillaries between beds at hashed places are kept beside
the dives. Drives calibrated again on eight eyes.

## 06:35 Through the instrument with the crude loss: an onion round the fovea (round of looking 8)

`work/sheet_eye.py`, `work/crop_look.py`: every capillary, after the loss of one half, real scan, cut by
label. Seen: (1) three concentric rings round the zone in the superficial slab of the device (which holds
the intermediate bed): each bed had closed its own ring. The raters of round 1 named exactly this. Real scans
show one ring. -> the deeper beds make no ring: a tip that arrives at their inner edge joins a vessel of the
bed above within 50 um (a capillary between beds); the band of the superficial bed in which the axis runs
along the edge is narrowed to 100 to 220 um and its pull varies along the edge with a noise of the tissue.
Cost: cos^2 near the zone is 0.41 again (traced 0.30). (2) Between the trees the bed read as a tangle of
short wavy pieces where real scans show long smooth rows.
H6: too many seeds: 940 sprouts per mm2 run 29 um each before they fuse. -> half the seeds, smoother
wobble (4 degrees, knots six steps apart), fusion cone 55 instead of 75 degrees, alignment 0.35:
rows of capillaries between an arteriole and a venule, tied by short pieces (`work/look/exp_svp_b.png`).
Deep bed likewise (wobble 6, cone 55) with a stronger pull to its collecting venule (2.5): fans with
side branches at acute angles (`exp_dcp_a.png`).

## 06:50 Fourteen pieces with two lumens (same-tissue test after these changes)

Not a dependence on the field: (1) two rules had tied the same two nodes of two beds (a rising tip and a
hashed bridge) -> one vessel per pair of nodes (`Net.finish`); (2) two tips that left one node and turned
to the same vessel had made the same step, two nodes at one place -> merged before the graph is cleaned.
After that, and after every later change: every piece of the 3 mm field identical in the 6 mm field.
Reach of a missing halo with these parameters: halo 0: 7,658 pieces differ up to 0.57 mm inside the saved
edge; 0.3 mm: 662, up to 0.23 mm; 0.6 mm: 8 (nerve fibre layer bed) and 60 lumens; 1.0 and 1.3 mm: none.

## 07:10 Deep slabs as pictures (`work/deep_pictures.py`), and the last corrections

Six measures that a loss changes little, on 36 real deep slabs (OCTAGON, Triton 3 mm) and on my eight eyes
through the instrument copy. Agree: variation over 300 um blocks, wavelength of the lobules, bright nodes.
Differ: real lines run round the fovea rather than towards it (cos^2 0.41); mine ran towards it (0.53),
because I had given the deeper beds a pull to the fovea near their inner edge. -> that pull now runs round
the fovea (weights 0.3 and 0.6); 0.48 now, still short of 0.41. Lines are also locally more parallel than
real ones (0.34 against 0.28 in 150 um blocks).
Fovea, eight eyes (`work/part_fovea.py`): ring 9 um outside the outline and beds rising too fast ->
`ring_shift` 0.6, `rise_power` 0.75: zone 1.04 +- 0.06 of the outline, B1 35.6, B2 0.76. Left: the
intermediate bed begins too far out (680 um against 522; units 607 on eye 6001), the ring 400 to 800 um
is too dense (52.9 against 46) and the ring 300 to 400 um too thin (26 against 35).
Collecting venules: 11 to 15 um along the deep bed (units' constants) against a target of about 19 ->
they begin with 0.8 of the lumen of their ascent, which is 2.9 capillary lumens (18.8 um on 6.5 um).

## 07:50 Frozen. What was run on the frozen generator

Networks (`proto/make_networks.py`), checks (`proto/check_network.py`: no blind end, no island, 6 to 8 % of
junctions with four vessels), same tissue (155,542 of 155,542), beds at 2 mm nasal on eight eyes, fovea on
eight eyes, drawings against tracings, deep pictures, the same measures on a network of round 1's units for
eye 6001, sheets. Numbers: `measured.json`.
Not done: a removal of 225 MB of intermediate networks (`work/nets`) and of eleven unused files copied from
units into `proto/` was refused by the safety check of the shell; they are still there (README lists them).

## 07:55 Two more notes from the coordinator (07:30, 07:40), found when listing the folder

07:30 (information): for OCTAGON the slabs are to be cut by bed label (beds 0 + 1; beds 2 + 3), not by the
published depth rule, and motion lines are to be left out of pictures on which patterns are compared.
-> the four eye sheets were drawn again (label cut first, the published rule beside it, strength "motion"
0); the deep picture measures are reported for beds 2 + 3. In that cut my deep slab is less aligned than
real (0.23 against 0.28 in 150 um blocks) and has fewer bright centres (26 against 39 per mm2): two beds
blur each other. With the deep bed alone it was the other way round (0.34; 34). The nearer instrument chain
of that note was not tried.
07:40 (changes what may be fitted on): Giarratano regions 31 to 55 are the test part of the project.
My tracing measures had run on all 55 since 06:00, and the first look (04:44) had shown six test regions
(33, 38, 44, 50, 53, 55, in the picture `work/look/giar_b.png` of that time). Done:
- `work/trace_measure.traced_masks` opens regions 1 to 30 by number and nothing else; `work/trace_real.json`
  and every tracing number in `measured.json` and `design.md` are of the development part (22 regions
  without, 8 with a part of the zone). `work/look_giar.py` now shows development regions only, and
  `giar_a.png`, `giar_b.png` and `trace_cur.png` in `work/look` were drawn again from them (08:06), so no
  picture of a test region and no table that includes one is left in this folder. The all-region medians
  quoted in the entries above (free ends 1.44 per mm, cos^2 0.30, stroke 16.3 um) stay as the record of
  what was first set on them.
- Numbers that were set with all-region tracing numbers in view: (1) lives of sprouts, 4 to 12 steps for
  the traced free ends; already set again to 12 to 30 from target A4 and the note of 05:55. (2) the band
  along the zone edge, 200 to 300 um for the traced cos^2 of 0.295; already set again to 100 to 220 um on
  OCTAGON pictures. (3) the pull of the superficial bed to the fovea, lowered from 1.5 to 0.8 at 07:15 for
  the same 0.295. Measured again on the development part: 0.304 (0.281 to 0.374). It asks for the same
  direction and the generator (0.41) stays above it, so the number was not moved. (4) the pen of the
  comparison drawings, 1.35 pixels for a traced stroke of 16.3 um; development part 16.4 um: unchanged
  (a setting of the measurement, not of the generator).
- Verdicts against tracings are now by rule (inside the quartiles: meets; within one more width: near).
ROSE and OCTA-500 were never opened in this round.

## 08:05 Final state

`design.md` (2,999 words by `wc`), `measured.json` (47 rows and all parts), `networks/` (nine networks, the
checks, the same-tissue comparison), `sheets/` (four eyes beside real scans, each bed as lines, the rounds
of looking), `proto/` with README.
