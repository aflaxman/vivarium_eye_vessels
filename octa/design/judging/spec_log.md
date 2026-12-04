# Running log: scoring the blind panel and writing the capillary specification

Kept as the work goes: what I am looking at, what I think may be true (H...), what I ran to
check it (E...), and what came out. Newest entries at the bottom. Times are of this machine.

Files this work writes:
- /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/panel.md (the panel, scored)
- /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec.md (the specification)
- /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_work/ (scripts and their outputs)
- this log

## 02:45  start
Plan: (1) score the panel from the three ratings files and the key; (2) read the three designs
in full, the two judges' reports and the evidence notes; (3) check by small experiments the
points on which the specification has to decide and the evidence is thin; (4) write the
specification. Nothing in the designers' folders or the repository is edited.

## Panel scored (E1)
E1: `spec_work/score_panel.py` joins the three ratings files with the key (64 tiles, 3 raters,
192 scores). Outcome, before reading any reason:
- Every rater separates real from simulated completely: lowest real tile 80 / 68 / 70,
  highest simulated tile 12 / 15 / 12 (raters 1 / 2 / 3). Share scored above 50: real 100 %,
  every design and the stand-in 0 %. No tile is near 50.
- Mean probability of being real: real 89.6; mesh 7.9, units 7.5, growth 6.2, stand-in 4.9.
  So the designs sit 1 to 3 points above a network with no capillary model worth the name.
- The only place where designs differ by more than a point is the deep slab: mesh 10.3,
  units 9.1, growth 7.2, stand-in 4.9. Matched tiles (same eye, device, slab): mesh above
  growth in 12 of 12 deep comparisons, units above growth in 10 of 12, mesh above units in 6
  with 6 ties.
H1 (to check next): these differences are too small and too much tied to "looks" that the
raters scored as families to rank the designs; the reasons the raters wrote say more than the
numbers. To check: read the reasons per tile, and look at the tiles myself with the key open.

## Panel report written
- `panel.md` written (tables made by `spec_work/panel_tables.py` from the scores; prose by me).
- H1 outcome: confirmed. Reading all 192 reasons: the raters name the same faults for every
  simulated tile (trees as smooth tubes, zone without a terminal ring, instrument marks, no
  capillary bed in the superficial slab), and these hold for the stand-in too. What differs by
  design is in the deep slab only: mesh "least regular", units "bright clumps" and "free ends
  crossing without joining" (superficial), growth "asterisk nodes with straight spokes" and
  "islands". The islands are flow (tile maker's H8), not geometry.
- A slip of a rater caught while writing: rater 1 says the real tiles are "24 different eyes";
  the key has 16 (each in both slabs). Not used.
- I looked at the tile maker's four overview sheets and two of the alternative sets with the
  key open (not a rating): real deep slabs show branching stems with side ribs and density
  that varies; none of the designs does. With the deep bed alone in the deep slab, growth's
  stars and units' bright knots stand out even more.

## Reading (designs, judges, research tables)
Read in full: the three design.md, anatomy.md (552 lines), engineering.md, the tile maker's
LOG.md, the verified tables of plexuses and of depth and flow, the checked integration note
(sections 1 to 6), the instrument design (sections 1 to 9), docs/model.md (sections 1 to 5.2,
8 to 10), the kit's interchange.py, the note READ_FIRST_note_for_synthesis.md.

Things that the evidence already decides (no experiment needed):
- randomness, flow solver and boundary conditions: growth (flow of a place the same in every
  field: 99.9 % of segments to 2 %, against 45 % mesh and 66 % units);
- contract of the bed generator: mesh (fields in, bounded reach, no flow in the geometry: a
  lesion stays local, every segment in place from 0.3 mm);
- depth of drawn vessels at crossings and "every drawn terminal is tied": units (0 to 2
  overlapping crossings per field against 4 to 75; 0 to 2 % bare twig ends against 27 to 42 %);
- capillary-free zone: units (empty and flat with calibre).

Things it does not decide, with the hypotheses I will test before writing:
- H2. "units has the most even flow" rests on flows that are not the Poiseuille flows of its
  saved lumens (lumens were set from the flow after one solve). If the flow is solved again
  with the saved lumens, the evenness may be lost, because a wide vessel then takes still
  more. Test: rebuild the boundary conditions of a delivered network from its own flows,
  solve again, compare.
- H3. With growth's boundary conditions, a lumen that follows flow, solved to
  self-consistency, makes speed more even without making geometry depend on flow.
- H4. Which pattern inside the mesh contract gives the least uneven flow at the same length
  per area: honeycomb (growth), merged cells (mesh), two families of trees (units)? The
  prototypes differ in too many other things to tell. Test on a synthetic patch with one
  solver and one set of boundary conditions.
- H5. What flow-driven remodelling buys in growth (it is 79 % of its time and the reason a
  lesion is not local): if the anatomy numbers are the same without it, it can go.
- H6. The cut for the thin drawn twigs: by lumen or by flow, and where. Numbers needed on
  average eyes: crossings, vessels across the 1.2 mm circle, bifurcations, pathways per mm2,
  drawn length left, as a function of the cut.
- H7. Which layer model is nearest to the thickness tables it was fitted to (Najeeb 2022), by
  one code. The anatomy judge measured bed depths, not layers.

## A finding on the way: the repository moved under the prototypes
Setting up E7 (layer models), the layer model of growth failed with `KeyError: 'faz'`. Cause:
the repository was changed today at 01:38 (merge of `vessel_dataset`, commits 5658f0d and
3c41a5f). The private `plexus._faz_outline(q, faz)` that growth calls now takes the whole
anatomy, and the outline has become public: `plexus.avascular_zone_radius(state["anat"],
theta)`, named in the documented interface (`retina/__init__.py`). Consequences:
- the growth prototype no longer runs against the repository as it stands (the engineering
  judge ran it before the merge); this is the fragility that judge named, now happened;
- one of the four interface extensions that all three designs need exists already: the
  specification can name the public function instead of asking for it.
In my copy of the prototype (`spec_work/protos/growth/proto/layers.py`, line 166) the call
passes `{"faz": self.faz}`; nothing else is changed. The copies of mesh and units are byte
for byte the designers' files; that of growth differs from the designer's in this line only
(the designer's folder has one more file, report.py, which is not model code).

## E7 (H7): the three layer models against the sector table they were fitted to
`spec_work/e6_layers_one.py` (one design per process), `e6_compare.py`, numbers in
`e6_result.json`. 40 eyes that nobody grew (seeds 5001 to 5040, landmarks from
`plexus.anatomy`), each layer model as its designer wrote it, sector means over the nine ETDRS
sectors, compared with Najeeb 2022, Table 2 (eyes under 30 y). Centre sector left out of the
summary (the source's segmentation never returns zero there).

| | mesh | units | growth |
|---|---|---|---|
| five layers x eight ring sectors: rms error (um) | 1.89 | 1.56 | 2.72 |
| largest error (um), where | 5.5 (NFL, outer inferior) | 3.8 (NFL, inner nasal) | 7.2 (NFL, outer inferior) |
| NFL alone, rms | 3.2 | 2.1 | 4.5 |
| GCL alone, rms | 1.8 | 1.9 | 3.2 |
| spread between eyes over Najeeb's SD: GCL, IPL, INL, OPL | 0.62, 0.66, 0.64, 0.43 | 0.72, 0.81, 0.75, 0.49 | 0.65, 0.72, 0.65, 0.43 |
| the same, NFL | 1.04 | 1.50 | 0.96 |

Outcome: all three fit within the spread between real eyes (SD 2 to 5 um); units is nearest
and its claim "ring means within 3 um" nearly holds (one sector at 3.8). The fits do not
separate the designs strongly. Together with what the anatomy judge found (bed depths by the
source's own method nearest in units: 67.6 / 113 / 149 against 67 / 115 / 157) and what the
engineering judge asks for (the zone a thing of its own, as in units), the layer model of
units is the one to take. Its NFL varies 1.5 times as much between eyes as measured: to be
turned down (nfl spread 0.10 -> about 0.07, untested).

## E4 (H2, H3, H4): the delivered beds under one physics
`spec_work/e4_common_physics.py`, results `e4_<design>_<eye>.json`. Networks: the 3 mm fields
of eyes 4242 and 3011 that the engineering judge built with the unchanged prototypes. From a
network I take only its vessels that are not rows of the node table, their saved lumens and
the places where they meet drawn arteries and veins. One physics for all: Poiseuille, in vivo
viscosity, flow given where beds meet arteries, pressure zero where they meet veins. Measured
in the central 2.4 mm on vessels between junctions with a saved lumen under 10 um.

Results (each cell: eye 4242 / eye 3011). SD over mean of capillary speed per vessel; in brackets the share of capillary length that runs below a tenth of the mean speed.

| Lumens | mesh | units | growth |
|---|---|---|---|
| as saved by the design, solved again | 1.21 (12 %) / 1.20 (12 %) | 1.49 (15 %) / 1.42 (15 %) | 1.20 (10 %) / 1.16 (10 %) |
| every bed vessel 6.5 um (topology alone) | 1.28 (12 %) / 1.26 (12 %) | 1.37 (13 %) / 1.32 (12 %) | 1.24 (10 %) / 1.18 (8 %) |
| lumen set from flow by the rule of units, flow not solved again | 0.68 (4 %) / 0.70 (4 %) | 0.93 (6 %) / 0.88 (4 %) | 0.86 (4 %) / 0.77 (4 %) |
| the same rule, solved until it stands (40 rounds) | 1.51 (40 %) / 1.68 (42 %) | 2.12 (39 %) / 2.09 (40 %) | 1.63 (34 %) / 1.69 (34 %) |
| cross-section in proportion to flow, not solved again | 0.38 (4 %) / 0.38 (3 %) | 0.54 (7 %) / 0.49 (5 %) | 0.47 (4 %) / 0.40 (4 %) |
| the same, solved until it stands | 2.50 (71 %) / 2.52 (69 %) | 3.74 (65 %) / 3.56 (60 %) | 3.78 (61 %) / 2.94 (60 %) |
| the design's own inflows at its feeding places, saved lumens | 1.15 (12 %) / 1.18 (12 %) | 1.17 (14 %) / 1.19 (14 %) | 1.18 (10 %) / 1.08 (10 %) |

| Topology of the delivered beds (central 2.4 mm) | mesh | units | growth |
|---|---|---|---|
| places where beds meet drawn arteries, per mm2 | 17.5 / 17.9 | 19.8 / 17.6 | 15.7 / 23.1 |
| places where beds meet drawn veins, per mm2 | 10.5 / 11.0 | 21.7 / 20.7 | 11.1 / 9.9 |
| capillary between junctions, um | 68 / 62 | 82 / 82 | 60 / 67 |
| junctions with four or more vessels | 0.08 / 0.07 | 0.50 / 0.50 | 0.13 / 0.18 |
| flow per capillary at one perfusion for all (0.16 uL/min per mm2), 6.5 um lumens, pL/s | 32 / 30 | 15 / 17 | 16 / 19 |
| pressure at the feeding places above the veins, 6.5 um lumens, mmHg | 86 / 80 | 53 / 56 | 49 / 48 |

Outcomes:
- **H4: no pattern is more even than another.** With the same lumen everywhere the three
  topologies give SD over mean 1.2 to 1.4 and 8 to 13 % of the capillary length below a tenth
  of the mean speed. The honeycomb of growth is, if anything, the least uneven; the two
  families of trees of units the most. The measured value is 0.50.
- **H2 confirmed.** The evenness of units (0.87 by the anatomy judge) is a property of how its
  lumens were written, not of its flow: lumens set from the flow of one solve make speed look
  even in any of the three networks (0.68 to 0.93), and the same lumens solved again give 1.4
  to 1.5 in units.
- **H3 refuted.** A lumen that follows flow, solved until flow and lumen agree, concentrates
  the blood: SD over mean 1.5 to 2.1 with the rule of units (it does not settle in 40 rounds),
  2.5 to 3.8 when the cross-section follows flow over the whole range, with a third to two
  thirds of the capillary length below a tenth of the mean speed.
- So neither a pattern nor a lumen rule of the prototypes cures the uneven flow. What all
  three share is the wiring: beds meet the trees at 15 to 23 + 10 to 22 places per mm2, which
  to a mesh are point sources and point sinks; round a point the flow per vessel falls as one
  over the distance. New hypothesis H8: the cure is in the wiring, not in the mesh: if the
  thin drawn twigs feed and drain the superficial bed along their whole length (lines, not
  points), speed becomes even. That is also one of the three things the task allows for the
  thin twigs. To test next on a planar bed with the real trees of an eye (E8).

## E5 (H6): what the drawn trees hold above and below a cut
`spec_work/grow_eyes.py`, `e5_twig_cut.py`, numbers `e5_twig_cut.json`. Eight eyes grown with the
package that are not a wide-calibre, sparse-macula draw (4242, 3011, 3001 to 3006: calibre
trait 0.90 to 1.04, `h_macula` 0.112 to 0.122). The cut is given as the lumen a vessel has in an
eye of average calibre and applied to the flow of the node table, so that it means the same
vessels in an eye of thin and of wide calibres (15 um is a flow of 0.205 mm2, six tissue sites).
3 x 3 mm at the fovea, mean ± SD of the eight eyes.

| Cut (um) | Artery-vein crossings among kept vessels | Kept arterioles / venules across the 1.2 mm circle | Bifurcations with all branches kept / with the parent kept | Kept / demoted length (mm/mm2) | Demoted parts where they leave a kept vessel, per mm2 (A / V) | Length of one (um) | Tissue of the field that hangs on demoted vessels |
|---|---|---|---|---|---|---|---|
| none | 76.4 ± 10.3 | 25.6 / 23.2 | 102 / 102 | 7.3 / 0 | - | - | - |
| 12 | 45.9 ± 7.6 | 20.0 / 19.1 | 72 / 102 | 5.9 / 1.5 | 6.7 / 6.4 | 126 | 27 % |
| 15 | 20.5 ± 3.8 | 14.4 / 14.0 | 45 / 102 | 4.2 / 3.1 | 8.4 / 8.5 | 204 | 50 % |
| 18 | 7.9 ± 3.4 | 10.4 / 10.1 | 23 / 98 | 3.0 / 4.3 | 7.7 / 7.9 | 305 | 66 % |
| 20 | 3.9 ± 1.2 | 9.0 / 8.9 | 18 / 89 | 2.5 / 4.8 | 6.9 / 6.9 | 379 | 72 % |
| 24 | 1.4 ± 0.9 | 6.5 / 6.6 | 9 / 73 | 1.9 / 5.5 | 5.3 / 5.5 | 524 | 80 % |
| measured | 17.2 ± 8.4 marked (ROSE-O) | about 9 pairs (histology), 7 (OCTA) | 80.5 ± 18.5 marked | 4.4 in labelled vessels drawn 3 px or wider (ROSE-O) | 9 to 11.6 / 10 to 11 | | |

Outcome: a cut at 15 um gives the crossings that graders mark (20.5 against 17.2 ± 8.4), the
length of vessel that they draw wide (4.2 against 4.4 mm/mm2) and the most pathways of any cut
(8.4 and 8.5 per mm2 against 9 to 11); the marked bifurcations (80.5) lie between the two ways
of counting (45 and 102). The 9 pairs across the 1.2 mm circle need a cut at 20 um, which
leaves 4 crossings and 2.5 mm/mm2. The demoted parts are nearly all single unbranched twigs
(1.1 tips each, 0.2 mm long). Decision for the specification: cut at 15 um, by flow.

## E8 (H8): feeding and draining along the thin twigs
`spec_work/e8_line_ports.py`, `e8_<eye>.json`. One planar honeycomb (25 mm/mm2, 6.5 um) on the
real trees of eyes 4242, 3011 and 3003. "Points": single places thinned as growth does it.
"Lines": every drawn vessel below the cut joins every capillary that crosses it; its blood
enters where it leaves a kept vessel.

| | 4242 | 3011 | 3003 |
|---|---|---|---|
| points: SD over mean of capillary speed (share of length below a tenth of the mean) | 1.33 (8 %) | 1.33 (10 %) | 1.42 (11 %) |
| lines, cut 15 um | 1.27 (9 %) | 1.30 (9 %) | 1.34 (12 %) |
| lines, cut 15 um, no join within 50 um of a vessel of the other kind | 1.14 (10 %) | 1.19 (9 %) | 1.25 (11 %) |
| lines, cut 20 um | 1.43 (10 %) | 1.47 (10 %) | 1.52 (11 %) |
| pressure at the feeding places, points / lines cut 15 (mmHg) | 19.8 / 5.6 | 19.2 / 6.4 | 19.0 / 6.0 |

Outcome: **H8 refuted.** Lines of feeding and draining along the real twigs do not make the
flow even. They shorten the way from artery to vein (pressure falls to a third, flow per
capillary to a half), because arterial and venous twigs of the node table lie at any distance
from each other (16 to 96 um in the median between eyes). So the thin twigs are not to be
joined to every capillary that crosses them.

## E9: a lumen that works against uneven flow
`spec_work/e9_even_lumen.py`. A capillary that carries less than the median widens, one that
carries more narrows, within 4.5 to 9.5 um, solved until it stands (80 rounds). Outcome on the
three networks of eye 4242: SD over mean of speed 1.32 to 1.44 (before: 1.24 to 1.37), a
quarter of the capillary length below a tenth of the mean, half of the capillaries at the
narrowest lumen, pressures of 300 to 600 mmHg. **Refuted**: no lumen rule, of either sign,
cures it.

## E10: what does decide it, the layout of the places
`spec_work/e10_port_layout.py`, `e10b_deep_layout.py`, `e10c_cross_removed.py`; numbers
`e10.json`, `e10b.json`, `e10c.json`. A synthetic honeycomb of 26 mm/mm2 on 4 x 4 mm, one lumen,
equal flow per feeding place, pressure 0 at the draining places.
H9: the unevenness comes from where the beds meet the trees, and from nothing else.

| Layout | SD over mean of capillary speed | Length below a tenth / a quarter of the mean |
|---|---|---|
| no places: one pressure gradient over the whole mesh (speed goes as the cosine of the angle of a vessel) | 0.53 | 6 % / 14 % |
| places at random, 16 feeding and 11 draining per mm2 (what the prototypes have) | 1.06 | 9 % / 20 % |
| feeding and draining places alternating on a jittered lattice, 8 + 8 per mm2 | 0.87 | 6 % / 16 % |
| the same, 15 + 15 per mm2 (pitch 0.18 mm) | 0.77 | 6 % / 16 % |
| the same, 32 + 32 per mm2 | 0.67 | 5 % / 14 % |
| 15 + 15 alternating, and 10 % of the length taken out as cross vessels by a rule without flow | 0.67 | 4 % / 12 % |
| the same rule on places at random | 0.98 | 8 % / 21 % |
| deep bed: collecting venules 4 per mm2, 19 feeding places per mm2 between them | 1.10 | 9 % / 21 % |
| the same with converging venules along the mesh within 0.15 mm (0.22 mm) of each | 0.90 (0.85) | 8 % / 20 % (8 % / 18 %) |

The rule without flow: phi = distance to the nearest feeding place over the sum of the
distances to the nearest feeding and the nearest draining place; the vessels along which phi
changes least for their length go first; no junction is left with fewer than two vessels or
loses two. Beyond 10 % it starts to take vessels that carry blood (15 %: 0.63 but 6 % slow;
20 %: 10 % slow).

Outcomes:
- **H9 confirmed on the synthetic bed.** With the same mesh, the same lumens and the same law,
  places that alternate regularly bring SD over mean from 1.06 to 0.77, and with the cross
  vessels out to 0.67 with 4 % of the length slow. Measured in people: 0.50, and about 2 % of
  capillaries without red cells.
- An isotropic mesh cannot go below 0.53 and 6 %: that is its own geometry. So the measured
  0.50 says that real capillaries run along the pressure gradient more than across it.
- The deep bed, with one draining place per quarter of a square millimetre, stays near 0.9
  even with converging venules.
- This is new: no prototype lays its places this way. It goes into the specification marked as
  untested in a prototype, with the numbers above as what it has to reproduce on real beds
  before anything is built on it.

## What I did not test (and say so in the specification)
- Growth without its remodelling by flow (H5). Dropped: E4 shows that its remodelling does not
  make its flow more even than the others' (1.2 like theirs), the engineering judge shows what
  it costs, and the specification puts a rule without flow in its place. What that does to the
  loop areas and to how closed the meshes are is not known and is a target of the first work
  package of the beds.
- Any rendering. Nothing above was looked at through the instrument.
- The layout of E10 on real trees, in three beds at once, with ties of real length.

## E10d: how dense the alternating places have to be
`spec_work/e10d_pitch.py`, `e10d.json`. Same synthetic bed, three layouts per pitch, with a tenth
of the length removed as cross vessels.

| Pitch of the lattice (places per mm2 of each kind) | SD over mean of capillary speed | Length below a tenth / a quarter of the mean |
|---|---|---|
| 0.18 mm (15.4) | 0.68 | 4.5 % / 12 % |
| 0.25 mm (8.0) | 0.81 | 4.9 % / 13 % |
| 0.30 mm (5.6) | 0.90 | 5.0 % / 14 % |
| 0.36 mm (3.9) | 0.96 | 4.6 % / 13 % |

Reading: the slow share is the same at every pitch once the cross vessels are out (5 %); the
spread grows as places get fewer. But fewer places mean longer ways through the capillaries,
and the flow of one capillary is (flow per area) x (way in capillaries) / (capillary length per
area): the measured 19.9 pL/s needs a way of about 0.43 mm at 46 uL/min, growth has 0.28 mm
(11 pL/s) and units 0.36 mm (19 pL/s). So density of places trades evenness against speed.
Decision: pitch 0.25 mm (8 + 8 places per mm2 in the superficial and in the intermediate bed):
expected way about 0.35 mm, about 16 pL/s per capillary, SD over mean about 0.8, 5 % slow.
The pitch stays a parameter that the first wiring work package calibrates.

## Decisions taken (before writing)
1. Code base, hashing, flow solver and boundary conditions: growth (engineering judge).
2. Contract of the bed generator: mesh (engineering judge). Pattern inside it: the primitive
   plexus of growth (anatomy judge: nearest lengths, loops within a fifth, most closed), without
   its remodelling by flow; cross vessels go by a rule without flow (idea of mesh, form of E10c).
3. Layer model, outline of the zone, capillary-free zone, depth of drawn vessels and crossings,
   courses of capillaries: units (anatomy judge; E7; engineering judge on crossings).
4. Nerve fibre layer bed: growth (spacing 31 to 33 um), kept inside its layer, onto the nerve
   head as units.
5. Thin twigs: cut at 15 um by flow; below it a vessel is a pathway vessel of the bed, with its
   course and lumen kept, without a capillary-free zone (E5).
6. Wiring: places on an alternating lattice, tied to the nearest vessel (new; E10); kinds of
   pathways by the shares of An 2020 and Cabral 2022, as units and growth draw them; every drawn
   tip tied (units).
7. No lumen from solved flow (E4, E9). Lumens by what a vessel is.
8. One solve; flow given at arterial ties, pressure of the venous tree at venous ties (growth).

## Specification written
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec.md`
(sections 0 to 10 and an appendix of parameters). Section 0 is the table of decisions, each with
the design it comes from and the evidence that decided it.

## A check of the first draft against the code and the reports
After the first draft I went back to the two judges' reports and to the prototypes' code for
everything the specification quotes or takes over. No new experiment was run in this check;
what it changed is listed here so that the changes can be followed.

Numbers quoted from the judges (rows D1 to D12 of section 0, the targets of section 7): looked
up again in `engineering.md` (table of section 3) and `anatomy.md` (brief and tables). All
found as quoted, but for two slips of mine, now corrected: the slow share in E10 falls from 6 %
(not 7) to 4 to 5 %; growth's 0.08 % of pieces with another flow is at 2 % (not at 10 %).

Findings, by reading code (hypotheses H10 to H12, none of them tested by a run):

- **H10: why the capillary-free zone of growth is not empty.** `beds.py` of growth, lines 791
  to 803: a cell is empty when its *centre* lies in the sleeve of an artery, and an edge stays
  when one of its two cells is not empty. The border between an empty cell and a cell of the
  bed is a capillary and lies half way between the two centres, so with an empty centre
  anywhere in the sleeve and a centre of the bed just outside it the capillary runs through
  the sleeve. That is the judge's 32 to 63 % of the plateau within 20 um of the wall. The
  first draft had half of the cure (empty centres on the axis) and forgot the veins. Now: three
  kinds of places (3.2, step 3): empty centres that are never thinned within 12 um of the
  axis, no centre of the bed within twice the clearance, and the raggedness of the edge on
  the clearance only, so that the border never lies over the vessel. New, untested, with a
  test of its own (19a).
- **H11: the measured zone of units belongs to units' generator.** `field.py` of units,
  `svp_keep_out`, `crossing`, `under_vessels`: no junction of the bed in the zone, and a
  capillary that would cross it passes under the artery. So "2 to 4 %" is not evidence for the
  generator that the specification uses. Said so in 3.3 and in risk 16.
- **H12: why the bed of the nerve fibre layer of growth is not a mesh although it has joins.**
  Line 925: of two neighbours only the one whose key comes first reaches out, so there are
  half as many joins as the parameter says. The first draft made joins *rarer* than growth's
  (0.14 against 0.125 mm) while saying it wanted a closed mesh. Now every capillary reaches
  out, every 0.14 mm. Untested.

Faults of the first draft found on the way:

- **Collecting venules.** The draft gave the trunk 18.8 um "but no wider than the vessel it
  enters". The twigs it enters have 10 to 17 um, so the trunk could never have its measured
  lumen (18.8 ± 4.0 um, An 2020; 20.5 on OCT), and the target of section 7 (15 to 21 um) could
  not be met. Units, measured by the judge at 14.3 ± 1, shows the effect. The limit is gone;
  the price (a trunk wider than its twig) is risk 17.
- **The terminal ring.** The draft set the two rows of cells opposite each other. Four centres
  then lie on one circle: the triangulation is not unique and the ring gets four-way
  junctions. Growth staggers the rows by half a pitch and jitters them (`_ring_cells`); the
  specification now gives that rule in full.
- **The generator.** Three things of growth's code were missing or wrong in the draft: the
  jitter of a lattice point is uniform in a disc; where a bed is thin the cells keep the
  largest gap and are thinned afterwards; a triangle is sound below 2.2 local spacings. The
  last has no upper limit in growth, so the reach of the generator is not bounded where a bed
  is thin. The draft said "0.36 mm"; it is about 0.3 mm in the macula and, with a limit of
  0.5 mm that I added (new), at most 0.74 mm.
- **Dips under vessels.** The draft moved single nodes down, which makes a step in depth: the
  thing it rejects in growth's `lowered`. Now a smooth ramp over 30 um.
- **Agreement of two fields in flow.** The draft asked for 1e-3 in 99.9 % of the pieces. Nobody
  has shown that; growth shows 2 % in 99.92 %. The requirement is now what was shown.
- **Pressures.** Flows are given where beds meet arteries, so the pressure that the solve
  needs there is not the pressure of the arterial tree. The draft did not say which of the two
  the table holds. It now does (the tree's; both in the description file; risk 19).
- **A part of a bed without a way to both trees** (a sliver between an artery and a vein that
  run together) had no rule. It is taken out and counted (target H3). New, untested.
- **Format.** Signatures with `|` in them broke the table of modules; they are a block now.
  `PointSet`, `BedMesh`, `Polylines`, `EyePlan` are defined; `strand` is defined from names in
  the tissue; every parameter is listed once with its default and where it comes from.
- **ROSE.** Its counts are used as targets; the citation now stands where they are used.

## E11 (H13): can a tie of 8.4 um carry the blood of a feeding cell?
`spec_work/e11_tie_lumen.py`, `e11.json`. H13: the first draft gave the arteriole from a drawn
vessel to a feeding place the lumen of An's first order (8.4 um). With places 0.25 mm apart one
such arteriole carries the blood of all three beds of 0.125 mm2. Pressure drop and mean speed in
a straight tie, viscosity law of growth's `hemo.py`, at the macular flow per area used in E4
(0.16 uL/min per mm2: 333 pL/s per cell):

| Vessel | Lumen (um) | Flow (pL/s) | mmHg per 0.1 mm | Mean speed (mm/s) |
|---|---|---|---|---|
| arteriole to the feeding place, all beds | 8.4 | 333 | 13.4 | 6.0 |
| the same | 10.9 | 333 | 3.5 | 3.6 |
| diving arteriole, beds 2 and 3 | 10.9 | 222 | 2.4 | 2.4 |
| terminal arteriole of the deep bed (one of 2.4 per cell) | 8.4 | 46 | 1.9 | 0.84 |
| postcapillary venule, bed 1 | 9.8 | 111 | 2.0 | 1.5 |
| venule of the intermediate bed | 12.1 | 111 | 0.7 | 1.0 |
| collecting venule, deep bed of 0.25 mm2 | 18.8 (14.3) | 222 | 0.17 (0.64) | 0.80 (1.4) |

Outcome: **H13 confirmed, the draft was wrong.** A tie should be about 0.14 mm long on average (an estimate
from the 3.65 mm/mm2 of drawn artery in the fields of E5, not a measurement), so 8.4 um would
cost near 19 mmHg in the tie alone, more than the whole bed is thought to take. The arteriole to a feeding place now has the lumen of the
second order (10.9 um; growth has the same for its feeding vessel) and is called "feeding
arteriole" (role 2); 8.4 um is left for the terminal arterioles of the deep bed, which carry a
seventh of that flow. The other ties are in order as they were.

What stays untested in a prototype, as the specification marks it: the lattice of places and
the ties (E10 is on a synthetic bed), the rule for cross vessels in its local form, converging
venules along the mesh, the capillary-free zone made with empty cells, the joins of the bed of
the nerve fibre layer, the limits in depth of drawn vessels, the limit on sound triangles, the
rule for parts without a way, the spread 0.07 of the nerve fibre layer between eyes. Work
package 6 is a gate for the first three before anything is built on them.

## Where things are
- Specification:
  `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec.md`
- Panel, scored and read:
  `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/panel.md`
  (tables: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_work/panel_tables.txt`)
- This log:
  `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_log.md`
- Scripts and numbers of E4 to E10 (`e4_*`, `e5_*`, `e6_*` for E7, `e8_*`, `e9_*`, `e10*`), the
  eyes grown for them (`eyes/`) and my copies of the prototypes (`protos/`; growth with one line
  changed, as said above), all in
  `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_work/`
- The draft of the specification as it was before the larger changes of the check (sections 1.1,
  3.1 to 3.3 and what follows from them; the first small corrections are already in it):
  `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_work/spec_parts/capillaries_spec_before_revision.md`
