# Round 3, prototype "combined": the pattern of the capillary beds (second version)

3 December 2026. Prototype `proto/`, log `log.md`, numbers `measured.json` (the requirements A to C, by the
round 3 anatomy judge's code), networks `networks/`, sheets `sheets/`. Three people made it: two builders
(12:41 to 15:12; their delivery, which the anatomy judge measured, is kept whole as `v1/`: `v1/design.md`,
`v1/proto`, `v1/measured.json`, `v1/measured`, `v1/rules`, `v1/sheets`) and a refiner (from 16:33), who
repaired what the judge found wrong and then worked on the look. No composite score is made anywhere; every
number stands by itself beside its target.

Start: the round 2 design **sprouts**. Unchanged from round 1's "units", as in every round 2 design: the
node table of an eye, the cut of section 4 of the specification, the depth of drawn vessels and their
crossings, the layer model, the declared outline of the avascular zone, the units (the places where the beds
meet the trees), the exchange format with the layer file. The bed of the nerve fibre layer is still round
1's rule, with two of its numbers changed (section 0, item 8).

## 0. What changed since v1, and why

The judge's report on v1 is `octa/round3/judging/anatomy_a/report.md`; "fault n" below is the n-th of its
section 7. Each change has its entry in `log.md` (second stage, from 16:33) with what was run and what came
out.

| # | What changed | Why | What it did (judge's code; section 6 has the eight eyes) |
|---|---|---|---|
| 1 | **The intermediate bed is one net again; its third dimension lies in its depth.** It is grown as in sprouts (one set of places, drive 0.53, life 12 to 30 steps). Every vessel between two junctions keeps to one of two levels (a hash of the vessel's name), every junction to one of the two (a hash of its 1 um cell); a vessel whose level is not its junction's runs obliquely over its first 25 um. The levels are +-0.8 of the half thickness that the layer model gives the bed, less 4.5 um at either limit (`field.icp_node_depth`) | Faults 1 and 2: two planes grown apart with half the length each were thin and broken in sparse eyes (12.6 and 15.1 mm/mm2 at 2 mm nasal), a fifth of their length lay outside the thickness of the layer model, their lumens ran through the deep bed 10.6 times per field, and their loops were closed in projection only | Beyond 1.5 mm no centre lies outside the bed's thickness and 0.3 % of its length has the lumen reaching outside (v1: 19 % and 38 %); no lumen of the intermediate bed runs through one of the deep bed (v1: 10.6 per field); each level alone closes 0.002 and 0.001 of the window at 2 mm nasal (few closed loops within a plane), in projection the bed is a closed net as sprouts' was (0.96); the sparse eyes 6006 and 6007 have 23.8 and 22.5 mm/mm2 (v1: 12.6 and 15.1). Cost: hardly a capillary of the bed crosses another en face any more (0.2 per mm2; v1 77), the loop of a net that is one plane in plan is larger than the published one at the published length (B5 missed for this bed: 7,469 um2, 38 % over; sprouts 8,001), and the bed is not the steepest of the three (B10, number 1) |
| 2 | **The removal of vessels on no way has a bound** (`wire._no_blood`, `prune_reach` 0.5 mm). What lies on no way from an artery to a vein hangs on the live part of the graph in branches (the tree of blocks and cut nodes); a vessel goes only if the branch that begins with its own block, with everything that hangs on it, is at most 0.5 mm across. A wider branch is left standing and counted in the description of the field | Fault 4, and requirement A4 and C3 in the coordinator's words: v1's rule read the whole built graph; it was shown not to change what is saved, not bounded | Whether a vessel goes is decided by the tissue within 0.5 mm of it. In every field built (29) nothing is left standing in what is saved, the check against a smaller box finds 0 pieces, and what the rule takes out of what is saved is 0.43 % of the length not drawn in the mean, 0.20 to 0.66 % by field (v1: 1.07 %; specification H3: 0.5 %, which the mean keeps and single fields do not), because the one-net intermediate bed leaves little dead length |
| 3 | **Round the zone.** A vessel that leaves the ring does so at 35 to 70 degrees to the radius, to either side, one per 110 um of ring (v1: within 35 degrees of the radius, one per 70 um). The length asked of the superficial bed dips by up to 17 % in a band 0.03 to 0.75 mm outside the declared outline (`field.dip`) | Fault 7: spokes on the ring (cos^2 to the radius 0.65 and 0.52 in the first 60 um), an edge that is too full, a hump of the superficial bed at 0.5 to 0.6 mm | Section 6, B7 and B4: no spokes by the judge's bands (cos^2 to the radius 0.43 / 0.42 / 0.39 / 0.42), the superficial bed flat from 400 um on, the two inner beds at 400 to 800 um inside the published range. By the code that reads tracings and networks alike the first 60 um behind the ring now run round more than the tracings (0.243; tracings 0.335 +- 0.052; v1 0.304) and the bands from 60 to 200 um are at the tracings' level: the lean overshot close to the ring by that code, and the two codes do not agree there. Not repaired by it: the edge is as full as it was (the intermediate bed, which begins nearer now, fills what the dip took). **Cost, found during the final run (log, 17:50): the dip thins the superficial bed where arteries end, and B1 fell in one of the eight eyes (6004: 0.964 to 0.919; mean of the eight 0.956 to 0.948).** `params={"foveal_dip": {"svp": (0.0, 0.03, 0.27, 0.75)}}` builds the bed without the dip |
| 4 | **The second wave of growth is evened between dense and sparse tissue** in the two deeper beds (`far_even` 0.5: the distance beyond which tissue sends a new sprout goes with the root of the length asked for, not with the length) | In the sparse eye 6006 the deep bed closed only 0.70 of the window at 2 mm nasal and its mean loop was 17,000 um2 (fault 9 names the deep loop; fault 1 the sparse eyes) | Eye 6006 as delivered: deep bed 20.7 mm/mm2 at 2 mm nasal (17.0 before), mean loop 10,000 um2 (17,000); intermediate bed 23.8 mm/mm2. Eight eyes: deep loop 8,275 +- 1,221 um2 (v1 8,895; 6,867 +- 25 % asked) |
| 5 | **The deep bed turns faster to its venule** (`align` 0.35, seeds within 18 degrees of the heading, the tissue's own orientation 0.10) | Fault 9 and requirement B9: the order towards the foot held at the foot only | Eight eyes: cos^2 to the foot 0.667 / 0.636 / 0.631 / 0.621 at 15-50 / 50-100 / 100-150 / 150-250 um (v1 0.66 / 0.62 / 0.60 / 0.60; lobules 0.69 / 0.65 / 0.62 / 0.62) |
| 6 | **No arcade along the inner edge of the two deeper beds** (`rim_ends`): a tip that arrives at the inner edge of its bed joins the bed above if a vessel of it is within reach, and otherwise ends and regresses (v1: it turned along the edge). The intermediate bed begins 2 um of inner retina beyond the critical thickness (v1: 12), both deeper beds fill in more slowly (`foveal_rise` (0.25, 60)) | Looks, rounds 1 and 2: in a deep slab the hollow had a sharp polygonal edge drawn by that arcade, and on the Triton it was wider than in real scans; the zone of the intermediate label was 607 and 771 um across in two eyes where 522 +- 120 is published | The edge of the hollow is made of ends of loops; the intermediate bed begins 63 um outside the outline in eye 6001 (v1: 95), the deep bed 128 um (149); the largest circle that fits the zone of the intermediate label is 590 +- 69 um on the eight eyes (v1: 657 +- 84; published 522 +- 120). Cost: where the intermediate bed begins that near, it lies a lumen from the superficial sheet, and lumens of the two beds pass through each other 8.9 times per field (v1: 3.9), all within 0.5 mm of the centre |
| 7 | **The lumens of the superficial bed differ more between vessels** (log SD 0.14; 0.10 in the other beds and in v1) | Looks, round 1: the rendered bed was more even than a real one (spread of line brightness 0.055 against 0.080 of the wide-vessel level), and an even bed lets every thin vessel stand out (coordinator's note of 13:11) | Section 7; the SD of the lumen stays inside the target |
| 8 | **Two numbers of the bed of the nerve fibre layer**: its capillaries are 0.25 to 0.70 mm long, uniform (specification 3.6, item 2; round 1: log-normal about 0.45 mm, up to 1.6 mm, same mean), and there are 12 % fewer (`rpc_more` 0.75) | Fault 5 (its reach was 0.93 mm of the 1.0 mm built: a capillary of a millimetre and more exists only if both its far ends find a join) and its length (24.0 mm/mm2 at 2 mm nasal against 21.0) | 21.1 mm/mm2 at 2 mm nasal (21.0 asked); its measured reach is 0.85 mm (v1: 0.93), still most of the halo, because the thinning of its candidates along the fibre axis chains from one capillary to the next. The bed is NOT brought to the specification's rule 3.6 (section 8) |
| 9 | `proto/rose_sheet.py` and `proto/rose_tiles.py` (round 1's, unused) are removed from the prototype | Fault 12: the first names the test folder of ROSE-1 | They are still in `v1/proto`, which is the record of what was judged and does not travel |

Tried and not kept (each with its numbers in `log.md`): a capillary of the superficial bed that passes under
an artery at hashed places, to keep the bed whole (fault 6): no gain in B1 at one per 0.8 mm, and I1 broken
in one eye (17:06); tips that turn back from a sleeve instead of ending, so that the bed is not thin beside
a sleeve and not absent between two arteries that run side by side: it needs a sleeve 1.5 times as wide,
which cuts the bed (B1 0.909 in an unseen eye) (17:28); places farther apart and more capillaries at a
feeding place, for flow: no gain in the second eye (17:22); longer strands in the superficial bed (v1's
variant, rendered and measured again): they do not move the layout numbers of a picture (17:10). All four
are options of the code that are switched off (`under_artery_every`, `stop_turn_deg`, the variant's
parameters in `proto/README.txt`).

### 0.1 For a caller of v1 (coordinator's note of 16:39: the experiment in `octa/macula/` builds on the prototype)

Entry points, unchanged in name, arguments and defaults of the arguments:
`assemble.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False, halo=None, drawn_rule=None)`,
`field.build(seed, centre, side, margin=0.4, params=None, halo=None, drawn_rule=None)`,
`field.drawn_pieces(plan, eye, rule=None)` (the hook through which every drawn piece passes before depth,
crossings and beds; still the identity for `rule=None`), `proto/make_networks.py`, `py.sh`, the exchange
format and the layer file.

What changed, and how a caller gets the old behaviour:

| Change | The old behaviour |
|---|---|
| The intermediate bed is one net with two levels; the code of the two planes is gone from `field.py` (the names `icq` and `icp_links` are gone from the description's `growth` record; `icp_planes_um`, `icp_plane_lengths`, `icp_link_reach`, `icp_link_share`, `icp_dive_share` are still in `PARAMS` and read by nothing) | not available by a parameter: `v1/proto` builds it |
| `wire.prune_dead(..., reach=inf)` has a new last argument and `PARAMS["prune_reach"]` is 0.5 mm; the record `growth.wiring` has other keys (`blind_pieces_taken_out`, `largest_part_...`, `widest_such_part_mm_across` are gone; `reach_mm`, `widest_branch_taken_out_mm`, `left_standing_on_no_way_in_the_built_box`, `left_standing_on_no_way_in_what_is_saved`, `share_of_the_length_not_drawn_in_what_is_saved` are new); `wire._no_blood` has other arguments and returns (mask, record) | `params={"prune_reach": float("inf")}` takes exactly the links that v1's rule took |
| `bedgrow.grow_bed(..., depth_nodes=None)`: a new last keyword | `None` is v1 |
| `sprout.GROW` has the new names `rim_ends` (False), `stop_turn_deg` (()), `stop_turn_share` (1.0); the group `grow.all` has `far_even` (0.0); a bed's group of `grow` may hold `lumen_sd` | the values in brackets are v1's rules |
| Defaults of `PARAMS` that changed | `params={"ring_spoke_every": 0.07, "foveal_dip": {"svp": (0.0, 0.03, 0.27, 0.75)}, "icp_from_um": 12.0, "foveal_rise": {"icp": (0.5, 40.0), "dcp": (0.4, 40.0)}, "edge_rough": {"icp": 0.012}, "axis_noise": {"dcp": 0.2}, "rpc_length_range": None, "rpc_more": 0.85, "deep_inlets": (12.0, 0.09), "grow": {"svp": {"lumen_sd": 0.10}, "icp": {"rim_ends": False}, "dcp": {"rim_ends": False, "far": 1.10, "far_even": 0.0, "align": 0.22, "seed_dev_deg": 25.0}}}` gives v1's rules for everything but the intermediate bed and the angle at which a vessel leaves the ring (v1: `ring_spoke_dev_deg` within 35 degrees of the radius, a name that is still in `PARAMS` and read by nothing; now `ring_spoke_lean_deg` (35, 70) with the side by a hash of its own: `(0.0, 35.0)` is v1's range, not v1's bytes). `work/params_diff.py` lists every default that differs between `v1/proto` and `proto` |
| `proto/rose_sheet.py`, `proto/rose_tiles.py` removed | unused by the prototype; in `v1/proto` |

## 1. What is taken from where

| What | From | How it is here |
|---|---|---|
| Growth of a bed by tips with local rules; seeds on a lattice fixed in the tissue; hashes of whole numbers; the halo | sprouts | unchanged (`sprout.py`, `bedgrow.py`, `hashing.py`), with two ends of a tip that sprouts did not have: at the seam of an artery (v1) and at the inner edge of a deeper bed (new) |
| The seam beside arteries, and beside arteries only | fitted (its empty lane) and the specification (3.2 step 3, 3.3) | a sleeve of radius + clearance about kept arteries; a tip that would enter it ends at once; veins and thin twigs keep nothing away (v1, unchanged) |
| A bed that is whole across the other drawn vessels | the specification (3.2 step 10, dips; the rig's H5) | the superficial sheet is lowered under every drawn vessel it meets without a place; it does not pass under an artery's sleeve (v1, unchanged) |
| The terminal ring as one closed chain on the declared outline | the specification (2.4, D6; the rig) and units | laid, not grown (v1); the vessels that leave it are oblique now |
| Tips of twigs with nothing at them tied to a bed | the specification (5.2, item 6) | `wire.tie_bare_tips` (v1, unchanged) |
| Every vessel on a way from a drawn artery to a drawn vein | the judge's fault 1 of sprouts; fitted | `wire.prune_dead`, now by a rule with a bound of 0.5 mm |
| The third dimension of the intermediate bed | Chan 2012 and An 2020 as the judges quote them (vertical and oblique segments, few closed loops within the plane); the note for the synthesis asked for capillaries that cross in projection | levels inside the bed's thickness for the vessels of ONE net; no crossing without a junction (the two planes of v1 that crossed are given up: section 0, item 1) |
| A deep bed that converges on its collecting venules | lobules (stems with ribs), by a rule without an order | heading half to the venule and half to its foot, three short venules at the foot (v1); a faster turn to that heading (new) |
| Ways of bounded length | v1 | a way to a draining or feeding place longer than 0.30 mm is none |
| One function for drawn pieces | the coordinator's note of 13:11 | `field.drawn_pieces`, the identity; the rule T6+T3@20 it was made for is withdrawn (note of 15:04), T6@20 was not built |

Not taken: the specification's honeycomb (3.1, 3.2), its plan of places, pathways and ties (5.1, 5.2) beyond
the tie of bare tips, its lumens (5.3) and its flow rules, its rule for the bed of the nerve fibre layer
(3.6) but for the range of lengths; lobules' strands laid in order; fitted's foam. The rig's code is not used.

## 2. The algorithm, step by step

One field is built on field + margin (0.4 mm, saved) + halo (1.0 mm, built and not saved).

**0. Drawn pieces.** Every segment of the node table inside the box passes through `field.drawn_pieces`
(the identity) and is cut into pieces of at most 12 um; depth and crossings as in units.

**1. Superficial bed** (`field.py`, `bedgrow.grow_bed`, `sprout.grow`).
1. *What keeps the bed away.* The disc; the zone from its declared outline on (a hard edge); the **sleeve**
   of an artery: radius + clearance, clearance = the trait `free_zone_um` of the eye times (1 + 0.3 x a noise
   of the tissue). The sleeve is whole from 20 um of lumen, none for a kept artery up to 12 um, for a twig up
   to 15 um and nearer than 50 um to the ring. Veins have none.
2. *Depth.* The sheet of units; within 4 to 20 um of the wall of a drawn vessel the sheet is lowered to the
   vessel's depth + its radius + 0.75 lumen + 2 um.
3. *Places.* Units' places on twigs send sprouts; twigs under 15 um take capillaries anywhere along their
   last 0.3 mm; no place on a drawn node inside a sleeve.
4. *The ring.* A closed chain of nodes 10 um apart, 1.5 um outside the declared outline; six nodes share one
   lumen. A node of the chain sends a vessel outward with probability 10 / 110, at 35 to 70 degrees to the
   radius, to the side a hash names. The chain is a port: tips that arrive fuse with it.
5. *How much.* The length asked for at a place: the target of the bed x the density of the eye x the fall
   with eccentricity x the rise from the zone x a patchiness of the tissue x (new) a dip of up to 17 % in a
   band 0.03 to 0.75 mm outside the declared outline, deepest at 0.27 mm.
6. *Axis.* From the nearest drawn artery to the nearest vein within 0.3 mm (weight 1.0); the tissue's own
   orientation (0.25); along the edge of the zone 20 to 160 um outside it (0.25); no pull to the fovea.
7. *Growth.* Sprouts' rounds (24 rounds, step 10 um, filopodia 24 um; cone 45 degrees, drive 1.30). A tip
   whose step would enter a sleeve joins a vessel within the reach of its filopodia or ends, and what it
   leaves regresses to its last junction (v1).
8. *Lumens.* One log-normal number per vessel between junctions (log SD 0.14 in this bed), a ripple along
   it, a factor for what the vessel gathers along ways of at most 0.30 mm.

**2. Intermediate bed: one net, two levels.** Grown like sprouts' intermediate bed in plan (drive 0.53, life
12 to 30 steps, wobble 12 degrees; its second wave by the evened rule, `far` 1.05). It begins where the inner
retina is 2 um thicker than the critical thickness and never nearer than 15 um to the declared outline; a
tip that arrives at its inner edge joins the superficial bed if one of its vessels is within 50 um in the
plane and otherwise ends. Depth (`field.icp_node_depth`): let top = z_gcl_ipl + 0.6 ipl + 4.5 um and bottom =
z_ipl_inl + 0.45 inl - 4.5 um (the thickness the layer model gives the bed, specification 2.2, less room for
a lumen). A node lies at the middle of the two + half their distance x clip(0.8 x level + 0.2 x a noise of
the tissue, -1, 1). The level of a junction (or of a place of a unit) is -1 or +1 by a hash of its 1 um cell;
the level of a vessel between junctions is -1 or +1 by a hash of its name (the least hash of its pieces, the
name its lumen has too); a node on a vessel at the distances d1, d2 along it from its two ends has the level
of the vessel plus (level of end 1 - level of the vessel) x (1 - s(d1 / 25 um)) plus the same for end 2 (s:
smoothstep), which does not depend on which end is called the first. Near the fovea the bed joins the single
sheet of units as before. No capillary of the bed crosses another en face without a junction.

**3. Deep bed.** As sprouts' (collecting venule as a fixed chain along units' course, tips that converge on
it, side branches at 40 to 70 degrees), with: heading = half the direction to the nearest point of the
collecting venule + half the direction to the foot of its ascent, turned by the venule's swirl; three short
venules of 85 um at the foot (v1); a turn of 0.35 of the angle to that heading per step, seeds within 18
degrees of it, the tissue's own orientation at a weight of 0.10 (new); its second wave by the evened rule,
`far` 1.00 (new); a tip that arrives at its inner edge joins a bed above within 50 um or ends (new); hashed
inlets 25 per mm2 for places farther than 0.09 mm of way from a drain (sprouts' number again); fed by the
sprouts that come down from the intermediate bed.

**4. Ties between beds, kinds**: as sprouts and v1 (hashed bridges, ties of tips at inner edges to the bed
above within 50 um; a vessel between beds does not bow within 34 um of the declared outline).

**5. The bed of the nerve fibre layer**: round 1's (`field._radial_capillaries`): candidates thinned along
the fibre axis, present where the layer is thicker than 17.9 um and at full number from 38 um, each a
capillary along the fibre axis, joined to the superficial bed at its two ends, at its own level of the
layer. Changed: length uniform in 0.25 to 0.70 mm, number x 0.75 (was 0.85).

**6. Wiring** (`wire.py`), after all beds stand.
1. `prune_dead`: the graph of the vessels between junctions, with one node joined to every place on a drawn
   artery and one to every place on a drawn vein and a tie between the two. The biconnected part that holds
   the tie is what lies on a way from an artery to a vein. Everything else hangs on it in branches: a branch
   is joined to the rest at one node, or at places of arteries only, or of veins only, or at nothing. A
   vessel goes if the branch that begins with its own block, with all that hangs on it, fits into a box whose
   diagonal is at most `prune_reach` (0.5 mm); a wider branch is left standing. The bed of the nerve fibre
   layer is part of the graph and is never taken out.
2. `tie_bare_tips`: the tip of a drawn twig with no vessel at it is joined to the nearest node on which a
   vessel still stands, of the superficial bed within 80 um in the plane, else of the intermediate, else of
   the deep bed (v1).

**7. Courses, tables**: as sprouts (Catmull-Rom pieces of at most 10 um, a swing, the waviness of the
tissue); only vessels between beds and of the nerve fibre bed bow.

## 3. The rules (requirements A), and where each stands

- **A2, randomness.** Every choice is a splitmix64 hash of whole-number names (lattice cell, arm, branch
  ordinal, step, 1 um cell of a place or junction, node of the ring chain, the name of a vessel between
  junctions); no generator with state is added (units' `layers.py`, `plan.py`, `tissue.py` keep theirs,
  seeded by eye, stream and tile, as in every design); nothing is handled in an order that matters: the
  removal reads sets, ties take the nearest and then the smaller coordinates, and the level of a node of the
  intermediate bed is symmetric in the two ends of its vessel.
- **A1, A3, reach.** Growth reads 24 um and moves 10 um in each of 24 rounds; ways count 0.30 mm; the
  removal reads 0.5 mm; a capillary of the nerve fibre bed reaches 0.35 mm from its seed and joins within
  0.09 mm. No strict bound of all rules together is stated below what is built (1.0 mm), as in sprouts and
  v1: the reach is measured by building with less tissue round the field (section 6: 0.87 mm for the grown
  beds, 0.85 mm for the nerve fibre bed, in 17 builds of 11 eyes), and the beds are grown one after the
  other, each on what the bed before left, so their reaches add. The other way round the eight delivered
  3 mm fields were built once more with a halo of 1.2 mm: what is saved is the same piece for piece.
- **A4, and C3 in the coordinator's words.** The removal is a rule with a bound (step 6.1): a branch of at
  most 0.5 mm, the node it hangs on and the fact that nothing else joins it all lie within 0.5 mm of each of
  its vessels, so a box whose edge is farther away (by that and by the reach of growth) holds the whole
  branch and decides the same. What the bound costs is that a wider dead branch is left standing; every
  description counts them (`growth.wiring.left_standing_on_no_way_in_what_is_saved`), and the same rule is
  still run again in a box 0.3 mm smaller in every build
  (`what_is_saved_decided_otherwise_with_a_box_smaller_by_mm`). Section 6 has the counts of every field.
- **C3.** No lumen, place or vessel depends on a flow solve: none is run in the build. `flow=True` writes
  flow, speed and pressure only.

## 4. Parameters

Sources: **S** sprouts as delivered; **U** units; **T** a target of the specification; **J** set on eyes
6001 to 6008 with the judge's code (first stage: mostly eye 6001; second stage: eyes 6001 and 6006, the
densest and the sparsest of the eight, and 6002); **G** set on Giarratano's tracings, regions 1 to 30, with
`measure/ringdir.py` (first stage); **P** set on pictures through `octa/round3/render_v1` beside real
OCTAGON and AROMA scans (second stage; neither set is in a test part); **D** a choice.

| Rule | Parameter (value) | Source |
|---|---|---|
| Sleeve | `sleeve_kept_um` (12, 20); `sleeve_twig_um` (15, 20); `sleeve_scale` 1.0 x trait `free_zone_um`; `sleeve_ragged` 0.3 over (0.1, 0.3) mm; `sleeve_from_ring` (0.05, 0.15) mm | T; the scale J (v1) |
| Under drawn vessels | `under_gap_um` 2; `under_reach_um` (4, 20) | T (specification 3.2 step 10) |
| Ring | `ring_offset` 1.5 um; `ring_arc_nodes` 6; `ring_spoke_every` 110 um; `ring_spoke_lean_deg` (35, 70) | T (D3); the vessels that leave it J (second stage: eyes 6001, 6002, judge's r2zone) |
| Behind the ring | `axis_radial` svp 0.25; `axis_across` 0; `axis_rim_from` (20, 80) um; `axis_rim` (80, 160) um | G (v1) |
| Round the zone | `foveal_dip` svp (0.17; 0.03, 0.27, 0.75 mm) | J (second stage: the judge's rings of the round 2 table and eye 6001) |
| Foveal slope | `foveal_rise` svp (0.30, 60), icp (0.25, 60), dcp (0.25, 60); `rise_power` 0.75 / 0.5 / 0.5; `icp_from_um` 2; `edge_rough` icp 20 um; `zone_keep_deep` 15 um | svp J (v1); icp and dcp P (looks, rounds 1 and 2) with the published width of the intermediate zone (522 +- 120 um) |
| Inner edge of a deeper bed | `rim_ends` on for icp and dcp | P (looks, round 2) |
| Superficial growth | `drive` 1.30; `cone_deg` 45; `align` 0.35, `branch_mean` 14, `third` 0.10; `lumen_sd` 0.14 | J (v1); the spread of lumens P (round 1 of the looks: spread of line brightness, real Triton 0.080) inside target A5 |
| Intermediate bed | drive 0.53, life (12, 30) (S); wobble 12 degrees (T, A7); `far` 1.05, `far_even` 0.5; `icp_levels` (0.8, 0.2); `icp_keep_um` 4.5; `icp_level_run` 25 um | S; the second wave J (eyes 6001, 6006: judge's nasal part); the levels D (the thickness of the layer model, the widest lumens) |
| Deep bed | `axis_foot_lean` 0.5; `arms.dcp_foot` (3, 85 um) (v1); `deep_inlets` (25 per mm2, 0.09 mm) (S); wobble 12 degrees; `align` 0.35, `seed_dev_deg` 18, `axis_noise` dcp 0.10; `far` 1.00, `far_even` 0.5 | J (eye 6001, judge's r2deep; eyes 6001 and 6006, judge's nasal part) |
| Ways | `gather_reach` 0.30 mm | J (v1) |
| Wiring | `tip_tie_reach` 80 um; `prune_reach` 0.5 mm; `prune_check_shrink` (0.3 mm,) | D (0.35 mm left one dangling strand of 0.25 mm standing in what is saved in one test build) |
| Nerve fibre bed | `rpc_length_range` (0.25, 0.70) mm; `rpc_more` 0.75 | T (specification 3.6 item 2); J (the judge's 24.0 mm/mm2 at 2 mm nasal for v1) |
| Switched off | `under_artery_every` 0; `stop_turn_deg` (); `drawn_rule` None | section 0 |
| Everything else | sprouts' values (`beds.py`, first blocks; `sprout.GROW`) | S |

## 5. Numbers of the generator that were set on data

- On **Giarratano's tracings, regions 1 to 30** (31 to 55 were never opened; `measure/ringdir.py` names the
  thirty regions one by one; eight of them hold a zone: 1, 6, 13, 17, 22, 27, 28, 30), first stage: the
  weight of the pull along the edge of the zone (0.25), where it acts (20 to 160 um) and that there is no
  pull to the fovea. The second stage set no number on tracings; it looked at regions 1, 13, 2 and 4
  (`work/lines_sheet.py` names them) beside the beds drawn like tracings.
- On **eyes 6001 to 6008 with the judge's code**: everything marked J above. Eyes 6101 to 6104, 6201 and
  6202 were not tuned on, with two exceptions that are said: `zone_keep_deep` (first stage, a fault seen in
  6104), and in the second stage the decisions NOT to keep the capillaries under arteries and the tips that
  turn back, which looked at B1 of eyes 6102 and 6104.
- On **real pictures** (second stage; OCTAGON healthy eyes, Topcon Triton, and AROMA 3 mm scans graded Good
  from the training folders, Zeiss PLEX Elite; neither is in a test part): `lumen_sd` 0.14 of the
  superficial bed (the spread of line brightness of 16 real Triton scans, 0.080 of the wide-vessel level, by
  the twig experiment's counter; on the pictures as they are, in which thin drawn vessels and the nerve
  fibre bed add to the spread: with those taken away the bed is still more even than a real one on both
  devices, section 7); `rim_ends`, `icp_from_um`, `foveal_rise` of the two deeper beds and
  `edge_rough` (the look of the hollow of a deep slab on both devices; no number of a picture was fitted).
  ROSE and OCTA-500 were not opened; no ROSE picture is in any sheet.
- Inherited with sprouts and v1: as `v1/design.md`, section 5, says.

## 6. Where the prototype stands

Every number is by the round 3 anatomy judge's code (`octa/round3/judging/anatomy_a/code`, read only, called through
`work/ja.sh`) on the nine delivered networks and on the fields of the rule tests (`work/final2.sh`), unless a row
says otherwise. `measured.json` has every number, eye by eye, and `measured/judge/` the judge's own records;
`rules/` the comparisons piece by piece. The column "v1" quotes the judge's report on the first version
(`octa/round3/judging/anatomy_a/report.md`). The last column is for that one quantity; no sum is made.

| Requirement | Target | v1 (the judge's numbers, or the builder's where said) | Now | By whose code | For this one quantity |
|---|---|---|---|---|---|
| A1 same tissue in every field | no piece, lumen or label differs where two fields of one eye overlap, field proper and saved margin: same centre, another centre, an odd centre; eyes 6001 to 6008 and two eyes nobody has built | 0 / 0 / 0 in 146 comparisons (judge) | 0 of 36 comparisons with any difference (fourteen eyes 3 mm against 4 mm about (0.5, 0); eye 6001 3 mm in 6 mm and an odd centre; odd centres of 6101 and 6201; field proper and what is saved); a bed of this pattern differs in 0 | judge's same_tissue.py on fields built by work/final2.sh | meets |
| A2 randomness fixed in the tissue | hashes of whole numbers, no generator with state, no order, same bytes from two processes with different PYTHONHASHSEED | same bytes (judge: ten hash seeds) | same bytes from two processes (hash seeds 0 and 4242): True; nothing new draws from a generator with state; the level of a node of the intermediate bed is written symmetric in the two ends of its vessel | md5 of nodes, segments and layer file; code read | meets |
| A3 bounded reach | stated, measured with a smaller halo, built with room to spare | 0.80 mm grown beds, 0.93 mm nerve fibre bed, 1.0 mm built (judge, 30 builds of 13 eyes) | 1.0 mm built. Farthest piece or lumen that differs from the default build, from the edge of the built box: grown beds 0.87 mm (no halo (6001: 0.63, 6102: 0.62, 6201: 0.59); halo 0.3 mm (6001: 0.56); halo 0.6 mm (6001: 0.72, 6002: none, 6003: 0.76, 6004: 0.72, 6005: 0.65, 6006: 0.67, 6007: 0.87, 6008: 0.69, 6101: none, 6201: 0.69); halo 0.8 mm (6001: none, 6003: none, 6007: none)); nerve fibre bed 0.85 mm (no halo (6001: 0.41, 6102: 0.43, 6201: 0.39); halo 0.3 mm (6001: 0.60); halo 0.6 mm (6001: none, 6002: none, 6003: 0.77, 6004: 0.62, 6005: none, 6006: none, 6007: none, 6008: none, 6101: none, 6201: none); halo 0.8 mm (6001: none, 6003: 0.85, 6007: none)). 17 builds of 11 eyes. The field proper is unchanged in the 14 builds with a halo of 0.3 mm or more and changes in the 3 without a halo (0.4 mm of margin is less than the reach). Built with MORE tissue (halo 1.2 mm; all eight delivered 3 mm fields; work/reach2.sh), the field proper and what is saved are the delivered build's piece for piece: 0 differences in 16 comparisons. Stated bounds of single rules: ways 0.30 mm, removal 0.5 mm, a nerve fibre capillary 0.35 mm from its seed and a join within 0.09 mm; no strict bound of growth below what is built | judge's same_tissue.py on builds with a halo of 0.8, 0.6, 0.3 mm and none against the default of 1.0 mm (work/final2.sh, work/reach0.sh, work/reach1.sh) | near |
| A4 joined to both sides | no blind end, island or one-sided part; at most 1 vessel per field on no way; no bare twig tip; by a rule with a bounded reach | 0 / 0 / 0 / 0; the removal unbounded (reach 0.5 to 0.6 mm by its check), 1.07 % of the length not drawn taken out of what is saved | vessels on no way per field: eight eyes 0.00 (most 0.0), unseen 0.00 (most 0.0); blind ends 0.0 at most; islands 0.0; parts joined to one side only 0.0 / 0.0 at most (eight eyes / unseen); bare tips 0.0 / 0.0. The removal is bounded at 0.5 mm by its rule: left standing in what is saved 0 pieces in 29 fields; taken out of what is saved 0.43 % of the length not drawn (0.20 to 0.66); the check against a box 0.3 mm smaller: 0 pieces in 29 fields | judge's r2wiring; the counts of the removal are the prototype's own (wire.prune_dead) | meets |
| A5 cost | 3 mm at most 20 s and 1 GB; 6 mm at most 60 s and 2 GB | 9.5 to 12.4 s, 0.43 GB; 6 mm 19.4 to 26.0 s, 0.64 GB (judge) | 3 mm: 11.2 to 18.4 s (delivered eight), unseen eyes 9.9 to 16.3 s, 423 MB at most in a process of its own; 4 mm 12.8 to 25.2 s; 6 mm 26.9 s, 867 MB (in the process that had built the eight 3 mm fields). Load of the other jobs 4 to 8 throughout | wall time of assemble.make and ru_maxrss | meets |
| B1 (H5) superficial bed in its largest part | at least 0.95 | 0.956 +- 0.019 (eight), 0.929 to 0.942 (four unseen) | eight eyes 0.948 +- 0.021 (0.985, 0.959, 0.950, 0.919, 0.947, 0.956, 0.948, 0.916); six unseen eyes 0.944 +- 0.019 (0.929, 0.941, 0.933, 0.923, 0.976, 0.962); intermediate 0.996, deep 0.996 | judge's r2wiring | near |
| B2 same-bed crossings; lumens of different beds | at most 10 same-bed crossings at one depth per 3 mm field; lumens inside the bed's thickness and not through each other | 4.4 per field (13 in one eye); intermediate x deep lumens through each other 10.6 per field, superficial x intermediate 3.9 | same-bed crossings at one depth 4.5 +- 3.6 (0.0, 10.0, 3.0, 5.0, 4.0, 10.0, 0.0, 4.0) per field; two capillaries of the intermediate bed cross en face 0.22 times per mm2 (v1: 77). Lumens through each other per field: superficial x intermediate 8.9, intermediate x deep 0.0; a capillary of a bed against a vessel between beds: 16.8 / 33.2 / 24.9 (v1: 15.9 / 46.8 / 25.5; sprouts 12.1 / 28.5 / 23.1). The lumens of the superficial and the intermediate bed that pass through each other all lie within 0.5 mm of the foveal centre, where the intermediate bed now begins nearer to the zone (v1: 3.9 per field) | judge's r2wiring and r3third.py | meets |
| B3 capillary-free zone | arteries 20 to 70 um: at most 0.10 of plateau within 20 um, 25 to 45 um a side, no fence; veins and pathway vessels none | arteries 20-30 um 0.048 and 29.6 um; 30-45 um 0.057 and 26.0; veins 0.82 to 1.0 | arteries 20-30 um: 0.044 within 20 um, 30.2 um a side; 30-45 um: 0.057 within 20 um, 26.0 um a side; veins 20-30 um 1.050 of plateau within 20 um, 15-20 um 0.894; arteries under 12 um 0.843, 12-15 um 0.780, 15-20 um 0.480 | judge's r2free, eight eyes | meets |
| B4 length per area | 2 mm nasal 26.9 / 23.6 / 21.7 mm/mm2 +- 12 %; beds 1+2 at 300-400 um 35 +- 20 %; (400-800 um 46 +- 20 %; first 200 um over plateau 0.78 +- 0.08) | 27.6 / 20.6 / 22.4 (intermediate 12.6 and 15.1 in the sparse eyes); 30.1; 55.1; 0.88 | 27.5 +- 3.9 (19.7 to 30.6) / 25.3 +- 1.6 (26.1, 27.2, 25.6, 24.6, 25.0, 23.8, 22.5, 27.7) / 23.8 +- 2.1 (20.7 to 26.6); 300-400 um 34.6 +- 9.0 (19.7 to 44.1); 400-800 um 51.4 +- 3.0 (46.5 to 56.8); first 200 um over plateau, beds 1 and 2 0.89 +- 0.06 (0.81 to 0.98) | judge's measure_net parts nasal (4 mm fields about (0.5, 0)), basic, zone | meets |
| B5 loop areas wall to wall | 3,954 / 5,424 / 6,867 um2 +- 25 % | 3,183 / 5,557 (two planes projected) / 8,895 | 3175 +- 509 (2453 to 3952) / 7469 +- 1187 (6622, 6582, 7251, 7480, 6897, 9773, 9000, 6148) / 8275 +- 1221 (6687, 7858, 6690, 7817, 9579, 10019, 9572, 7980) | judge's padded raster, eight 4 mm fields | misses |
| B6 lumen, junctions, course | lumen 6.5 +- 0.4, SD 0.9 +- 0.3; at most 0.10 junctions of four or more; length over chord at least 1.10; vessel between junctions 40 to 230 um | 6.48 / 6.71 / 6.74; SD 0.95 / 1.1 / 1.2; 0.049; 1.17 / 1.13 / 1.12; 67 / 56 / 73 um | lumen 6.48 / 6.68 / 6.72 um, SD 1.11 / 1.11 / 1.17; junctions of four or more 0.044; length over chord 1.17 / 1.16 / 1.11; between junctions 69 / 69 / 72 um | judge's measure_net parts basic, strands | meets |
| B7 avascular zone and behind the ring | nothing deeper than 3 um inside the declared outline; zone within 5 %; ring one closed chain; behind the ring neither a band nor spokes (judge's bands: about 0.4) | 1.008; 1.0 um; closed; cos^2 to the radius 0.65 / 0.52 / 0.43 / 0.42 at 10-30 / 30-60 / 60-100 / 100-150 um; band of 45 um 38.3 mm/mm2 | zone of graph over declared 1.008 +- 0.002 (1.006 to 1.010), unseen 1.009 +- 0.004 (1.005 to 1.018); deepest vessel inside 0.96 um (most 1.95; unseen most 2.23); ring closed in 14 of 14. Judge's bands, eight eyes: cos^2 to the radius 0.43 / 0.42 / 0.39 / 0.42; vessels that leave the ring 5.3 per mm; superficial length in the band of 45 um 33.6 mm/mm2 (28 to 37 asked); beds 1+2 in the first 200 um over the plateau 0.89 (0.78 +- 0.08). By the one code for tracings and networks (measure/ringdir.py): within 100 um 0.202 (tracings 0.255 +- 0.037), within 300 um 0.377 (tracings 0.323 +- 0.053; v1 0.277 and 0.403); by band 15-60 / 60-100 / 100-200 / 200-300 um 0.243 / 0.333 / 0.372 / 0.489 (tracings 0.335 / 0.345 / 0.385 / 0.408; v1 0.304 / 0.434 / 0.396 / 0.489): nearer to the tracings than v1 from 60 um on, farther in the first 60 um, where the network runs round more than the tracings although the judge's band says 0.43; the two codes do not agree there | judge's r2zone; the comparison with tracings by measure/ringdir.py (the first builder's code, one code for both; no judge's) | near |
| B8 superficial bed: direction, run on, rows | keep sprouts' 0.63 artery to vein; through vessel 181 um in sprouts, 228 in lobules; neighbours parallel (sprouts 0.087) | 0.66; 190 um; 0.092 | 0.660; a random place lies on a through vessel of 193 um; neighbours side by side 0.087. Through a picture (section 7; not the judge's code): alignment between strands at equal length of line -0.15 with the thin drawn vessels and the nerve fibre bed taken away, +0.09 in real Triton scans: the strands lie across each other | judge's measure_net parts directions, strands; the picture measure is the continuity experiment's | near |
| B9 deep bed | collecting venules 3 to 5 per mm2, lumen 15 to 21 um; order to the foot as far out as lobules' (0.69 / 0.65 / 0.62 / 0.62); bright centres of a deep slab nearer the real count | 4.33 per mm2, 19.1 um; 0.66 / 0.62 / 0.60 / 0.60; centres 25 (Triton), 39 to 40 (PLEX) against 39 and 53 real (builder's count) | 4.33 per mm2, 19.1 um; order 0.667 / 0.636 / 0.631 / 0.621; 3.8 segments at a foot. Bright centres per mm2 (the sprouts designer's counter, no judge's): real Triton 40.5, real PLEX 52.0; now 27.5 and 39.1; v1 25.0 and 39.8; sprouts 28.7 and 41.2 | judge's r2deep; the centres by round2/sprouts/work/deep_pictures.py on real and render_v1 slabs | near |
| B10 intermediate bed | density and venules kept; third dimension: (1) mean inclination the largest of the three beds, (2) few closed loops within a plane; inside the thickness of the layer model | 17.1 degrees (superficial 21.9); 0.62 closed in projection, each plane alone 0.01; 19 % of the length with the centre outside the thickness | (1) inclination 22.1 / 17.1 / 4.2 degrees in the ring (superficial / intermediate / deep), at 2 mm nasal 16.0 / 13.7 / 3.6: the superficial sheet is the steepest in both; 0.107 of its length steeper than 45 degrees. (2) share of the window at 2 mm nasal in loops closed by one level alone: 0.0018 above, 0.0010 below the local middle; both levels projected 0.963. Inside the thickness beyond 1.5 mm: centre outside 0.0000 of the length, lumen reaching outside 0.0026; above z_ipl_inl - 9 um 0.149, below z_ipl_inl + 15.6 um 0.000. Draining places per collecting venule 1.56 (published 1.53); order round the deep venules 0.507 | judge's r2deep, r3third.py, r3planes.py | near |
| C1 flow (F3, F4, F5, F6, F8) | speed within 0.75 mm 1.0 to 1.6 mm/s and 19.9 pL/s +- 25 %; SD over mean at most 0.90 / 0.90 / 0.95; at most 6 % of length below a tenth of mean speed; deep over upper 0.7 +- 0.15; at most 1 % of venous places give blood | 0.85 mm/s, 15.9 pL/s; 1.34 / 1.15 / 1.07; 12.9 / 10.9 / 9.8 %; 0.64; 3.9 % | F3 0.93 +- 0.23 (0.59 to 1.36) mm/s, 17.3 +- 3.8 (12.1 to 22.4) pL/s; F4 1.41 / 1.10 / 1.04; F5 13.0 / 9.6 / 9.6 %; F6 0.64; F8 4.5 %. By requirement: {"F3": "near", "F4": "misses", "F5": "misses", "F6": "meets", "F8": "misses"} | judge's flow_solve.py, case A, eight delivered 3 mm fields | misses |
| C2 (F7) pressure needed at the arterial roots | reported beside what the tree has | 67.5 +- 16 mmHg where the tree has 46.8; highest root 108 to 840 | 67.8 +- 14.7 (39.2 to 94.6) mmHg where the tree has 46.8; the highest single root 142.0 to 893.0 mmHg | judge's flow_solve.py, case A | reported (the solve needs more than the tree has) |
| C3 lumen a function of the tissue | no lumen, place or vessel from a solve of one field | kept | no flow is solved in a build; lumens that differ between two fields: 0 in 14 comparisons of field and margin at another centre. The spacing of places was varied once while looking at solves (log 17:22) and left as it was | judge's same_tissue.py; code read | meets |

Notes to single rows.

- **B1.** The dip of the superficial length round the zone (section 0, item 3) costs the bed some of its wholeness:
  eye 6004 has 0.919 with it and 0.964 without (log, 17:50). `params={"foveal_dip": {"svp": (0.0, 0.03, 0.27, 0.75)}}`
  builds the bed without the dip (v1's 0.956 +- 0.019 on the eight eyes), at the cost of the fuller band at 400 to 800 um.
  The difference is less than half the SD of the eight eyes.
- **The profile from the fovea out** (judge's rings about the centre, eight eyes, mm/mm2 at 300-400 / 400-500 / 500-600 /
  600-800 / 800-1000 / 1000-1200 / 1200-1400 um): superficial 21.1 / 25.1 / 26.4 / 25.8 / 25.0 / 25.6 / 25.6 (v1: 24 / 29 / 31.4 / 29.3 / 26.6 / 25.7 / 25.7: the hump
  is gone; published: flat from about 400 um outside the margin); intermediate 13.5 / 23.0 / 26.6 / 26.0 / 26.2 / 26.5 / 26.1 (v1: 6.1 / 19.1 / 26.1 / 27.1 / 23.9 /
  24.6 / 22.9); deep 3.0 / 11.7 / 19.7 / 23.6 / 23.8 / 23.6 / 23.8 (v1: 2.9 / 11.8 / 19.4 / 22.5 / 22.4 / 22.5 / 22.6); nerve fibre bed 0.0 / 0.0 / 0.0 / 0.3 / 2.0 / 5.6 / 9.2.
- **The zones of the bed labels** (judge's part zone: the largest circle that fits the zone of a label, eight eyes):
  superficial 497 +- 76 um, intermediate 590 +- 69, deep 729 +- 93 (published 515 / 522 / 740 +- 120, to be weighed lightly;
  v1: 497 / 657 / 726). The intermediate zone is nearer to the published one; its price is in section 8, item 7.
- **B3, the wider arteries and the fence** (the 3 mm fields hold arteries of 30 um and more in one eye only; judge's part
  free on the 6 mm field of eye 6001, `measured/judge/6001_fovea6.json`): arteries of 20-30 / 30-45 / 45-70 um have 0.048 /
  0.040 / 0.017 of the plateau within 20 um of the wall and a zone of 28.8 / 31.7 / 33.3 um a side; veins of the same
  calibres 0.94 / 1.02 / 0.90 and no zone. No fence: out to 90 um from the wall the profile beside arteries of 20 to 30 um
  is at most 1.09 of the plateau (eight 3 mm fields; 0.94 in the 6 mm field), and its highest ring lies 70 um and more from
  the wall, not at the edge of the zone. One eye of the eight (6004) has 0.102 within 20 um.
- **B4, first 200 um.** Not repaired: the superficial bed is thinner there now, the intermediate bed begins nearer and fills
  what the dip took.
- **B5.** The intermediate loop is over the published area as in sprouts (8,001 um2): section 8, item 3.
- **A3.** The reach is measured, not stated as one bound for all rules; single rules have stated bounds (section 3).

**Flow, diagnosed and not tuned** (coordinator's note of 16:39; `work/flow_diag.py` on the judge's solve of the eight
delivered eyes, case A; `measured/flow_diagnosis.json`). Means and SD of the eight eyes, weighted by the inflow of the
roots:

- The arterial roots need 67.8 +- 14.7 mmHg; the blood reaches the veins at
  28.8 +- 3.2 mmHg. Of the difference, 32.9 +- 8.8 mmHg are spent
  in the three beds (nearly all of it in capillaries), 1.9 +- 0.5 in the vessels between beds
  and 4.2 +- 3.1 in the bed of the nerve fibre layer.
- Drawn vessels are not part of that solve. The arterial tree itself (the judge's Poiseuille along the node table from
  62 mmHg at the disc) has 46.8 +- 2.7 mmHg at the roots: on the way to them it loses
  3.0 +- 0.8 mmHg in drawn vessels under 15 um,
  0.6 +- 0.1 in those of 15 to 20 um and 11.8 +- 2.0
  in those of 20 um and more.
- The roots that need more than 100 mmHg are 8.0 % of the roots and
  carry 12.0 % of the inflow. What they have in common: an inflow of
  122.41 pL/s where a root has 48.48 (the tissue that is
  nearer to them than to any other arterial root is large), and one vessel that leaves the root (1.00;
  any root: 1.00), a capillary of the superficial bed. They do not differ from the other roots in the drawn
  vessel they sit on (lumen 11.87 um against 11.16), in the drawn way under 15 um
  that leads to them (0.11 mm against 0.17) or in how many roots share their thin
  arterial part (6.88 against 7.75). About
  29 % of their pressure above the veins is
  spent in the first 100 um of way from the root.
- In words: the pressure is spent in the capillaries of the beds, not in the vessels between beds and not in the thin drawn
  vessels; the high roots are single capillaries that the judge's reading of the boundary condition asks to carry the demand
  of a wide territory. A plan of places by demand (the specification's 5.1, 5.2) is what would change that; it depends on
  where the trees end, which the experiment in `octa/macula/` is deciding.

## 7. Looks: three rounds of look, compare, change, and what still gives the picture away

Every picture is made by one renderer (`octa/round3/render_v1`, unchanged: `triton_3mm` and `plex_3mm`,
forms "all" and "loss", superficial and deep slab) and stands beside real pictures of the same device at the
same scale: OCTAGON healthy eyes for the Triton, AROMA 3 mm scans graded Good (training folders) for the PLEX
Elite. Neither set is in a test part; no ROSE picture was opened; no file name of a real scan is written
anywhere. Each bed alone as a two-valued drawing (9.9 um per pixel, strokes of 16 um, cut at 91 x 91 px)
stands beside hand tracings of regions 1, 13, 2 and 4 of Giarratano's development part. Scripts:
`work/lookr.py`, `work/lines_sheet.py`. The sheets of the three rounds are in `sheets/rounds/` (`r1_*.png`,
`r2_*.png`, `r3_*.png`, on eyes 6001 and 6002); those of the delivered state are in `sheets/`:

- `sheets/look_final_triton_eyes6001_to_6004.png`, `sheets/look_final_plex_eyes6001_to_6004.png`: the
  delivered eyes 6001 to 6004, both forms, both slabs, beside two real scans of the device;
- `sheets/v1_and_now_eye6001_triton.png`, `sheets/v1_and_now_eye6001_plex.png`: the same eye in v1 and now;
- `sheets/v1_and_now_eye6001_beds_as_drawings_beside_tracings.png`: each bed alone, v1 and now, beside the
  four tracings.

**Round 1** (16:56; the state after the repairs of the intermediate bed, the removal and the ring). Seen:
the deep slab's hollow has a sharp polygonal edge on both devices and is wider than a real one on the
Triton; the deep slab is a net of closed cells of one size; the superficial bed is too even (spread of line
brightness 0.055 of the wide-vessel level against 0.080 real); the dark holes of 0.2 mm that v1's two thin
planes left in the deep slab are gone. Changed: the deeper beds begin nearer and fill in more slowly, the
lumens of the superficial bed differ more, the nerve fibre capillaries are shorter and fewer.

**Round 2** (17:06). Seen: the spread is 0.083 and 9 vessels stand out per circle where 14 did (real 7);
the hollow kept its sharp edge, because the edge is an arcade drawn by tips that turn along it. Changed: a
tip that arrives at the inner edge of a deeper bed joins the bed above or ends (no arcade); the
intermediate bed begins at 2 um of inner retina beyond the critical thickness.

**Round 3** (17:19). Seen: the arcade is gone and the hollow's edge is ragged, made of ends of loops; on the
Triton the hollow is smaller (0.75 x 0.6 mm in eye 6001; 0.95 x 0.75 before), but the net still stands at
full brightness at the edge where a real hollow fades over 100 to 200 um. Behind the ring the oblique
vessels read like the tracings' irregular loops where v1 had spokes. Changed after it: the deep bed turns
faster to its venules (requirement B9). Tried after it and taken back: tips that turn back from a sleeve
(section 0).

**The delivered eyes 6001 to 6004, looked at once at the end** (18:10; `sheets/look_final_*.png`, and eye
6001 in v1 and now in `sheets/v1_and_now_*.png`). What the task says to look for first:

- *Fans in the deep slab.* With the deep bed alone in the slab (PLEX Elite) they show: strands converge on
  bright feet over 100 to 150 um, and the bed between the feet is an open net, in kind like the short curved
  dashes of the real slab. With the intermediate bed in the same slab (Triton) only the feet show, as bright
  spots, and the bed between them is a net of closed polygons of one size; of the two real scans beside it
  neither is such a net, and one shows fans 0.3 mm wide.
- *Rows between artery and vein in the superficial slab.* Not seen as rows: the bed reads as a fine net at
  all angles under many straight bright lines.
- *Unevenness.* The number is at the real level on the Triton (0.079 against 0.080) and above it on the PLEX
  Elite (0.126 against 0.088); by eye the bed is still more even than the real scans of either device,
  whose density differs from patch to patch.
- *The ring.* An even closed line on a smooth outline, with vessels that leave it obliquely; the two
  tracings with a zone (regions 1 and 13) have bays and notches and fewer, larger loops behind the ring.
- *v1 beside now, eye 6001.* Deep slab: the dark holes of 0.1 to 0.2 mm are gone, the arcade along the
  hollow is gone, the hollow is smaller; its edge is as hard as it was. Intermediate bed alone, as a
  drawing: an even net of polygons where v1 had clumps and holes. Deep bed alone: strands that converge on
  a foot. Superficial slab: the band and the spokes round the zone are gone, and in their place the bed is
  visibly thinner in a band of about 0.2 mm round the zone, which the two real scans do not show (the dip
  of the superficial length, section 0, item 3, and the renderer's slab by label: the single sheet near the
  fovea, where the beds merge, does not fall into the superficial slab).

**Measures that read real and rendered pictures alike** (none is this builder's code; the twig
experiment's counter `octa/twigs/code/spokes.py`, the continuity experiment's
`octa/continuity/real/code/cont_measures.py` read at equal length of line as the coordinator's note of
13:45 says, and the sprouts designer's count of bright centres; the experiments they come from were one
agent's work each; the twig experiment has since been verified (note of 15:04) and so has the answer of the
continuity experiment (note of 16:43: its four layout measures "stand as measured"); the application of
those measures to the deep slab, further down, is mine and checked by nobody). Medians over the pictures of
a column:

**Topcon Triton (real: OCTAGON, 16 healthy scans)**

| Measure | real | sprouts as delivered, form all / loss (eyes 6001, 6002) | v1, form all / loss (eyes 6001, 6002) | now, form all / loss (eyes 6001 to 6004) | now through the probe, form all / loss (eye 6001 without drawn pieces under 15 or 20 um and without the nerve fibre bed) |
|---|---|---|---|---|---|
| spread of line brightness between crossings (V) | 0.080 | 0.078 / 0.092 | 0.067 / 0.063 | 0.079 / 0.086 | 0.055 / 0.060 |
| vessels that stand out per circle | 6.75 | 11.00 / 10.00 | 11.50 / 12.50 | 10.50 / 8.75 | 8.25 / 7.50 |
| closed share of the dark ground at 15 mm/mm2 of line | 0.152 | 0.344 / 0.352 | 0.387 / 0.404 | 0.394 / 0.398 | 0.205 / 0.165 |
| largest connected piece over all line at 15 mm/mm2 | 0.089 | 0.154 / 0.150 | 0.181 / 0.195 | 0.204 / 0.206 | 0.056 / 0.075 |
| alignment between strands, blocks of 300 um, at 14 mm/mm2 | 0.093 | -0.029 / -0.024 | -0.162 / -0.159 | -0.190 / -0.190 | -0.154 / -0.135 |
| share of the line in links at 14 mm/mm2 | 0.302 | 0.411 / 0.436 | 0.443 / 0.479 | 0.463 / 0.479 | 0.239 / 0.250 |
| bright centres of the deep slab per mm2 | 40.5 | 28.7 / 29.0 | 25.0 / 26.6 | 27.5 / 28.5 | 25.7 / 27.4 |
| deep slab: closed share of the dark ground at 15 mm/mm2 of line | 0.055 | 0.223 / 0.169 | 0.205 / 0.140 | 0.228 / 0.123 | 0.239 / 0.149 |
| deep slab: alignment between strands, blocks of 300 um, at 14 mm/mm2 | 0.183 | -0.134 / -0.159 | -0.171 / -0.177 | -0.135 / -0.166 | -0.184 / -0.172 |
| deep slab: share of the line in links at 14 mm/mm2 | 0.185 | 0.385 / 0.301 | 0.432 / 0.349 | 0.357 / 0.272 | 0.356 / 0.287 |

**Zeiss PLEX Elite (real: AROMA, 16 scans graded Good, training folders; the renderer has no loss for this device, so its form loss is its form all)**

| Measure | real | sprouts as delivered, form all / loss (eyes 6001, 6002) | v1, form all / loss (eyes 6001, 6002) | now, form all / loss (eyes 6001 to 6004) | now through the probe, form all / loss (eye 6001 without drawn pieces under 15 or 20 um and without the nerve fibre bed) |
|---|---|---|---|---|---|
| spread of line brightness between crossings (V) | 0.088 | 0.096 / 0.096 | 0.129 / 0.129 | 0.126 / 0.126 | 0.059 / 0.059 |
| vessels that stand out per circle | 7.00 | 5.75 / 5.75 | 2.50 / 2.50 | 3.50 / 3.50 | 8.50 / 8.50 |
| closed share of the dark ground at 15 mm/mm2 of line | 0.093 | 0.274 / 0.274 | 0.323 / 0.323 | 0.308 / 0.308 | 0.186 / 0.186 |
| largest connected piece over all line at 15 mm/mm2 | 0.109 | 0.129 / 0.129 | 0.168 / 0.168 | 0.180 / 0.180 | 0.077 / 0.077 |
| alignment between strands, blocks of 300 um, at 14 mm/mm2 | -0.052 | -0.045 / -0.045 | -0.188 / -0.188 | -0.171 / -0.171 | -0.183 / -0.183 |
| share of the line in links at 14 mm/mm2 | 0.287 | 0.356 / 0.356 | 0.430 / 0.430 | 0.422 / 0.422 | 0.237 / 0.237 |
| bright centres of the deep slab per mm2 | 52.0 | 41.2 / 41.2 | 39.8 / 39.8 | 39.1 / 39.1 | 38.3 / 38.3 |
| deep slab: closed share of the dark ground at 15 mm/mm2 of line | 0.063 | 0.210 / 0.210 | 0.202 / 0.202 | 0.153 / 0.153 | 0.180 / 0.180 |
| deep slab: alignment between strands, blocks of 300 um, at 14 mm/mm2 | 0.157 | 0.143 / 0.143 | -0.042 / -0.042 | 0.137 / 0.137 | 0.170 / 0.170 |
| deep slab: share of the line in links at 14 mm/mm2 | 0.152 | 0.216 / 0.216 | 0.210 / 0.210 | 0.205 / 0.205 | 0.211 / 0.211 |


Read. On the Triton the spread of line brightness is at the real level in the pictures as they are (it is
what `lumen_sd` of the superficial bed was set on), and fewer vessels stand out than in v1 and in sprouts,
still more than in a real scan. On the PLEX Elite the same networks give a spread above the real one (0.126
against 0.088; v1 0.129, sprouts 0.096) and half as many vessels that stand out as a real scan (3.5 against
7.0): the pictures of two devices disagree about the same bed, so the number set on the Triton's is not
shown to be a property of the bed. The probe below says what is: with the thin drawn vessels and the nerve
fibre bed taken away the two devices agree (0.055 to 0.060, where real scans have 0.080 and 0.088), so the
bed by itself is still more even than a real one, and what the pictures as they are add to its spread is
the thin drawn vessels and the nerve fibre bed. The four layout numbers of the superficial slab (closed
share, largest piece, alignment, links) did not move: sprouts as delivered is nearer to the real ones than
v1 and than this version, and v1's variant with longer strands is no nearer either (log, 17:10).

**Through the probe** of the coordinator's note of 14:21 (the delivered eye 6001 without its drawn pieces
under 15 or under 20 um and without the bed of the nerve fibre layer; `work/probe.py`, rendered and measured
the same way; median of the two probes, Triton, superficial slab, form all / loss): closed share of the dark
ground at 15 mm/mm2 0.205 / 0.165 (real 0.152; the picture as it is 0.39), share of the line in links
0.239 / 0.250 (real 0.302; as it is 0.46), largest piece 0.056 / 0.075 (real 0.089), spread of line
brightness 0.055 / 0.060 (real 0.080), and alignment between strands -0.154 / -0.135 (real +0.093). So what
closes the cells of the rendered slab and cuts its lines into short links is what crosses the bed (thin
drawn vessels and the nerve fibre bed: the verified answer of the continuity experiment says the same), and
two things are the bed's own: it is still more even than a real one once the thin drawn vessels are gone,
and its strands lie across each other where real strands run together.

**The deep slab at equal length of line** (the same measures in the parafoveal ring of the deep picture; my
application of them, checked by nobody): real Triton closed share 0.055, alignment between strands +0.183,
links 0.185; real PLEX 0.063, +0.157, 0.152. The table has the rendered ones: with the deep bed alone in the
slab (PLEX) the alignment is positive and near the real one (+0.137; v1 -0.042, sprouts +0.143) and the
closed share fell (0.153; v1 0.202) but is still more than twice the real one; with the intermediate bed in
the slab (Triton) the two nets lie across each other (alignment -0.14 to -0.17, twice the links, four times
the closed share). The coordinator's note of 16:39 quotes the same sign and size from the model experiment
(one agent's work).

**What still gives the picture away, sorted.**

*The pattern (this prototype's to change):*
1. Deep slab: the edge of the hollow is hard. The beds begin at about half their plateau (the published
   profile near the zone asks for that: B4), so the net is at full brightness at its first vessel; a real
   hollow fades.
2. Deep slab: between the feet of the venules the bed is a net of closed cells of one size (two to four
   times the closed share of a real slab at equal length of line); the fans show as bright stars at the feet
   and as an order that the judge's number carries (cos^2 to the foot 0.62 to 0.68) but the eye does not see
   beyond 100 um. Where the intermediate bed lies in the same slab (Triton) it lies across the deep bed: a
   real slab of both shows strands that run together. Bright centres per mm2: fewer than in real slabs on
   both devices, where v1 and sprouts were too.
3. Superficial bed: between two arteries of 20 um and more that run side by side 0.13 to 0.2 mm apart, and
   in a margin of about 40 um beside every sleeve, the bed is thin or absent (a tip that would enter a
   sleeve ends and its vessel regresses); eye 6001 has such a patch of 0.3 x 0.35 mm 1.2 mm temporal. The
   arteries side by side are the trees'; the empty corridor is the pattern's (tried: tips that turn back,
   taken back for B1).
4. Superficial bed: its strands lie across each other and across the drawn vessels (alignment between
   strands -0.15 through the probe, -0.19 in the picture as it is, +0.09 real). The rows from artery to
   vein (requirement B8, cos^2 0.66) stand at right angles to the drawn vessels they join, and the bed
   passes under veins and thin drawn vessels at any angle (v1's repair of the wiring, kept); sprouts, whose
   capillaries turn along every drawn vessel, has -0.03.
5. Superficial slab: the bed looks thinner in a band of about 0.2 mm round the zone than in v1 and than in
   the real scans. By the judge's rings it is at the level of its plateau there (v1 was 22 % over the
   plateau at 500 to 600 um, which is the hump the dip took away), so what a real scan has more there is
   probably not the superficial bed's own length but the single sheet of the merged beds, which the
   renderer cannot put into the superficial slab (below); untested.
6. The ring is the declared outline: an even line with vessels leaving it; real zones end in a ring with
   bays and notches. The outline is units' (the specification's section 2), so bays would have to be made
   there.
7. The bed of the nerve fibre layer is still round 1's: long parallel capillaries along the fibres, joined
   at their ends only, which stripe the superficial slab.

*The trees (not this prototype's):* two to three times as many bright lines of middle width in the
superficial slab as in a real scan, straight and aimed at the fovea (23 vessels of 20 um and more enter a
3 mm field where a real macula has seven to nine pairs: coordinator's note of 15:04); arteries that run side
by side at 0.15 mm; the calibres of the drawn vessels.

*The renderer (not this prototype's):* clean bright lines on black in the deep slab where a real one is dots
and short dashes in a haze; capillaries of one width; thin crisp lines in the PLEX superficial slab where the
real one is soft and broad; a vessel goes into a slab by the label of its bed, so the single sheet of
capillaries near the fovea cannot fall into the superficial slab as it does on a device, which is part of
why a real deep hollow is wide and soft.

## 8. Not done, and known faults of what is delivered

1. **Flow** (judge's fault 3): F4, F5 and F8 are missed and the solve needs more pressure at the arterial
   roots than the tree has, as in v1 and in every round 2 design (section 6, C1 and C2). Nothing of the
   specification's places, pathways, ties and lumens (5.1 to 5.3) is in the prototype; two cheap changes of
   the places were tried and did not hold on a second eye (log, 17:22).
2. **The bed of the nerve fibre layer is not the specification's rule 3.6** (coordinator's notes of 13:45,
   16:39 and 16:43, which made it part of this stage's repairs): sheets by thickness of the layer, joins between neighbours, links to
   the superficial bed along a capillary, ends before the wall of a drawn vessel are not built. Two numbers
   of round 1's rule were changed (length range, number). It is exempt from the removal of vessels on no
   way, so a capillary of it can be without a way where the saved edge cuts it. What the missing rule
   costs, by the judge's count of crossings at one depth: 142 +- 52 times per 3 mm field a lumen of this
   bed passes through another lumen (v1: 166), 87 of them through a drawn artery and 26 through a drawn
   vein (the specification's rule ends a capillary 4 um before such a wall), 20 through another capillary
   of the bed and 9 through one of the superficial bed. And its reach is 0.85 mm (item 6).
3. **B5, the loop of the intermediate bed**: 7,469 um2 in the mean of the eight eyes, 38 % over the published
   area (sprouts 8,001; the deep and the superficial loop are inside the 25 %). With this growth the loop
   area times the square of the length is the same whatever the knobs (log, 17:10): a net that is one plane
   in plan cannot have the published loop at the published length; the two planes of v1 had it in
   projection only, with the faults that the judge found.
4. **B1**: the superficial bed holds together a little less than in v1 on the eight eyes (0.948 against
   0.956; the dip of its length round the zone, section 0, item 3) and as in v1 on unseen eyes (0.944 on
   six; v1 0.929 to 0.942 on four): under the mark of 0.95 in both. What falls off lies behind an artery
   that leaves the field. Two rules for it were tried and set aside (section 0).
5. **B10, number (1)**: the intermediate bed is not the steepest of the three, neither in the parafoveal ring
   (17.1 degrees; the superficial sheet, which dives along the foveal slope, 22.1) nor at 2 mm nasal (13.7
   against 16.0: the superficial sheet is lowered under every drawn vessel). 9 to 21 % of its length (mean
   15 %) lies above z_ipl_inl - 9 um, the slab border of one instrument preset (v1: 25 %; sprouts 1.5 %): the
   upper level of a bed that uses the thickness the layer model gives it.
6. **Reach**: no strict bound of growth is stated below the 1.0 mm that is built, and the room to spare is
   thin. Measured (section 6, A3; 17 builds of 11 eyes with a halo of 0.8, 0.6, 0.3 mm or none): the
   farthest piece or lumen that changes lies 0.87 mm from the edge of a built box for the grown beds (the
   deep bed of eye 6007: 70 pieces and 55 lumens, the last bed in the chain of superficial, intermediate and
   deep growth, removal and ways) and 0.85 mm for the nerve fibre bed (eye 6003; v1 0.93). The judge found
   0.80 and 0.93 mm for v1 in 30 builds: the reach is where it was, and the first seven builds of this
   stage had shown 0.72 and 0.60 mm, so more builds may find more. What holds the delivery is A1 (in 36
   comparisons of two full builds no piece of what is saved differs) and the other side of the test: built
   with more tissue (halo 1.2 mm), each of the eight delivered 3 mm fields is the delivered build piece for
   piece, lumen for lumen and label for label, in the field proper and in what is saved (`work/reach2.sh`;
   12 to 13 s a field). So nothing of what is delivered depends on where the built box ends. A caller who
   wants more room builds with `halo=1.2`. Bounded by their rules are the removal
   (0.5 mm), a way (0.30 mm) and a capillary of the nerve fibre bed (0.35 mm from its seed, a join within
   0.09 mm); a dead branch wider than 0.5 mm would be left standing, which did not happen in what is saved
   in any field built.
7. **Lumens through lumens off the drawn vessels** (judge's faults 8 and 11). Better: no lumen of the
   intermediate bed runs through one of the deep bed (v1: 10.6 per field). Worse: lumens of the superficial
   and of the intermediate bed pass through each other 8.9 times per field (2 to 16; v1: 3.9), all of them
   within 0.5 mm of the foveal centre, where the intermediate bed now begins 2 um of inner retina beyond the
   critical thickness (v1: 12) and the two sheets are a lumen apart; the price of an intermediate zone of
   the published width, not repaired. As before: a capillary of a bed against a vessel between beds (16.8 /
   33.2 / 24.9 per field for the three beds; v1 15.9 / 46.8 / 25.5), and what every design inherits from
   units.
8. **Behind the ring, the first 60 um**: by the one code for tracings and networks (`measure/ringdir.py`) the
   vessels there run round more than in the tracings (cos^2 to the direction away from the zone 0.243
   against 0.335 +- 0.052; v1 0.304), while the judge's band at 10 to 30 um is at 0.43 (about 0.4 asked; v1
   0.65). The two codes do not agree on what the first 60 um are and I did not find out why (the drawing of
   9.9 um per pixel smears the ring's own line into the band; untested). From 60 um on the network is at
   the tracings' level.
9. **The rule for thin twigs**: T6+T3@20 is withdrawn (note of 15:04); T6@20 was not built; the function
   through which every drawn piece passes (`field.drawn_pieces`) is the identity.
10. **Looks**: three rounds on eyes 6001 and 6002 only; the delivered eyes 6001 to 6004 were rendered once at
   the end. The probe of the note of 14:21 (the picture without drawn vessels under 15 or 20 um and without
   the nerve fibre bed) was made for eye 6001 only and at the end: no round of looks was steered by it.
   B1 fell with the dip of the superficial length (section 0, item 3) and the final run was not repeated
   without it.
11. **Three short experiments at the end, not in the delivery** (`work/last_exp.sh`, two eyes each, one
    parameter changed, judge's code; `measured/last_experiments.json`; log, 18:24). They say what the three
    things that got worse since v1 would cost to take back.
    - The intermediate bed beginning 7 um beyond the critical thickness (delivered 2; v1 12): lumens of the
      superficial and the intermediate bed through each other 14 -> 9 and 16 -> 8 per field (eyes 6002,
      6003); largest circle of the intermediate zone 729 -> 765 and 648 -> 698 um (published 522 +- 120).
      Half of the overlaps for 35 to 50 um of zone.
    - Vessels that leave the ring at 20 to 60 degrees (delivered 35 to 70): the judge's band at 10 to 30 um
      0.34 -> 0.37 and 0.30 -> 0.39 (eyes 6004, 6006); the tracing code at 15 to 60 um 0.19 -> 0.24 and
      0.20 -> 0.20. The lean is not what makes the first 60 um run round by the tracing code.
    - The dip of the superficial length at 9 % (delivered 17 %; v1 none): B1 0.919 -> 0.927 in eye 6004
      (0.964 without any dip) and 0.916 -> 0.919 in eye 6008, with half of the hump back (eye 6004: 28.3
      mm/mm2 at 500 to 600 um against 25.0). What B1 lost in eye 6004 is one bridge of the bed that goes at
      a small dip already; there is no middle value that keeps both.
12. Passed on unverified: the deep-slab numbers of the coordinator's note of 16:39 and my own application of
    the continuity measures to the deep slab (section 7); the count of bright centres (the sprouts
    designer's counter); the first builders' numbers on tracings (`measure/ringdir.py`), which the judge did
    not repeat and which this stage only ran again on the new networks; my reading of the judge's flow solve
    by shares of dissipation (section 6, flow diagnosis) and the counts of places and ways
    (`measured/places_and_ways_note_1421.json`). Verified by others, by the coordinator's notes of 15:04 and
    16:43: the twig experiment and the answer of the continuity experiment; the four layout measures "stand
    as measured".
