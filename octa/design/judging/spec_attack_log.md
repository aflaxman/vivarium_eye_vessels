# Running log: attack on capillaries_spec.md

Kept while working, newest entry last. Each entry: what I suspected (hypothesis), what I ran or
read, what came out, and what it means for the specification. Scripts and outputs are in
`judging/attack_work/`. The findings themselves, ordered by severity, are in
`judging/spec_attack.md`.

## 0. Start (3 December 2026)

Read the whole specification once (1,308 lines). First list of suspicions, before any check;
each gets a number so that later entries can say what became of it.

- S1  `check_field` (1.1): can the five standard fields and a 12 mm field lie inside the
      engine's fine ellipse less 0.2 mm, once margin 0.4 and halo 1.1 are added?
- S2  5.1, item 4: `network` raises when a place finds no capillary within 0.12 mm, but a place
      exists wherever g_b >= 0.5 and L_b >= 1.5 mm/mm2. In a thin bed (end of the intermediate
      bed, far periphery) the cells are wider than 0.24 mm, so some place must miss.
- S3  5.2: the order of the ties is circular (draining ties of bed 2 need the trunks of
      collecting venules, which need the venous pathways, which the draining ties extend).
- S4  2.2 + 3.1/3.2: units' fill-in of the beds (8 % of the plateau at the edge of the zone)
      fed into growth's hard-core generator, which cannot make a bed thinner than a 0.12 mm gap
      except by deleting cells. What does the first 200 um outside the ring look like, and is
      B1/B2 met?
- S5  5.1: places exist only where g_b >= 0.5, that is some distance outside the ring. Then the
      terminal ring is a peninsula without a place: slow flow, dim ring.
- S6  3.2, step 3: sleeves made of empty cells leave a border capillary parallel to every kept
      vessel on both sides (7 um from a vein). Look, and I1/I2 where the bed is thin (the gap of
      the hard core, not the clearance, sets the width there).
- S7  3.1, step 1: 8 candidates per cell cannot be supplied by a 23 um lattice above about
      273 cells/mm2 (L about 32 mm/mm2); dense eyes and dense patches saturate.
- S8  5.2: ties and terminal arterioles are straight vessels of up to 0.30 mm lying in the
      plane of a bed (after a short descent): straight spokes again, and they cross capillaries
      of the same depth without joining.
- S9  5.4: venous pressure imposed at each venous tie root from nominal tree flows. If the
      pressure differs between neighbouring roots by as much as a capillary path costs, flow
      runs from vein to vein (F8) and F4/F5 cannot be met.
- S10 5.4/3.2 step 8: a part removed in a field has its demand already in the tree flows of the
      plan, so F1 (exact balance at arterial nodes) and removal contradict each other.
- S11 1.2 rule 1 / test 35: byte-identical files need a JSON without time stamp; what does
      `provenance` hold?
- S12 3.1, step 5: the reach of the hard core after two passes is more than two gaps.
- S13 Engine names the spec relies on: `fine_axes`, `faz_radius`, `faz_radius_sd`,
      `avascular_zone_radius`, `state["mesh"]["weight"]`, `["is_disc"]`, `plexus.anatomy`.
- S14 2.2 bed 0: sheets change number at 62 and 125 um of nerve fibre layer; what happens to a
      capillary that crosses such a contour?
- S15 Instrument interface: does the format give the instrument what physics/design.md asks?
- S16 7: "capillary" = lumen under 10 um, while roles 3 and 8 have 9.8 um with a spread: half
      of them change class by a hashed number.


## 1. S13 and S11: the engine names the specification relies on (read `retina/plexus.py`, `network.py`, `geometry.py`)

- `fine_axes` = (11.2, 8.8) mm, semi-axes of an ellipse centred on the fovea: exists.
  `faz_radius` 0.42 and `faz_radius_sd` 0.12: exist. `avascular_zone_radius(anat, theta)`:
  public, documented. `state["mesh"]["weight"]`, `["is_disc"]`: exist (private today).
  `anatomy(rng, p)` is the first thing `_init_state` draws: `eye_anatomy(seed)` can be made.
- The node table holds a vessel when its flow is at least `q_min` = 0.07 mm2 (8.6 um at
  average calibre); lumen = 23.5 um (flow / 0.485)^0.519 below the twig anchor, so 0.205 mm2
  is 15.0 um: the specification's number checks.
- `network.provenance` has no time stamp, so byte-identical JSON is possible. S11: no fault.
- Outcome: S13 no fault, S11 no fault.

## 2. S1: `check_field` against the fields that are asked for (ran `attack_work/s1_fields.py`)

Hypothesis: with margin 0.4 and halo 1.1 inside the fine ellipse less 0.2 mm, large and
eccentric fields are refused.
Result (worst corner of field + margin + halo in units of the ellipse (11.0, 8.6); above 1 is
refused):

| Field | field | + margin | + margin + halo | |
|---|---|---|---|---|
| 3 mm at the fovea | 0.22 | 0.28 | 0.44 | accepted |
| 6 mm at the fovea | 0.44 | 0.50 | 0.66 | accepted |
| 4.5 mm at the disc of seed 57 | 0.72 | 0.78 | 0.93 | accepted |
| 3 mm at (-4.24, 4.24), the standard temporal field of all three designs | 0.85 | 0.91 | 1.07 | **refused** |
| 12 mm at the fovea (run by the engineering judge in all three; costed in section 9) | 0.89 | 0.95 | 1.11 | **refused** |
| 12 mm centred between fovea and disc | | | 1.27 | **refused** |
| 6 mm at the disc | | | 1.02 | **refused** |

The largest field centred on the fovea that passes is 10.55 mm. Outcome: **S1 confirmed.**
The specification costs a 12 mm field (section 9, risk 9) and its own rule refuses it, and
one of the five standard fields cannot be built.

## 3. Read the judges and the instrument design; a find on the way (S15)

Read `engineering.md` and `anatomy.md` in full, `spec_log.md`, sections 1 to 7 of
`physics/design.md`, the instrument's `LayerModel`, the tile maker's `panel_work/LOG.md`.
- The tile maker measured (its H7) that with units' layer files the Zeiss rule
  0.7 x (RPE - 110 um) puts 78 to 89 % of the *deep* bed into the superficial slab. The
  specification takes units' layer model and says "an instrument cuts its slabs between these
  boundaries" but question 4 for the owner only speaks of the intermediate bed. To reproduce
  with the specification's own depth rules (entry 9 below).
- units' `z_rpe` is the depth of Bruch's membrane (`outer_thickness`: "to Bruch's membrane");
  the instrument has RPE (310) and BM (330) as two boundaries and asks for HFL_ONL, ELM, EZ as
  well. The layer file of the format has none of these four.
- The instrument's volume starts 45 um above the ILM and its slabs start at the ILM;
  "vessels above the ILM" is on its list of things to add. 3.4, rule 5, relies on it.

## 4. A1 (S4): units' fill-in of the beds inside growth's generator

Hypothesis: the fill-in constants of 2.2 (bed 1 starts at 8 % of its plateau and fills in over
60 um of thickening) were measured in units' own generator (B2 = 0.85). Growth's generator
cannot make a bed thinner than a 0.12 mm gap except by deleting cells, so the same constants
give another bed.
Rig: `attack_work/speclib.py`, a literal reading of 2.2, 2.4, 3.1 and 3.2 (steps 1 to 5) built
from byte copies of units' `layers.py` and growth's `tissue.py`, with growth's `hard_core`,
`keep_apart` and `foam` copied in. `a1_fovea.py SEED`, eight grown eyes of average calibre
(3001 to 3006, 3011, 4242; the eyes of E5), 3 x 3 mm at the fovea, beds 1 to 3, blind ends
removed as 3.2, step 8. About 9 s an eye.

| Quantity (8 eyes, mean ± SD) | specification as written | target of section 7 |
|---|---|---|
| B1: bed 1 in the 45 um band outside the outline | 31.6 ± 0.9 mm/mm2 | 28 to 37 |
| B2: beds 1 and 2, first 200 um over the plateau at 400 to 1000 um | **0.67 ± 0.10** | 0.78 ± 0.08; quoted as met by units (0.85) |
| the same ratio of the target field itself (2.2) | 0.48 ± 0.07 | - |
| B3: beds 1 and 2 at 300 to 400 um / 400 to 800 um from the centre | 25.6 ± 17.9 / 50.1 ± 6.1 | 35 / 46, ± 20 % |
| centres of cells of bed 1 between 45 and 100 um outside the outline | 1.8 per mm2 (plateau 248) | - |
| terminal ring one closed chain | 8 of 8 eyes | required |

Outcome: the ring rule works on units' outline (good news: that glue holds). But **S4
confirmed** for the fill-in: between the ring and 100 um outside it bed 1 has no cell of its
own, so every cell of the outer row of the ring is one long radial loop of about 100 um
(picture `a1_4242_fovea.png`, beside units' own bed of the same eye, on which the quoted 0.85
was measured). B2 comes out at 0.67, below its tolerance, and `rise_*` are not among the
parameters that work package 11 may calibrate. A control with growth's own fill-in constants
in the same rig gives 0.84.
Two places where the text could not be followed literally (found while writing the rig):
- 3.2, step 1 says "no candidate where L_b is below 0.75 mm/mm2", and `bed_length` is 0 where a
  bed is not. Then no empty cell can stand on the disc or beyond the end of bed 2 (the text
  only says what density an empty place takes at an *inner* edge and in a sleeve), and those
  edges of a bed get no border.
- The table of 2.2 does not take the nerve head out of bed 2; the bullet under it does. No
  radius is given for beds 2 and 3 (bed 1: 0.98 disc radii).

## 5. A2 (S5): is the terminal ring perfused?

Hypothesis: a place exists only where g_b >= 0.5 (5.1, item 2), so the ring and the long loops
behind it hang on the bed as a peninsula and run slowly.
Ran `a2_ring_flow.py SEED spec|anywhere SHARE_I` on the bed 1 of A1 (eyes 4242, 3011, 3001,
3004): lattice of places of 5.1, a place moved onto the nearest capillary, equal inflow at
feeding places, pressure 0 at draining places, lumen 6.5 um, growth's `hemo.py`.

| | 4242 | 3011 | 3001 | 3004 |
|---|---|---|---|---|
| nearest place to the ring (um) | 60 | 85 | 111 | 150 |
| speed in the ring over the plateau (400 to 1000 um outside) | 0.66 | 0.51 | 0.45 | 0.37 |
| ring length below a quarter of the plateau mean | 46 % | 31 % | 39 % | 22 % |
| the loops in the first 50 um behind the ring, speed over plateau | 0.44 | 0.34 | 0.24 | 0.26 |
| signal of the ring over that of plateau capillaries (instrument's flow response, PLEX) | 0.84 | 0.90 | 0.83 | 0.88 |
| the same with a place wherever bed 1 is (30 um from the ring on): ring speed over plateau | 1.03 | 0.66 | 0.69 | 0.37 |

Outcome: **S5 confirmed in size, modest in effect.** The ring runs at 0.4 to 0.7 of the speed
of the bed and comes out 10 to 17 % dimmer; a lattice of 0.25 mm seldom puts a place near
the ring whatever the rule, so the cure is a rule for the ring (a place of its own every so
far along it), not a lower threshold.

A second thing showed in the same runs: SD over mean of speed in the plateau was 1.03 to 1.09,
where the specification expects 0.8. Followed up in A3.

## 6. A3: the author's E10 on the generator of 3.1, and with the "I" pathways of 5.2

Hypothesis 1: the evenness of E10 (0.87 at a pitch of 0.25 mm) was shown on the Voronoi
honeycomb of a jittered lattice; hard-core cells might be less even. Hypothesis 2: 5.2 takes
the bed 1 place away from every feeding cell whose pathway is "I" (21 %), which E10 did not do.
Ran `a3_e10_on_generator.py`: E10's own solve and measure (reproduced: 0.864 against its
0.866), three trials each.

| Mesh | pitch | every feeding cell has its place | 21 % of feeding cells without one |
|---|---|---|---|
| jittered lattice (E10) | 0.25 | 0.86, 6.4 % slow | 0.98, 9.8 % slow |
| generator of 3.1, uniform | 0.25 | 0.87, 6.7 % | 0.98, 9.4 % |
| generator of 3.1, density noise 0.10 | 0.25 | 0.87, 6.4 % | 0.98, 9.8 % |
| jittered lattice (E10) | 0.18 | 0.77, 6.5 % | 0.89, 9.5 % |
| generator of 3.1, uniform | 0.18 | 0.78, 6.2 % | 0.90, 10.2 % |

(SD over mean of capillary speed per vessel; share of length below a tenth of the mean.)
Outcome: **hypothesis 1 refuted** (good news: the generator is as even as E10's mesh, density
noise does not hurt, and the generator delivers 26.2 mm/mm2 for a target of 26: `foam_length`
holds). **Hypothesis 2 confirmed**: with the "I" pathways as specified the superficial bed is
back at 0.98 and 9 to 10 % slow, the level of places at random (1.06, 8.6 %); targets F4
(0.90) and F5 (6 %) are then missed in bed 1 before real ties, three beds and venous pressures
have had their say. The kind is drawn per pathway, so the missing places come in groups,
which is worse than this test.

## 7. B1 (S6): the capillary-free zone made of empty cells, on the kept vessels of real eyes

Hypothesis: the three kinds of places of 3.2, step 3, leave a border capillary beside every
kept vessel, and for veins the "clearance of 7 um" of units turns into something else.
Ran `b1_sleeve.py SEED 2.3 spec|arteries` on the eight eyes: bed 1 with sleeves on a built
region of 4.6 mm at the fovea, judged on the central 3 x 3 mm; places of bed 1 by 5.1 (lattice
0.25 mm, g_1 >= 0.5, kind 0 or 2, 21 % of feeding cells of kind "I"). Pictures:
`b1_4242_sleeves.png`.

| 8 eyes, central 3 x 3 mm, mean ± SD | as specified | sleeves beside arteries only |
|---|---|---|
| beside kept arteries of 20-30 / 30-45 / 45-70 um: capillary length within 20 um of the wall over the plateau (I1) | 0.05 / 0.03 / 0.08 | 0.04 / 0.01 / 0.03 |
| width of the zone by missing length, same classes (I2) | 32 / 35 / 38 um | 35 / 39 / 42 um |
| beside pathway vessels (I3): within 20 um over plateau | 0.99 (arteries), 1.04 (veins) | the same |
| beside kept veins of 15-20 / 20-30 / 30-45 / 45-70 um: distance from the wall to half of the plateau | **17 / 15 / 15 / 13 um** | 0 / 0 / 0 / 0 |
| the same veins: peak of capillary length beside them (a capillary that runs along the vein) | 1.3 to 1.65 times the plateau at 25 to 31 um | none |
| share of the capillary length of bed 1 that is border capillary along a kept vessel | **34 ± 3 %** | 18 ± 2 % |
| connected parts of bed 1 with capillaries in the field | **33 ± 4** (16 of them with 1 mm or more) | 3.9 ± 1.0 |
| share of the bed in its largest part | 0.57 ± 0.13 (0.36 to 0.75) | 0.99 |
| parts wholly inside the built region without a feeding or without a draining place: share of the length of bed 1 (what 3.2, step 8, takes out) | **8.8 ± 1.6 %** (about 3 % of all beds; target H3: 0.5 %) | 0.5 ± 0.4 % |
| lattice cells of bed 1 whose point lies in a sleeve, so that the place does not exist | 27 ± 3 % | 18 ± 3 % |
| existing places with no capillary within 0.12 mm, inside field and margin | 1 eye of 8 (eye 3002, a place of kind 2 between two vessels) | 1 of 8 |

Outcomes.
- **Beside arteries the new sleeve does what it should** (I1, I2, I3 met on eight eyes). The
  author's reasoning about where the border falls holds.
- **Beside veins it makes a zone that the research table says is not there** (row 31: "none
  prominent"; the anatomy judge found 0 um in all three designs under 45 um): half of the
  plateau only 13 to 17 um from the wall, and a capillary along both sides of every kept vein.
  Read in `units/proto/field.py`: units' `vein_clearance_um` keeps *junctions* 7 um off a vein
  whose lumen reaches the sheet; capillaries still pass under it and enter it. Here the same
  number became a wall of empty cells with a band of 2 (R + 7) + 12 um without centres.
- **The walls cut the superficial bed into about 33 pieces per field** (one for nearly every
  crossing of a kept artery and a kept vein: 20.5 per field by E5), because a strip of
  never-thinned empty cells runs along every kept vessel and no capillary joins bed 1 to bed 2
  (5.2, item 7). A piece below about 0.3 mm2 seldom holds both a feeding and a draining place.
  Rule 8 then takes 9 % of the superficial bed out: holes between the vessels of a macular
  field. Section 7 has no target for kept veins and none for how many parts a bed may have.
- With sleeves beside arteries only (a tree cannot enclose anything) the bed is one piece
  again; that is the remedy to propose.
- `network` would raise in one macular field of eight (5.1, item 4), because a place may
  stand where no centre may (kind 2) and the nearest capillary can then be farther than
  0.12 mm. To test where vessels are wide (disc) and where a bed is thin (entry 8).

## 8. C1, C2 (S2 and a new find): where the deep and the intermediate bed exist

C1 (`c1_places_far.py 4242 -4.24 4.24 3.0`, the standard temporal field): hypothesis S2, a
place in a thin bed finds no capillary within 0.12 mm. Result: bed 1: 1 of 178 places misses
(a place of kind 2); bed 2: 3 of 201 miss, all where its target is 4 to 5 mm/mm2; bed 3: none
of 178. So `network` raises in this field (5.1, item 4), by four places. **S2 confirmed** as
a blocker of single fields, small in number.
The surprise in the same output: of 364 lattice cells of the deep bed only 178 had a place,
because by the table of 2.2 the deep bed "exists where inner_um >= t_crit + 32" and the inner
retina of the layer model is thinner than that over half of this field.

C2 (`c2_thin_retina.py`): the table of 2.2 read at every place, as it is written.

| Eye | deep bed absent, share of the fine retina beyond 1.5 mm | absent from | in the temporal field | intermediate bed absent inside its ellipse |
|---|---|---|---|---|
| average traits (t_crit 67 um) | 54 % | 5.8 mm | 59 % | 7 % |
| eight grown eyes (t_crit 62 to 85) | 43 to 71 % | 3.8 to 6.9 mm | 17 to 96 % | 0 to 39 % |
| t_crit + 2 SD (85 um) | 70 % | 3.7 mm | 98 % | 36 % |
| the same with layers - 2 SD | 77 % | 2.9 mm (10 % of a 6 mm macular field) | 100 % | 51 % |

Inner retina of the layer model on the temporal meridian: 187, 151, 127, 115, 107, 98, 89,
80 um at 1 to 8 mm. Read in `units/proto/field.py` (lines 156, 556, 611): units keeps a bed
out *inside a closed contour about the fovea* (`outline(eye, seed, icp_from_um, ...)`), and
far from the fovea its rules of the slope are switched off by `far_from_fovea`. The
specification kept that switch for g_b and for the depths but wrote the edge itself as a
condition on thickness at every place. Outcome: **a new fault, large**: as written the deep
bed, which Lavia 2020 has at 0.83 of its plateau at 8 mm, ends at 4 to 7 mm.

A second transfer error, found reading the same lines: units' `rise` is "the share of the
*points* of a bed that exist" and multiplies points per area (`_piecewise(...) ** 2 *
rise(...)`), so its factor on length is the square root. The table of 2.2 puts g_b on the
length. A1 again with the fill-in on cells: B2 = 0.74 ± 0.10 (on length, as written:
0.67 ± 0.10; units' own generator: 0.85).

## 9. C3 and A4 (S3, S8, S9): the plan of an eye on real node tables

`c3_plan.py SEED` (eyes 4242, 3011, 3001, 3004; within 3.2 mm of the fovea): the cut, the
pathways and their names, the lattice of 5.1, ties by 5.2 (nearest piece, pathway preferred up
to 1.5 times as far, tip 40 um nearer), venous kinds, collecting venules, the demand of 5.4,
and tree pressures from the flows of the node table scaled to the blood flow of the eye.

| | 4242 | 3011 | 3001 | 3004 |
|---|---|---|---|---|
| feeding cells without an arterial piece within 0.30 mm | 0 % | 0.4 % | 0 % | 0 % |
| feeding tie: length, median / 90th percentile (um) | 77 / 167 | 79 / 185 | 79 / 196 | 73 / 184 |
| ties on kept vessels (each a pathway of its own) | 27 % | 34 % | 31 % | 36 % |
| arterial pathways (twig subtrees) that no feeding cell chose | 32 % | 31 % | 33 % | 39 % |
| arterial / venous tips with no tie within 30 um (5.2, item 6 gives each a tie) | 63 / 54 % | 60 / 61 % | 59 / 49 % | 60 / 50 % |
| length of such a tie, median / 90th percentile (um) | 161 / 216 | 163 / 208 | 158 / 211 | 155 / 203 |
| ties of the lattice, feeding + draining of beds 1 and 2 (mm/mm2) | 2.21 | 2.37 | 2.34 | 2.21 |
| extra ties of the tips (mm/mm2) | 1.35 | 1.30 | 1.07 | 1.23 |
| site names used by an arterial and by a venous pathway | 22 | 25 | 30 | 36 |
| demand of a feeding cell, within 0.75 / 0.75 to 1.5 / 1.5 to 3 mm (pL/s) | 351 / 465 / 333 | 351 / 454 / 317 | 418 / 500 / 355 | 375 / 413 / 306 |
| feet of collecting venules per mm2, ring 0.5 to 1.4 mm (target E4: 3 to 5) | 3.7 | 2.6 | 3.9 | 2.4 |
| pressure of the arterial tree at feeding roots, median (mmHg) | 48 | 47 | 46 | 52 |
| pressure of the venous tree at draining roots, median | 28 | 33 | 28 | 24 |
| what the trees leave between neighbouring roots: 5th percentile / median (mmHg) | 6 / 21 | -0.5 / 14 | 3 / 18 | 14 / 29 |
| a draining root and its four nearest: range of venous pressure, median / 90th percentile | 5.4 / 8.0 | 7.5 / 12.3 | 6.2 / 9.9 | 3.4 / 5.2 |

Outcomes.
- The lattice finds a vessel nearly everywhere and ties are short (good news; S8 only partly
  confirmed: the ties of the lattice are 75 to 80 um in the median, not 140 as E11 guessed).
- **New**: three fifths of all tips are bare after the lattice has chosen, so item 6 of 5.2 adds
  about 4.5 arterial and 4 venous ties per mm2, each a straight vessel of 10 to 12 um and 160 um
  (median) to a place that already has a tie. They are half as much length again as all ties
  of the lattice. Nobody has drawn them.
- The demand of a feeding cell is as the author says (330 to 500 pL/s), so F3 is within reach
  at 0.25 mm; my doubt about it is withdrawn.
- A site names an arterial and a venous pathway at once 22 to 36 times per eye: the name
  needs the type of the vessel.
- The trees leave 14 to 29 mmHg (median) for the beds, and in eye 3011 less than 15 mmHg at
  55 % of the places and less than nothing at 5 %: there the arterial pressure of the table
  lies below the pressure of the bed it feeds.
- **S3 confirmed by reading**: item 2 of the ties needs the trunks of collecting venules, which
  item 3 makes from pathways that item 2 creates.

A4 (`a4_venous_pressure.py`): the measured spread of venous pressure between neighbouring roots
put on the draining places of the synthetic bed of A3 (independent normal numbers, SD 1 to
3.2 mmHg; 121 pL/s per feeding place; the bed itself takes 12.3 mmHg from feeding place to
draining place). SD over mean of speed: 0.87 (one pressure), 0.89 (SD 2.1 mmHg), 0.92 (3.2);
no draining place gives blood to the bed. Outcome: **S9 refuted.** The venous boundary
condition does not spoil the lattice.

## 10. F1 (S7, S12): what the generator delivers, thin to dense

`f1_saturation.py`: uniform targets from 2 to 60 mm/mm2, central 2 x 2 mm.
- Dense: made over target 0.99 to 1.02 from 11 to 44 mm/mm2, 0.98 at 52, 0.97 at 60.
  **S7 refuted**: the 23 um lattice does not saturate in the range that eyes need.
- Thin: 5 to 9 mm/mm2 come out 5 % long and still closed (all junctions three-way); at
  3.7 mm/mm2 (the target where bed 2 is cut off at e = 0.93) the limit of 0.5 mm leaves 1.8
  mm/mm2 with half of its junctions two-way; at 2 nothing is left (without the limit: 3.8
  and 2.1). So the limit bites below about 4.5, not below 9 as 3.1, step 5 says.
- Lattice places farther than 0.12 mm from any capillary: 0 % from 11 mm/mm2 up, 0.3 % at 9,
  1.8 % at 7, 12 % at 5, 65 % at 3.7. Bed 2 has 9 to 3.7 mm/mm2 between e = 0.70 and 0.93.
- Disc fields (`c1_places_far.py` on the discs of eyes 4242 and 3011): 3 and 6 places without a
  capillary in reach (bed 1: places of kind 2 between wide vessels, one 0.65 mm from the
  nearest capillary; bed 2: where its target is 6.5 to 7.2 mm/mm2).
  So `network` raises in the temporal field, in both disc fields and in one macular field of
  eight. **S2 confirmed as a blocker.**
- S12 (reach of the hard core is three to four gaps, not two): true by reading the rule, but
  without consequence, because the built region already lies 1.1 mm beyond what is saved.

## 11. G1 (S15): layer file against the slab rules of the presets; drawn vessels against rule 5

`g1_depth.py`, four eyes, depths of 2.2.
- Zeiss rule, cut at 0.7 x (RPE - 110 um): with the `z_rpe` of the layer file (which 2.1
  defines as Bruch's membrane) the deep bed lies in the *superficial* slab on 78 to 88 % of a
  3 mm field at the fovea and 59 to 69 % of a 6 mm field (the tile maker's 78 to 89 %,
  reproduced). With an RPE 20 um above Bruch's membrane, as the instrument has it: 22 to 25 %
  and 5 to 6 %, and the bed lies 10 um below the cut in the median (gate 6.3 um, bed noise 2
  um). Triton: bed 2 wholly in the superficial slab, bed 3 in the deep one. AngioVue: beds 2
  and 3 in the deep slab.
- Single drawn vessels by rule 2 of 3.4: in the temporal field 12 to 23 % of the drawn length
  (18 to 38 % of the kept length) has its lower wall below z_inl_opl - 6 um; after the lift of
  rule 5, 11 to 15 % (18 to 24 % of kept) has lumen above the ILM. Macular fields: 0 to 0.3 %.
  The instrument's slabs start at the ILM and "vessels above the ILM" is on its list of
  things to add.

## 12. Smaller checks, each run once

- **H1** (`h1_solve_cost.py`): the solve of 5.4 with every node of every 10 um piece as an
  unknown, as the text has it, against junctions only. Three beds of 26 mm/mm2 on 9 x 9 mm (the
  built region of a 6 mm field): 716,000 unknowns, 1.6 s, peak 660 MB; junctions only: 87,000,
  0.3 s, 383 MB. At 15 x 15 mm (12 mm field) that is about 2 million unknowns and 1.3 to 1.5 GB,
  over the "under 1 GB" of section 9. Not a fault of the method, a sentence missing.
- **K1** (`k1_courses.py`): step 9 of 3.2 on the honeycomb: length over chord 1.03 (1.05 once
  a tenth of the length is out and some vessels have a bend); target A7 "at least 1.10, met by
  units (1.12)". Units' vessels run through several mesh points; here a vessel is one edge.
- **K2** (same script): terminal arterioles of the deep bed by 5.2, item 5: 25 per mm2 (225
  in a 3 mm field), 3.1 on one diving arteriole (up to 5), 139 um long in the plane (median;
  198 at the 90th percentile), of which 64 um run level at the depth of the deep bed:
  3.4 mm/mm2 of straight arteriole of 8.4 um against 21.7 mm/mm2 of deep capillary.
- **K3** (`k3_misc.py`): a pathway whose name hangs on "main course" (a fork before the first
  node with a site): 4 to 6 of 3,600 per eye, none with two equal children. Veins beside
  arteries (rule 4 of 3.4): 14 to 19 % of vein length within 30 um of an arterial wall, lowered
  by 0 to 2.5 um in the median: harmless. A whole eye: 61,700 rows, 3.4 m of vessel, 317,000
  pieces of 12 um: the plan is cheap.
- **K4**: parts of bed 1 that rule 8 takes out: 19 to 36 per built region, 0.2 mm across in the
  median; in 3 of 8 eyes one is longer than 0.8 mm (up to 1.03 mm), which is the halo less the
  0.3 mm rim: such a part is "wholly inside" in one field and not in another. And 7 feeding
  places of bed 1 per 3 mm field (of 43) lie in removed parts: their demand is already in the
  tree flows of the plan, so F1 cannot be exact.
- **K5**: 4.5 mm disc fields: nerve fibre layer up to 377 to 442 um; the deep bed lies deeper
  than 205 um (the bottom of the instrument's inner volume) on 15 to 21 % of the field, the
  superficial bed on 4 to 7 %. Sheets of bed 0 step by 15 um where the layer passes 62 um and by
  14 and 29 um where it passes 125 um.
- **K6**: rule 2 of 3.4 has "large = 1 on the disc": 16 to 23 vessels thinner than 60 um cross
  the edge of the disc in each eye, and their depth steps there by 118 to 151 um in the median
  (up to 252 um), between two neighbouring pieces.
- **G2, G3**: the ring outline may reach 0.93 of the engine's zone, channels 0.90. Eye 3003
  (t_crit 84.5 um): outline at the cap on 31 % of its length, 0.14 mm of drawn vessel inside
  it, up to 29 um. Over 300 eyes that are not grown (zone area 0.269 ± 0.101 mm2, as the
  specification says): the outline reaches beyond 0.90 somewhere in 23 % of eyes, sits at the
  cap somewhere in 13 %.
- **T20** (`t20_caliber.py`): seed 57 grown with `eye_caliber_sd` 0 and 0.2: 60,195 and 60,196
  rows (the geometry inserts another number of nodes); the same sites are drawn. Test 20
  cannot compare flags row by row.

## 13. Found by reading alone (no run)

- 5.2: draining ties of bed 2 (item 2) need the trunks of collecting venules (item 3), which
  need "every venous pathway", which includes the pathways that item 2 makes on kept veins.
  A pathway made by a tie on a kept vessel draws its kind by hash, though the tie that made it
  already says which bed it serves. "The tip" and "the nearest piece of its pathway" have no
  meaning for such a pathway. An "SI" cell whose place of bed 1 does not exist (27 % of cells)
  has no rule for its diving arteriole.
- 5.1, item 2 asks the plan for the kind of a place by 3.2, step 3, which needs the sleeves and
  f, which needs the depth of drawn vessels (3.4): work package 7 before 8 and 9, and `wiring`
  importing from `capillaries`, which imports the plan.
- `Layers(seed, anat, params)` cannot know R_0 = `state["params"]["faz_radius"]` nor
  `faz_radius_sd`; neither is in `anat`.
- 3.6, item 7: no reach for the link of bed 0 to "the nearest capillary of bed 1"; on the nerve
  head "an end is tied to the nearest drawn vessel" with no role, lumen, reach or boundary
  condition of the flow, and no feeding cell exists there to carry the demand of the nerve head.
- 1.1 and 6.3: a change of a field (a hole in a bed) "is asked for through the fields of 3.1",
  but `network` and `eye_plan` take dictionaries of numbers and build `Layers` themselves;
  test 40 (a hole in bed 3, network unchanged elsewhere) and test 41a (`network` raises when a
  density field empties a bed about a place) want opposite things of the same act.
- Test 38 pins "the hash of the rounded tables": the engineering judge measured flows that
  differ by up to 1e-9 between numpy's code paths, so a rounded value flips somewhere among
  10^5 and the hash differs although nothing is wrong.
- Tests "on the test field" (1.2 mm at the fovea): no bed 0 (the layer is under 17.9 um
  there), no disc, no thin bed, no vessel near the limits of rule 5, often no kept artery of
  20 um: tests 32, 33, 36, 41b pass empty there.
- The square lattice of places with a jitter of 0.2 pitch keeps 66 % (all cells) to 82 %
  (feeding cells alone) of the intensity of its first Bragg peak (2 J1(ka) / (ka) squared):
  ties and terminal arterioles repeat with the period of the lattice.

## 14. What became of the first list

S1 confirmed. S2 confirmed (blocker). S3 confirmed by reading. S4 confirmed, and traced to a
transfer error (share of points taken as share of length). S5 confirmed, modest. S6 confirmed
for veins, refuted for arteries. S7 refuted. S8 partly (lattice ties are short; tip ties and
terminal arterioles are the straight spokes). S9 refuted. S10 confirmed (7 places per field).
S11 no fault. S12 true, harmless. S13 no fault but for `Layers`. S14 confirmed (steps of 15 to
29 um). S15 confirmed (Zeiss, RPE, vessels above the ILM, depth near the disc). S16 stands,
minor. New on the way: beds 2 and 3 by thickness at every place (entry 8), "I" pathways
against the lattice (entry 6), vessels inside the ring (entry 12), tortuosity, the step at the
disc edge, test 20.

The report: `judging/spec_attack.md`.

## 15. R1: one look through the instrument

Hypothesis: the corridors beside kept veins and the row of long loops behind the ring are
seen at the resolution of a device, not only counted.
Ran `r1_render_sleeves.py 4242 spec|arteries`: bed 1 of B1 and the drawn vessels as a network
of the kit's format (capillaries the straight edges, lumen 6.5 um, at the depth of the sheet;
drawn vessels by rule 2 of 3.4; no speeds), through `octa_instrument.render`, preset
triton_3mm, superficial slab, no artifacts, the instrument's own layers with a pit. 5 to 6 s,
600 MB each. Sheet: `attack_work/r1_4242_sleeves_instrument.png`.
Outcome: confirmed. As specified, every kept vessel lies in a black corridor and the bed is
islands between corridors; with sleeves beside arteries only the veins lie in the mesh. The
ring is followed by a palisade of radial loops in both. (Also seen, known already: an even
honeycomb everywhere.) Added to faults 10 and 11 of the report.

A correction made while checking the report against the numbers: the sentence that gave "1.03
to 1.09" for a bed "with both" the I cells and the sleeves was wrong; that run (A2) has the I
cells and no sleeves. The report now says so. And the distance between collecting venules was
run at 0.18 and 0.10 mm before the report quoted it (feet per mm2: 4.1, 2.8, 4.5, 3.4 and
4.1, 3.5, 4.5, 3.4).
