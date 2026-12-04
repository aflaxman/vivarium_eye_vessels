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
