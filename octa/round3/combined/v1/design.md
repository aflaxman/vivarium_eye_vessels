# Round 3, prototype "combined": the pattern of the capillary beds

3 December 2026. Prototype `proto/`, log `log.md`, numbers `measured.json` (the requirements A to C by the
judge's code), networks `networks/`, sheets `sheets/`. Two builders made it: the first from 12:41 to the
restart at 13:17 (its work is the log's entries of 12:41 and 13:04 and the code as it stood), the second
from 13:22. No composite score is made anywhere; every number stands by itself beside its target.

Start: the round 2 design **sprouts**, as asked. No decisive reason to start elsewhere was found: it is the
one design whose rules hold, and its two large faults (vessels that no blood can pass, a superficial bed in
compartments) come from barriers, not from how a bed grows.

Unchanged from round 1's "units", as in every round 2 design: the node table of an eye, the cut of section 4
of the specification, the depth of drawn vessels and their crossings, the layer model, the declared outline
of the avascular zone, the units (the places where the beds meet the trees), the bed of the nerve fibre
layer, the exchange format with the layer file.

## 1. What is taken from where

| What | From | How it is here |
|---|---|---|
| Growth of a bed by tips with local rules; seeds on a lattice fixed in the tissue; hashes of whole numbers; the halo | sprouts | unchanged (`sprout.py`, `bedgrow.py`, `hashing.py`), with one new end of a tip (the seam) |
| The seam beside arteries, and beside arteries only | fitted (its empty lane) and the specification (3.2 step 3, 3.3: `sleeve`, no sleeve for pathway vessels and veins, none near the ring, ragged along the vessel) | a sleeve of radius + clearance about kept arteries; a tip that would enter it ends at once; veins and thin twigs keep nothing away |
| A bed that is whole across the other drawn vessels | the specification (3.2 step 10, dips; the rig's H5) | the superficial sheet is lowered under every drawn vessel it meets without a place (wall + widest capillary + 2 um); it does not pass under an artery's sleeve: the bed is open along a kept artery, as the specification says of its own rule |
| The terminal ring as one closed chain on the declared outline | the specification (2.4, D6; the rig) and units | laid, not grown: a chain 1.5 um outside the outline, a function of the eye |
| Places of twig tips with nothing at them tied to a bed | the specification (5.2, item 6) | `wire.tie_bare_tips`: to the nearest standing node within 80 um |
| Every vessel on a way from a drawn artery to a drawn vein | the judge's fault 1 of sprouts; fitted (which removes them) | `wire.prune_dead` on the built graph, with a check against a smaller box in every build |
| The third dimension of the intermediate bed | the note for the synthesis (`design/judging/READ_FIRST_note_for_synthesis.md`) | two planes at least 13 um apart, each with half the length, joined by steep capillaries where one passes under the other |
| A deep bed that converges on its collecting venules, with an order that holds far out | lobules (stems with ribs), by a rule without an order | the heading of a deep tip is half to the nearest point of the venule and half to its foot; three short venules at the foot |
| Vessels that run on, rows | lobules (long capillaries); the coordinator's note of 13:45 | in what is delivered only a narrower cone of the filopodia (45 degrees; sprouts 55). A **variant with longer strands** (cone 30 degrees, a stronger turn to the axis, few branches, no third sprout) was built, tested and measured in full and then set aside, because it costs the superficial bed its wholeness (B1); it is kept under `variant_longer_strands/` and stands beside the delivered prototype in every table of section 6 |
| Ways of bounded length | new (a fault found by the rule tests of this round; sprouts as delivered has it too) | a way to a draining or feeding place longer than 0.30 mm is none |
| One function for drawn pieces | the coordinator's note of 13:11 | `field.drawn_pieces`, the identity |

Not taken: the specification's honeycomb (3.1, 3.2), its plan of places, pathways and ties (5.1, 5.2) beyond
the tie of bare tips, its lumens (5.3) and its flow rules; lobules' strands laid in order; fitted's foam. The
rig's code is not used.

## 2. The algorithm, step by step

One field is built on field + margin (0.4 mm, saved) + halo (1.0 mm, built and not saved).

**0. Drawn pieces.** Every segment of the node table inside the box passes through `field.drawn_pieces`
(the identity) and is cut into pieces of at most 12 um; depth and crossings as in units.

**1. Superficial bed** (`field.py`, `bedgrow.grow_bed`, `sprout.grow`).
1. *What keeps the bed away.* The disc; the zone from its declared outline on (a hard edge: margin 4 um,
   depth 1 on the outline); the **sleeve** of an artery: radius + clearance, where clearance = the trait
   `free_zone_um` of the eye times (1 + 0.3 x a noise of the tissue with waves of 0.1 and 0.3 mm). The sleeve
   is scaled by a share: 0 for a kept artery up to 12 um of lumen and 1 from 20 um; 0 for a twig (the last
   unbranched stretch of a tree, a pathway vessel) up to 15 um and 1 from 20 um; 0 nearer than 50 um to the
   ring and 1 from 150 um. A sleeve that reaches less than 2 um beyond the wall is none. Veins have none.
2. *Depth.* The sheet of units; where a drawn vessel lies within 4 to 20 um of the place (wall to place) the
   sheet is lowered to the vessel's depth + its radius + 0.75 lumen + 2 um.
3. *Places.* Units' places on twigs send sprouts; twigs under 15 um take capillaries anywhere along their
   last 0.3 mm; no place on a drawn node inside a sleeve.
4. *The ring.* A closed chain of nodes 10 um apart, 1.5 um outside the declared outline; six nodes share one
   lumen (log-normal, SD 0.10, hashed by the arc). A node of the chain sends a vessel outward with
   probability 10 / 70 (one per 70 um), within 35 degrees of the radius. The chain is a port: tips that
   arrive fuse with it. Nodes within 4 to 34 um of the outline take 0.15 to 1 of the waviness of the tissue.
5. *Axis.* From the nearest drawn artery to the nearest vein within 0.3 mm (weight 1.0); the tissue's own
   orientation (0.25); along the edge of the zone 20 to 160 um outside it (0.25, fading in from 20 to 80 um
   and out from 80 to 160 um); no pull to the fovea.
6. *Growth.* Sprouts' rounds (24 rounds, step 10 um, filopodia 24 um; turn to the axis 0.35 per step,
   branches after a mean of 14 steps, a third sprout across from one seed in ten), with a cone of the
   filopodia of 45 degrees (sprouts 55) and drive 1.30 (sprouts 1.62). **New end of a tip:** a tip whose step would enter a sleeve neither turns along it nor passes:
   it joins a vessel within the reach of its filopodia, whatever its heading, or ends, and what it leaves
   regresses to its last junction. So the border of the sleeve is made of the ends of loops and no capillary
   runs along it.
7. *What the bed loses*: as sprouts (crossings get a junction, blind ends regress, a mesh under 600 um2
   loses its longest side, a junction of four becomes two of three), but a part without a draining place is
   no longer taken out bed by bed (step 5 below decides on the whole graph).

**2. Intermediate bed, in two planes.** Plane 0 lies above and plane 1 below the depth units give the bed
(deep inner plexiform layer and superficial inner nuclear layer): depth +- (6.5 um + 8 um x a noise of its
own with waves of 0.04 to 0.12 mm), so the two are never nearer than 13 um and stay within the 29 um the
layer model allows the bed. Each plane is grown like sprouts' intermediate bed with half the wanted length,
its own names for every hash, drive 0.48, life 25 to 50 steps, wobble 12 degrees. A unit's arteriole or
venule meets the plane that a hash of the 1 um cell of its tip names; a sprout that leaves the superficial
bed arrives in the plane that the cell of its end names. A sprout of a plane that has met no vessel goes
down to the deep bed at 0.35 of the places (hash of the cell) and regresses at the others. Where a node of
the lower plane and a node of the upper are each other's nearest within 7 um in the plane, 0.6 of such
places (hash of the cell) hold a steep capillary between the two. Both planes keep 15 um outside the declared
outline of the zone. Capillaries of the two planes cross in projection without a junction (85 +- 22 times
per mm2 in the eight eyes); their centre lines are at least 13 um apart in depth, more than the two widest lumens of the bed
together (2 x 5.7 um).

**3. Deep bed.** As sprouts' (collecting venule as a fixed chain along units' course, tips that converge on
it, side branches at 40 to 70 degrees), with: heading = half the direction to the nearest point of the
collecting venule + half the direction to the foot of its ascent, turned by the venule's swirl (up to 30
degrees); three short venules of 85 um at the foot; hashed inlets 12 per mm2 for places farther than 0.09 mm
of way from a drain; wobble 12 degrees; fed by the sprouts that come down from either plane of the
intermediate bed; 15 um outside the declared outline of the zone.

**4. Ties between beds, lumens, kinds**: as sprouts (hashed bridges, ties of tips at inner edges to the bed
above within 50 um, one log-normal number per vessel and a ripple along it, a factor for what a vessel
gathers), with two changes. The **ways** along which a vessel gathers and by which its direction is written
are cut at 0.30 mm (`gather_reach`; sprouts counted 0.45 mm and searched without a limit): a way of at most
that length lies within that distance of its node, so it is fixed by the tissue there. And a vessel between
beds does not bow within 34 um of the declared outline.

**5. Wiring** (`wire.py`), after all beds stand.
1. `prune_dead`: every vessel that is not drawn and not of the nerve fibre bed goes if no blood can pass it:
   blind ends, repeatedly; then every vessel between junctions that is not in the biconnected part that
   holds the tie between a point joined to all arterial places and a point joined to all venous places
   (that is: it lies on no way without a repeated node from a drawn artery to a drawn vein).
2. `tie_bare_tips`: the tip of a drawn twig with no vessel at it is joined to the nearest node on which a
   vessel still stands, of the superficial bed within 80 um in the plane, else of the intermediate, else of
   the deep bed.

**6. Courses, tables**: as sprouts (Catmull-Rom pieces of at most 10 um, a swing, the waviness of the
tissue); only vessels between beds and of the nerve fibre bed bow.

## 3. The rules (requirements A), and where each stands

- **A2, randomness.** Every choice is a splitmix64 hash of whole-number names (lattice cell, arm, branch
  ordinal, step, 1 um cell of a place, node of the ring chain, plane); no generator with state is added
  (units' `layers.py`, `plan.py`, `tissue.py` keep theirs, seeded by eye and stream, as in every design);
  nothing is handled in an order that matters: the removal and the ties read sets, and of two candidates the
  nearer wins, then the smaller coordinates.
- **A1, A3, reach.** Growth reads 24 um and moves 10 um in each of 24 rounds; ways count 0.30 mm; the
  hand-overs are superficial -> two intermediate planes -> deep. Measured by building with less tissue
  round the field: see section 6.
- **A4 and requirement C3 in the coordinator's words.** `prune_dead` reads the whole built graph, so by
  itself it has no stated reach. What stands instead of a bound: (1) the same rule is run again in every
  build on the graph of a box 0.3 mm smaller on every side, and the pieces of what is saved that it then
  decides otherwise are counted and written into the description of the field
  (`growth.wiring.what_is_saved_decided_otherwise_with_a_box_smaller_by_mm`); (2) the judge's piece-by-piece
  comparison of fields with another centre, an odd centre and a smaller halo. Both are in section 6. The
  parts the rule takes out of what is saved are at most 0.2 to 0.4 mm across. The bed of the nerve fibre
  layer is exempt: with its capillaries of 0.45 mm and more among what may go, 19 to 102 of its pieces were
  decided otherwise in a box 0.3 to 0.6 mm smaller. **This is a demonstration on the fields built, not a
  bound**. A bound would be the same rule inside windows fixed in the tissue (a vessel stays if some window
  of a lattice of overlapping windows holds a way from an artery to a vein through it); it needs a halo wider
  by the window, about 1.6 to 1.8 mm, and a 3 mm field would then take more than the 20 s allowed. Not built.
- **C3.** No lumen, place or vessel depends on a flow solve: none is run in the build. `flow=True` writes
  flow, speed and pressure only (`regress_below` 0).

## 4. Parameters

Sources: **S** sprouts as delivered (its design.md, section 5, says where each came from); **U** units;
**T** a target of the specification; **J** set in this round on eyes 6001 to 6008 with the judge's code;
**G** set on Giarratano's tracings, regions 1 to 30, with `measure/ringdir.py`; **N** the coordinator's
note of 13:45 as direction; **D** a choice.

| Rule | Parameter (value) | Source |
|---|---|---|
| Sleeve | `sleeve_kept_um` (12, 20); `sleeve_twig_um` (15, 20); `sleeve_scale` 1.0 x trait `free_zone_um`; `sleeve_ragged` 0.3 over (0.1, 0.3) mm; `sleeve_from_ring` (0.05, 0.15) mm; `sleeve_least_um` 2; `sleeve_band` 2 um | T (I1 from 20 um, I3, I4; specification 3.3 for the ring and the raggedness); the scale J (eye 6001, judge's r2free: width by missing length 25 to 30 um) |
| Under drawn vessels | `under_gap_um` 2; `under_reach_um` (4, 20) | T (specification 3.2 step 10) |
| Ring | `ring_offset` 1.5 um; `ring_arc_nodes` 6; `ring_warp` 0.15 within `ring_warp_reach` (4, 34) um; `ring_spoke_every` 70 um; `ring_spoke_dev_deg` 35; `ring_band` 4 um, `ring_shift` 1.0 | T (D3: 3 um); spokes J (judge's table: 7.6 to 9.5 per mm in the round 2 designs) |
| Behind the ring | `axis_radial` svp 0.25; `axis_across` 0; `axis_rim_from` (20, 80) um; `axis_rim` (80, 160) um; `axis_rim_always` 0 | G (eye 6001 against the tracings; section 5) |
| Foveal slope | `foveal_rise` svp (0.30, 60), icp (0.5, 40), dcp (0.4, 40); `rise_power` 0.75 / 0.5 / 0.5; `icp_from_um` 12; `edge_band` icp 20, dcp 45 um; `zone_keep_deep` 15 um | J (eye 6001: beds 1 and 2 at 300 to 400 um; judge's fault 5 of sprouts); the last T (D3) after eye 6104 |
| Superficial growth | `drive` 1.30; `cone_deg` 45 (sprouts: 1.62, 55); `align` 0.35, `branch_mean` 14, `third` 0.10 as sprouts. The variant with longer strands: 1.10; 30; 0.6; 30; 0 | J (eye 6001: ring density; through vessels 153 -> 159 um with the cone); the variant J and N (two scans on eye 6001) |
| Intermediate planes | `icp_planes_um` (13, 8); `icp_plane_lengths` (0.04, 0.12) mm; `icp_link_reach` 7 um; `icp_link_share` 0.6; `icp_dive_share` 0.35; drive 0.48; life (25, 50); wobble 12 degrees | D (13 um: two widest lumens and a gap; 8 um: the 29 um of the layer model); drive J (2 mm nasal, eye 6001); wobble T (A7) |
| Deep bed | `axis_foot_lean` 0.5; `arms.dcp_foot` (3, 85 um); `deep_inlets` (12 per mm2, 0.09 mm); wobble 12 degrees | J (eye 6001, judge's r2deep; lobules has 3.0 vessels at a foot); wobble T (A7) |
| Ways | `gather_reach` 0.30 mm (sprouts 0.45, and no limit on the search) | J (reach measured with a halo of 0.6 mm, eye 6001) |
| Wiring | `tip_tie_reach` 80 um; `prune_check_shrink` (0.3 mm,); `drop_undrained` off | D |
| Everything else | sprouts' values (`beds.py`, first blocks; `sprout.GROW`) | S |

## 5. Numbers of the generator that were set on data

- On **Giarratano's tracings, regions 1 to 30** (31 to 55 were never opened; `measure/ringdir.py` names the
  thirty regions one by one; eight of them hold a zone: 1, 6, 13, 17, 22, 27, 28, 30): the weight of the pull
  along the edge of the zone (0.25), where it acts (20 to 160 um) and that there is no pull to the fovea.
  The one code gave, for tracings and for networks drawn like tracings, cos^2 of thin vessels to the direction
  away from the zone: tracings 0.255 +- 0.037 within 100 um and 0.323 +- 0.053 within 300 um.
- On **eyes 6001 to 6008 with the judge's code** (mostly eye 6001; the eyes 6101 to 6104, 6201 and 6202 were
  never tuned on): everything marked J above.
- On **no real picture**: no number of the generator. OCTAGON and AROMA were looked at and counted on
  (section 7); ROSE and OCTA-500 were not opened.
- Inherited with sprouts: its pen and loss for comparison drawings are not used here; its three numbers first
  set with test regions in view (lives of sprouts, band along the zone, pull to the fovea) are either
  replaced here (band, pull: from regions 1 to 30) or were set again by its designer from other sources
  (lives).

## 6. Where the prototype stands (all by the judge's code unless said; `measured.json` has every number, eye by eye)

Two full queues were run (`work/final.sh`: networks, rule tests, the judge's parts, flow). The first, at
13:57, was for the prototype with the longer strands in the superficial bed; it showed that bed in its
largest part at 0.900. The second, at 14:39, is for what is delivered: the superficial bed as it was before
that change. Both stand side by side below; the first is kept whole under `variant_longer_strands/`.

Networks: eyes 6001 to 6008 at 3 mm and 6001 at 6 mm (`networks/`); fields built for the tests and removed
after measuring: 4 mm about (0.5, 0) of fourteen eyes, 3 mm about (0.137, -0.291) of three, halos of 0.6
and 0.3 mm, the unseen eyes 6101 to 6104 (never tuned on) and 6201, 6202 (never built by anyone). The
judge's own table with a column for this prototype beside units, lobules, sprouts and fitted (its
`collect.py`, unchanged, on its stored measurements and on mine): `measured/judges_table_with_combined.md`.

**A. Rules** (the delivered prototype).

| | Result |
|---|---|
| A1 same tissue | **0 pieces, 0 lumens, 0 labels differ in 36 comparisons**, field proper and saved margin, the nerve fibre bed included: 3 mm against 4 mm about (0.5, 0) in fourteen eyes (6001 to 6008, 6101 to 6104, 6201, 6202), 3 mm in 6 mm (6001), the odd centre in the 6 mm field (6001) and in the 4 mm field (6101, 6201). **One reservation, said plainly:** the bed of the nerve fibre layer (round 1's, unchanged) passes here, but its reach is as long as the halo (A3), and in the variant with longer strands 8 of its pieces differed in the saved margin of eye 6103. It is not a function of the tissue with room to spare; a later field can show it. A bound on its search for twigs (tried at 14:24) did not mend that case; the likely cause, not verified, is that its capillaries of up to 1.3 mm join superficial vessels that the removal takes or leaves in the halo. The coordinator's note of 13:45 hands this bed to the refiner. |
| A2 randomness | Hashes of whole numbers only in what is new; the same bytes from processes with PYTHONHASHSEED 0, 4242 and 11 (eye 6001; the third is a build with the delivered prototype after the queue: byte for byte the delivered files, `rules/delivered_again_6001.txt`). |
| A3 reach | 1.0 mm is built beyond what is saved. With a halo of 0.6 mm (eyes 6001, 6101, 6201): field proper unchanged; in what is saved the pieces of the grown beds change in eye 6201 only (12 pieces of the smaller build without a partner, 53 of the default build, deep bed and between beds), and 7 to 15 lumens of the deep bed change, the farthest 0.17 mm (6201) and 0.20 mm (6001) inside the saved edge: **dependence at least 0.80 mm, 0.2 mm of room**. With 0.3 mm (6001): field proper unchanged; grown beds 0.55 mm. The nerve fibre bed: 14 pieces with a halo of 0.6 mm in eye 6101, up to 0.33 mm inside: 0.93 mm, no room to speak of. The strict bound of the growth rules is far above what is built, as in sprouts. |
| A4 both sides | In all fourteen eyes, field proper: **0 vessels on no way from an artery to a vein** (sprouts 36 per field), 0 blind ends, 0 islands, 0 parts joined to one side, 0 twig tips with nothing at them. The removal run again in a box 0.3 mm smaller decides 0 pieces of what is saved otherwise in all 29 fields built by the queue. It takes 2 to 4 % of the length that is not drawn out of the built box. A demonstration, not a bound (section 3). |
| A5 cost | 3 mm: 9.0 to 12.9 s (the delivered eight), 10.2 to 12.2 s (unseen eyes), 0.36 to 0.39 GB in a process of its own (0.61 GB in the one process that built all nine); 4 mm: 13.0 to 18.4 s; 6 mm: 25.7 s, 0.90 GB. (The first queue, under more load: 3 mm up to 17.7 s, 6 mm 35.1 s.) |

**B and C** (mean +- SD of eyes 6001 to 6008 unless said; three numbers are superficial / intermediate / deep).

| | Target or real | Delivered | Variant with longer strands |
|---|---|---|---|
| B1 superficial bed in its largest part | at least 0.95 | **0.956 +- 0.017** (0.921 to 0.988); unseen eyes 0.933 (0.883 to 0.977); intermediate 0.973, deep 0.992 | **0.900 +- 0.037** (0.844 to 0.970); unseen eyes 0.881 (0.766 to 0.945); intermediate 0.978, deep 0.992 |
| B2 same-bed crossings at one depth, per field | at most 10 | 4.4 +- 3.9 (most 13); planes of the intermediate bed cross en face 77 times per mm2 | 5.8 +- 4.6 (most 16); planes of the intermediate bed cross en face 85 times per mm2 |
| B3 arteries 20 to 30 um: within 20 um over plateau; width a side | at most 0.10; 25 to 45 um | 0.045 +- 0.029; 29.9 +- 3.6 um (n 8) | 0.044 +- 0.020; 30.2 +- 3.2 um (n 8) |
| B3 arteries 30 to 45 um | the same | 0.057 +- 0.000; 26.0 +- 0.0 um (n 1) | 0.066 +- 0.000; 28.9 +- 0.0 um (n 1) |
| B3 veins 20 to 30 um; 15 to 20 um; arteries under 12 um; 12 to 15 um; 15 to 20 um (within 20 um over plateau) | no zone (at least 0.5) | 1.03 ; 0.89 ; 0.83 ; 0.80 ; 0.49 | 1.17 ; 1.02 ; 0.90 ; 0.86 ; 0.55 |
| B4 length at 2 mm nasal (mm/mm2) | 26.9 / 23.6 / 21.7 +- 12 % | 27.6 +- 3.9 / 20.6 +- 4.6 / 22.4 +- 3.4; intermediate by eye 24.9, 23.4, 19.1, 21.6, 20.7, 12.6, 15.1, 27.3 | 25.8 +- 3.9 / 20.9 +- 4.7 / 22.6 +- 2.8; intermediate by eye 24.6, 24.7, 19.4, 22.2, 21.8, 13.8, 13.6, 27.4 |
| B4 ring 0.5 to 1.4 mm | - | 26.9 +- 2.7 / 24.4 +- 3.8 / 22.3 +- 2.5 | 25.1 +- 2.8 / 25.2 +- 3.8 / 22.3 +- 2.5 |
| B4 beds 1 + 2 at 300 to 400 um; 400 to 800 um; first 200 um over plateau | 35 +- 20 %; 46 +- 20 %; 0.78 +- 0.08 | 30.1 +- 7.5; 55.1 +- 5.2; 0.70 +- 0.07 | 31.0 +- 7.6; 54.6 +- 5.2; 0.72 +- 0.07 |
| B5 loops wall to wall (um2) | 3,954 / 5,424 / 6,867 +- 25 % | 3,183 +- 511 / 5,557 +- 1,520 / 8,895 +- 2,056 | 3,943 +- 789 / 5,221 +- 1,631 / 8,198 +- 1,447 |
| B6 lumen (um); SD | 6.5 +- 0.4; 0.9 +- 0.3 | 6.48 / 6.71 / 6.74; 0.95 / 1.11 / 1.18 | 6.48 / 6.70 / 6.73; 0.95 / 1.10 / 1.18 |
| B6 junctions of four or more; length over chord; vessel between junctions (um); share of vessels under 25 um | at most 0.10; at least 1.10; 40 to 230 | 0.049; 1.169 / 1.132 / 1.124; 67 / 56 / 73; 0.18 / 0.37 / 0.17 | 0.052; 1.211 / 1.119 / 1.121; 83 / 54 / 73; 0.16 / 0.38 / 0.17 |
| B7 zone of the graph over declared; deepest vessel inside; ring | within 5 %; at most 3 um; one closed chain | 1.008 +- 0.002; unseen 1.005 to 1.018; deepest inside 1.0 um (most 2.23); ring closed in 14 of 14 | 1.008 +- 0.002; unseen 1.005 to 1.018; deepest inside 1.0 um (most 2.23); ring closed in 14 of 14 |
| B7 behind the ring by the one code: within 100 um; within 300 um | tracings 0.255 +- 0.037; 0.323 +- 0.053; bands 0.34 / 0.35 / 0.39 / 0.41 | 0.277 +- 0.032; 0.403 +- 0.048; by band 15-60 / 60-100 / 100-200 / 200-300 um: 0.30 / 0.43 / 0.40 / 0.49 | 0.251 +- 0.055; 0.391 +- 0.047; by band 15-60 / 60-100 / 100-200 / 200-300 um: 0.29 / 0.40 / 0.39 / 0.48 |
| B8 direction from artery to vein; through vessel a random place lies on (um); share of length in through vessels over 200 um; neighbours side by side | keep 0.63; lobules 228, sprouts 181; -; sprouts 0.087 | 0.661; 190 +- 13 / 252 +- 28 / 243 +- 22; 0.37 / 0.51 / 0.51; 0.092 +- 0.014 | 0.718; 241 +- 17 / 246 +- 25 / 239 +- 17; 0.50 / 0.50 / 0.51; 0.174 +- 0.021 |
| B9 collecting venules per mm2; lumen (um) | 3 to 5; 15 to 21 | 4.33 +- 0.65; 19.1 +- 1.0 | 4.33 +- 0.65; 19.1 +- 1.0 |
| B9 order to the foot at 15-50 / 50-100 / 100-150 / 150-250 um; segments at a foot; vessels across circles of 50 and 100 um | lobules 0.69 / 0.65 / 0.62 / 0.62 (sprouts 0.57 / 0.59 / 0.60 / 0.61); lobules 2.8; 6.6 and 10.1 | 0.660 / 0.615 / 0.602 / 0.596; 3.7; 6.7 and 11.0 | 0.660 / 0.616 / 0.599 / 0.596; 3.7; 6.6 and 11.0 |
| B9 bright centres of a deep slab per mm2 (the sprouts designer's counter) | real OCTAGON 39.1 (37.6 to 40.7), real AROMA 52.7 | eye6001 triton_3mm: 25.3; eye6001 plex_3mm: 39.2; eye6002 triton_3mm: 24.7; eye6002 plex_3mm: 40.4; sprouts as delivered eye6001 triton_3mm: 28.9 | eye6001 triton_3mm: 25.1; eye6001 plex_3mm: 38.7; eye6002 triton_3mm: 27.2; eye6002 plex_3mm: 40.4; sprouts as delivered eye6001 triton_3mm: 28.9 |
| B10 inclination (degrees): superficial / intermediate / deep; share of the intermediate bed steeper than 20 degrees | the intermediate the largest (was 7 to 9) | 21.9 +- 1.3 / 17.1 +- 0.7 / 4.2 +- 0.3; 0.27 | 22.1 +- 1.4 / 17.3 +- 0.7 / 4.2 +- 0.3; 0.27 |
| B10 closed share: superficial own / intermediate / deep | the intermediate the smallest (was 0.96 to 1.00) | 0.64 +- 0.10 / 0.62 +- 0.26 / 0.90 +- 0.07 | 0.56 +- 0.12 / 0.59 +- 0.27 / 0.88 +- 0.11 |
| B10 draining places per collecting venule; share of collecting venules that drain it too; order round them | 1.53; 0.85 to 0.97; none (0.5) | 1.56; 0.87; 0.52 | 1.57; 0.87; 0.51 |
| F3 speed within 0.75 mm (mm/s); flow per capillary (pL/s) | 1.0 to 1.6; 19.9 +- 25 % | 0.85 +- 0.24; 15.9 +- 4.2 | 0.87 +- 0.24; 16.5 +- 4.4 |
| F4 SD over mean of the speed per vessel | at most 0.90 / 0.90 / 0.95 | 1.34 / 1.15 / 1.07 | 1.38 / 1.15 / 1.06 |
| F5 length below a tenth of the mean speed | at most 0.06 | 0.129 / 0.109 / 0.098 | 0.134 / 0.110 / 0.101 |
| F6 deep over upper beds | 0.7 +- 0.15 | 0.64 +- 0.07 | 0.65 +- 0.07 |
| F8 venous places that give blood | at most 0.01 | 0.039 +- 0.015 | 0.044 +- 0.010 |
| F7 pressure needed at the arterial roots (mmHg); the tree has; highest root | reported (sprouts 58, lobules 63) | 68 +- 15; 47; 108 to 840 | 73 +- 17; 47; 195 to 1113 |

Verdicts for single quantities (no sum is made of them). Delivered: B1 meets (unseen eyes 0.933, one at
0.883); B2 meets on the mean (one eye 13); B3 meets (25 to 45 um a side, 0.045 within 20 um, no zone beside
veins and thin twigs; arteries of 15 to 20 um stand between, 0.49, because the sleeve fades in from 12 um);
B4 **near**: the intermediate bed is 12.7 % under its target at 2 mm nasal (12 % allowed) and the upper beds
at 400 to 800 um sit at the top of their tolerance; B5 **near**: the deep loop is 30 % over (25 % allowed),
the two others inside; B6 meets (38 % of the intermediate vessels are under 25 um: pairs of junctions at the
steep capillaries between its planes); B7 meets; B8 meets what the task names (sprouts' direction kept, 0.66;
190 um where sprouts has 181 and lobules 228; rows 0.092) and is where the variant is clearly stronger; B9
**near**: venules and lumen meet, the order to the foot is lobules' at the foot only; B10 **misses** its
first number (17 degrees, doubled, but the superficial sheet has 22) and meets the second by 0.02 only
(0.62 against 0.64 for the superficial bed's own vessels). C: F3 near (speed low, flow inside), **F4, F5 and
F8 missed**, F6 meets, F7 68 mmHg needed where the tree has 47.

What the table does not show.
1. **B1 against B8.** The variant with longer strands has through vessels of 241 um, rows of 0.174 and the
   superficial loop on target (3,943 um2), and its superficial bed holds together for 0.900 only: the parts
   that fall off lie behind arteries that leave the field, and fewer short pieces across are fewer ways
   round an artery. Wiring ranks before B8, so the variant was set aside; what would give both is a way
   across a kept artery that does not put capillary length beside its wall (I1), which this prototype does
   not have.
2. **The intermediate bed is thin where an eye is sparse.** At 2 mm nasal: 24.9, 23.4, 19.1, 21.6, 20.7,
   **12.6, 15.1**, 27.3 mm/mm2 in the eight eyes (sprouts has 21.1 and 21.4 in the two sparse eyes 6006 and
   6007): two half-dense planes do not fill where places are few, and their closed share swings with it
   (0.2 to 0.9 between eyes). The mean is 0.7 % outside the tolerance; the fault is larger than that number.
3. **Flow** is where round 2 left it and the pressure is worse than sprouts' (68 against 58 mmHg; a single
   root needs up to 840): the sleeve takes every place off the arteries of 20 um and more, so fewer arterial
   places carry the demand. The rules that made the rig even (the specification's plan of places and ties,
   5.1 and 5.2) are not in this prototype.

`flow=True` (assemble.solve) writes a flow for every piece of eye 6001 and changes no piece, lumen or label
(judge's comparison with the delivered field: 0; `rules/flowtrue_6001_*.json`).

## 7. Looks, and what still gives it away

`sheets/look1_lines_eye6001.png` (13:12, version 0): every bed alone as lines beside Giarratano's tracings of
regions 1 and 2. `sheets/look2_lines_eye6001.png`: the same for the delivered eye 6001.
`sheets/look3_rendered_eyes_6001_6002.png`: the delivered eyes 6001 and 6002 through `octa/round3/render_v1`
(triton_3mm and plex_3mm, form "all", superficial and deep) beside a real OCTAGON and a real AROMA scan.
`sheets/look4_probe_eye6001_triton.png`: the probe of the note of 14:21. The same four sheets of the variant
are in `variant_longer_strands/sheets/`. The log has what was seen each time.

What the sheets show beside the real scans and tracings, and whether it lies in the pattern:

1. **Superficial slab: too many thin bright lines aimed at the fovea.** Most are drawn vessels of the trees
   (the twig experiment and the notes of 13:11 and 14:21 say so; not this pattern's to mend). Under them the
   bed is a net with rows from arteries to veins (0.66), finer and more even than a real one; the variant
   with longer strands reads as streams, drawn like a tracing as combed hair where Giarratano's tracings are
   nets (`variant_longer_strands/sheets/look2_lines_eye6001.png`). The notes of 13:45 and 14:21 read real
   pictures the other way (longer parallel strands, fewer short pieces across, once the thin drawn vessels
   are out of the picture); both readings are unverified. Which holds is for the panel.
2. **The ring** is a thin even line on the declared outline with a vessel leaving it every 70 um. Real zones
   end in a soft irregular edge of loops with stubs. In the pattern. Behind it the bed is as the tracings
   within 100 um (0.277 against 0.255 +- 0.037 by the one code) and too radial farther out (0.49 at 200 to
   300 um against 0.41 +- 0.08).
3. **The bed of the nerve fibre layer** stripes the slab with long straight parallel capillaries (round 1's
   bed; not brought to the specification's rule in this round).
4. **Deep slab: tangles with dark holes on black, and a sharp edge of the zone.** Real slabs are an even
   haze of dotted fans with a soft hollow. The holes (to 0.2 mm across) are places where the two thin planes
   of the intermediate bed and the lobules of the deep bed both leave a gap: in the pattern, and worse in
   sparse eyes. The sharp polygonal edge of the zone in the deep slab: the two deeper beds begin at a line
   (ragged by 12 and 22 um only). Clean lines on black instead of dots in a haze: the renderer (note of
   13:11) and the pattern together; not judged here.
5. **Bright centres of a deep slab** (the sprouts designer's counter, the same call on real and rendered
   slabs; `measured/deep_centres.json`): real OCTAGON 39.1 per mm2 (37.6 to 40.7; 36 healthy scans, which
   repeats the designer's 39), real AROMA 52.7 (15 scans of every quality grade); combined through triton_3mm
   25.3 and 24.7 (eyes 6001, 6002), through plex_3mm 39.2 and 40.4; sprouts as delivered through triton_3mm
   28.9. **No nearer the real count than sprouts**: more vessels reach a foot (3.7 against 2.1) but there
   are no more feet, and the intermediate bed in the same slab has no order round them.
6. **How even the bed is** (the twig experiment's counter, `octa/twigs/code/spokes.measure`, superficial slab
   through triton_3mm: spread of the brightness of the capillary lines between crossings of circles, in
   units of the wide-vessel level): real OCTAGON 0.080 (12 scans, the same call; the experiment's log has
   0.078); combined 0.052 and 0.082 with every capillary, 0.081 and 0.045 after the stand-in loss (eyes
   6001, 6002; the counter swings by that much between forms of one eye); sprouts as delivered 0.106 and
   0.121; through the probe of section 9 the bed alone has 0.042 to 0.046. **The bed is too even**, as
   fitted's was (0.055).
7. A judge's list: the thin intermediate bed of sparse eyes, the deep loop, the superficial bed too radial
   200 to 300 um behind the ring, flow (F4, F5, F8, and 68 mmHg needed).

## 8. Not done

- The bed of the nerve fibre layer by the specification's rule (3.6), asked in the note of 13:45: not begun.
  It is also the one bed whose reach leaves no room in the halo (A3) and that broke A1 in a saved margin of
  the variant.
- A bound for the removal of vessels on no way (A4): shown on 29 fields, not bounded.
- B4 for the intermediate bed in sparse eyes; B5 for the deep loop; B9's order far out and its count of
  centres; B10's first number.
- Flow: F4, F5, F8 missed; no rule of this prototype was made for them.
- Longer strands and rows (B8 beyond sprouts' level) together with B1.
- The rule for thin twigs (note of 13:11): only the function it would pass through exists (the identity);
  the eyes 6001 to 6004 were not built with it.
- The four layout measures of the note of 13:45 on rendered pictures at equal length of line, on the network
  as it is and on the probe.
- The specification's places, pathways and ties (5.1, 5.2) and its lumens (5.3) are not in the prototype.

## 9. The coordinator's note of 14:21: numbers and a look through the probe (my own code, no judge's; `work/probe.py`, `work/probe_look.py`)

**How much the wiring leans on thin drawn vessels** (`measured/places_and_ways_note_1421.json`; eight
delivered 3 mm fields, field proper; lumen in an eye of average calibre):

| | Mean +- SD of eight eyes |
|---|---|
| Places at which the beds hang on drawn arteries | 331 +- 30 per field (37 per mm2); **90.5 % on arteries under 15 um, 100 % under 20 um** (the sleeve leaves no place on an artery of 20 um or more) |
| Places on drawn veins | 296 +- 33 per field; 82 % on veins under 15 um, 97 % under 20 um |
| Way from a drawn artery to a drawn vein through a place of the superficial bed, along capillaries only (median over the bed's length) | 0.48 +- 0.03 mm |
| The same if the drawn pieces under 15 um were part of the bed: from an artery of 15 um or more to a vein of 15 um or more | **0.69 +- 0.03 mm** |

So nine in ten feeding places and eight in ten draining places are on vessels that the note may take out of
the picture, and the blood of the superficial bed would then have 0.2 mm more to run in vessels under 15 um.
The flow solve was not run in that form (the judge's solver takes the drawn vessels as boundaries); this is
the geometry of the question, not its flow.

**The probe** (`sheets/look4_probe_eye6001_triton.png`, `measured/probe_note_1421.json`): eye 6001 through
triton_3mm, form "all", as it is and as a copy without the drawn pieces under 15 um, and under 20 um, and
without the bed of the nerve fibre layer; the twig experiment's counter on each and on 12 real OCTAGON scans.

| | Real OCTAGON | As it is | Probe under 15 um | Probe under 20 um | Variant, probe under 20 um |
|---|---|---|---|---|---|
| Brightness of the bed's lines (of the wide-vessel level) | 0.386 | 0.394 | 0.383 | 0.383 | 0.382 |
| Its spread between crossings | 0.080 | 0.052 | **0.046** | **0.042** | 0.055 |
| Crossings of circles within 20 degrees of the radius | 0.31 | 0.40 | 0.40 | 0.39 | 0.31 |
| Mean cos(2 angle) of all crossings (0.33 is no direction) | 0.22 | 0.41 | 0.41 | 0.39 | 0.32 |

Read with the sheet: through the probe the bed has the real brightness; it is **too even** (0.042 to 0.046
against 0.080), and the lines that cross circles about the fovea run **more along the radius** than real ones
(0.39 against 0.31), where the variant with longer strands has the real share (0.31). The delivered bed alone
is a net of short rows; the variant alone is sheaves of long wavy strands, a fingerprint, with few pieces
across; the real slab lies between: rows, grainier and less combed than the variant, longer than the
delivered. The ring through the probe is a thin closed polygon line with vessels leaving it; the real one is
a soft band of loops. The four layout measures of the note of 13:45 were not run on the probe (not done).
