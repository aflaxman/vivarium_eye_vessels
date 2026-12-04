# The capillary specification, attacked before it is built

Written 3 December 2026 against
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec.md`
(1,308 lines, as it stood at 04:15). The running log of what was suspected, run and found, in
order, is
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_attack_log.md`;
scripts, numbers and pictures are in
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/attack_work/`.
Nothing in the designers' folders, in the specification or in the repository was changed.

## How it was attacked

- **A rig that follows the text.** `attack_work/speclib.py` is a literal reading of sections
  2.2, 2.4, 3.1, 3.2 (steps 1 to 5) and 3.4 (rule 2), put together from the pieces that the
  specification names: a byte copy of units' `layers.py`, a byte copy of growth's `tissue.py`
  and `hemo.py`, growth's `hard_core`, `keep_apart` and `foam` copied in, with the one limit
  (0.5 mm) that the specification adds. This is the glue the specification asks for and that
  no prototype has: units' layers and fill-in feeding growth's generator under mesh's contract.
  Every place where the text left a choice is marked `OPEN` in the scripts.
- **Eyes.** The eight grown eyes of average calibre that the author used for E5 (3001 to 3006,
  3011, 4242), read from `spec_work/eyes/`; 300 eyes that are not grown for one count; seed 57
  grown twice for one test.
- **Runs.** Seventeen scripts, one process at a time, each a few seconds to a minute.
- **Limits.** The rig stops before step 7 (cross vessels), the courses, bed 0 and the solve in
  three beds; flow was solved on single beds with ideal ties, as the author's E10 did. One
  thing was looked at through the instrument prototype (the superficial bed with its sleeves,
  fault 10); everything else is geometry and numbers. Eight eyes, fields at the fovea unless
  said. A number
  below is of the rig, not of an implementation. A remedy is a proposal; where one was run it
  says so (sleeves beside arteries only, the fill-in on cells, the distance between collecting
  venules), the others are untested.

## Verdict in short

The specification cannot be implemented as written, and where it can, three of its glued
parts do not do what the design they were taken from did. None of this needs a new idea; each
has a remedy of a few lines of text. The lattice of places, the generator and the boundary
conditions of the flow, which the author marks as the main risks, came through the attack
better than the parts marked as settled.

1. **It refuses or fails on its own standard fields.** `check_field` refuses the temporal
   field and every 12 mm field (fault 1). `network` raises in the temporal field, in disc
   fields and in one macular field of eight, because a place of the plan finds no capillary
   (fault 2).
2. **The deep bed ends at 4 to 7 mm from the fovea** if the table of 2.2 is read as written
   (fault 9), where it is measured at 0.83 of its plateau at 8 mm.
3. **The capillary-free zone made of empty cells works beside arteries and breaks the bed
   beside veins**: a zone that the sources say is not there, the superficial bed in 33 pieces
   per 3 mm field, 9 % of it taken out as parts without a way (fault 10). Sleeves beside
   arteries only cure all three.
4. **Two numbers of units changed their meaning on the way** (a share of points became a share
   of length, fault 11; a clearance for junctions became a wall, fault 10), and one of An 2020
   (21 % of arterioles dive straight to the intermediate bed) undoes the evenness that the
   lattice of places was chosen for (fault 12).
5. **With units' layers the Zeiss rule puts most of the deep bed into the superficial slab**
   (fault 13); the layer file lacks four of the boundaries that the instrument reads.
6. **Straight spokes come back twice**: a tie of 160 um for three fifths of all tips (fault
   18) and 25 terminal arterioles per mm2 in the deep bed (fault 19).
7. **The tests of section 8 run on a field that never meets most of the rules** (fault 24).

## The faults

Severity: **B** blocks implementation; **A** will give wrong anatomy; **L** will look wrong;
**U** unclear; **M** minor. "Place" is the section of the specification.

### Blocks implementation

**1. `check_field` refuses the fields that are asked for.** (B)
Place: 1.1 (`check_field`), 6.2, section 9 (cost at 12 mm), risk 9.
Evidence: `s1_fields.py`. The engine's `fine_axes` are (11.2, 8.8) mm about the fovea; less
0.2 mm, with margin 0.4 and halo 1.1 the worst corner of the standard temporal field (3 mm at
(-4.24, 4.24)) lies at 1.07 of the ellipse, of a 12 mm field at the fovea at 1.11, of a 6 mm
field on the disc at 1.02. The largest field at the fovea that passes is 10.55 mm. Field and
margin alone would pass in all three cases (0.91, 0.95, 0.87). The engineering judge built 12 mm
fields in all three prototypes and the specification costs one.
Remedy: test the field and its margin against the ellipse, not the halo; where the halo leaves
the fine part, build it with what is there and say in `meta` how far the saved region lies from
the edge of the fine part. Add the five standard fields and a 12 mm field to test 39 as fields
that must be accepted.

**2. `network` raises whenever a place of the plan finds no capillary, and that happens in
ordinary fields.** (B)
Place: 5.1, items 2 and 4; test 41a.
Evidence: `c1_places_far.py`, `b1_sleeve.py`, `f1_saturation.py`. Temporal field of eye 4242:
4 places miss (1 of bed 1, 3 of bed 2). Disc fields of eyes 4242 and 3011: 3 and 6 (one place
of bed 1 lies 0.65 mm from the nearest capillary). Macular 3 mm field: 1 eye of 8. Two causes.
A place may stand where no centre may (kind 2), for instance between two kept vessels, and
there is no bed there. And a place exists wherever g_b >= 0.5 and the target is above
1.5 mm/mm2, whatever the bed holds: of lattice places 0.3 % lie farther than 0.12 mm from any
capillary at a target of 9 mm/mm2, 1.8 % at 7, 12 % at 5, 65 % at 3.7; bed 2 runs from 9 to
3.7 mm/mm2 between e = 0.70 and 0.93.
Remedy: the plan decides, with what it knows, whether a place exists: target length of the bed
at the place of at least about 10 mm/mm2 and kind 0 (a place of kind 1, 2 or 3 is moved to the
nearest point of kind 0 within a pitch, by a rule on the lattice, or handed on). A place that
still finds no capillary within reach is dropped with a record and its demand is handed on by
the rule that 5.4 already has for a tie that failed; that needs the hand-over to be made per
field for these places only, or the plan to be told. `network` does not raise. Say what feeds
and drains a bed below the threshold (the thin end of bed 2), or end the bed there.

**3. The ties cannot be made in the order written.** (B)
Place: 5.2, "Pathways" and "Ties", items 1, 2, 3, 6.
Evidence: reading. (a) Item 2 ties a place of bed 2 "to the trunk of a collecting venule that
passes within 0.12 mm"; trunks are made in item 3; item 3 gives one to "every venous pathway
whose kind holds D, and every venous pathway with no such pathway within 0.45 mm"; the venous
pathways include those of kind (b), which items 1 and 2 create when a tie lands on a kept
vessel. `c3_plan.py`: 27 to 36 % of feeding ties and 36 to 47 % of draining ties land on a
kept vessel, so this is the common case. (b) A pathway of kind (b) "draws its kind once, by a
hash of its name", but the tie that made it already says which bed it serves; a tie of bed 1
on a kept vein draws a kind without S in a quarter of the cases. (c) For a pathway of kind (b)
"the tip of the pathway" and "the nearest piece of its pathway" (where the trunk enters) are
not defined; the two ties of one draining cell (beds 1 and 2) share one name. (d) An "SI" cell
whose place of bed 1 does not exist has no rule for where its diving arteriole leaves;
`b1_sleeve.py`: 27 ± 3 % of the cells of a macular field have their point in a sleeve.
(e) "The nearest place of its kind" for a tip (item 6) does not say whether kind is feeding
or draining, or the kind of the pathway, or which bed.
Remedy: order: kinds of the pathways of the node table; collecting venules on those alone;
draining ties; then ties on kept vessels, whose pathway takes the kind that its ties give it
(no hash) and never gets a collecting venule. Name a pathway of kind (b) by (lattice, cell,
bed). Say that a cell without a place of bed 1 is treated as "I". Say "the nearest feeding
(draining) place of a bed that the pathway of the tip serves".

**4. The plan of an eye needs things that only a field builds.** (B)
Place: 5.1, item 2 ("the place is of kind 0 or 2 by 3.2, step 3"); 3.2, step 3 (f); 3.4;
section 9 (packages 7, 8, 9); 1.1 (`wiring.py` and `capillaries.py`).
Evidence: reading. The kind of a place needs the sleeves of kept vessels with their noise and
f; f needs "the depth of the lower wall of the vessel", which is 3.4 (package 8, written as
part of `capillaries.py`); the kinds themselves are 3.2, step 3 (package 9), and the plan is
package 7, "independent of any field", due before 9. It is not said whether f takes the depth
before or after the crossings of rules 3 to 5; if after, a place can change kind next to a
crossing and the plan needs every crossing of the eye lowered. `capillaries` imports the plan
and the plan would import the kinds and the depths from `capillaries`.
Remedy: f from rule 2 of 3.4 alone (no crossings), said so; the fields of 3.2, steps 1 to 3
(density, axis, stretch, kind) and rule 2 go into a module of their own that both `wiring` and
`capillaries` import; package 7 after it.

**5. `Layers(seed, anat, params)` cannot compute the pit.** (B)
Place: 1.1, 2.1 (sigma), 2.3 (traits 2 and 3).
Evidence: reading. R_0 = `state["params"]["faz_radius"]` and "`faz_radius_sd` of the engine"
are parameters of the engine, not entries of `anat`; the constructor gets neither the state
nor the engine's parameters, and for an eye that is not grown there is no state. `plexus.
parameters` is not among the "engine entries used, and only these". Units copies 0.42 and 0.12
as constants, which the engineering judge named as a fault.
Remedy: `eye_anatomy(seed, params)` returns the two numbers with the anatomy (or `Layers`
takes `engine_params`), and test 9 grows one eye with another `faz_radius`.

**6. A bed can only end with a border at the fovea and at a sleeve.** (B)
Place: 3.2, step 1 ("no candidate where L_b is below 0.75"), step 3 ("empty: on the disc");
2.2 (table and last bullet).
Evidence: writing the rig. An empty cell needs a density; the text gives one inside an inner
edge (the point 0.06 mm outside it) and in a sleeve, nowhere else. `bed_length` is 0 where a
bed is not, so on the disc and beyond the end of bed 2 no candidate may stand, no empty cell
exists there and the bed gets no border edges; its last cells are open and rule 8 eats them
back. The table of 2.2 does not take the disc out of bed 2 (the bullet under it does) and
gives no radius for beds 2 and 3 (bed 1: 0.98 disc radii). Bed 2 is cut at e = 0.93 where its
target is still 3.7 mm/mm2.
Remedy: one sentence for every edge: an empty place takes the density that the formula of 2.2
gives there without the factor that ends the bed; candidates stand out to 0.15 mm beyond an
edge. One disc radius for all three beds. Let bed 2 fade to the least length instead of being
cut.

**7. The bed of the nerve fibre layer has no rule where it meets the trees.** (B)
Place: 3.6, item 7; 5.4; 5.1.
Evidence: reading. A link goes "to the middle of the nearest capillary of bed 1" with no
reach (bed 1 has holes along every sleeve; the reach of this rule is then unbounded, against
6.2). On the nerve head "an end is tied to the nearest drawn vessel", with no role, lumen,
reach, and no boundary condition: 5.4 gives inflow at the roots of ties of feeding cells, and
no feeding cell exists on the nerve head (no bed 1 to 3 there), so the demand of the nerve head
(the engine's `disc_demand` of 3) enters nowhere.
Remedy: a reach for the links (0.12 mm, else no link there); roles 2 and 3 with their lumens
for the ties on the nerve head, a reach, and a share of the demand of the sites of the nerve
head as their inflow; say what a capillary without any link becomes.

**8. A local change has no way in, and two tests want opposite things of it.** (B)
Place: 1.1 (`network`, `eye_plan`), 6.3, tests 40 and 41a.
Evidence: reading. 6.3: a region without capillaries "is asked for through the fields of 3.1
and through layer parameters". Every parameter is a number or a flat tuple; `network` and
`eye_plan` build `Layers` themselves; no argument takes a field. Test 40 makes a hole of 0.3
mm in bed 3 and wants a network that is unchanged elsewhere; test 41a makes "a density field
that empties a bed about one place" and wants `network` to raise. A hole of 0.3 mm holds two
to seven feeding places of bed 3.
Remedy: `eye_plan` and `network` take a `Layers` object (so a subclass can change
`bed_length`), the plan is made with the changed fields, and after fault 2 is cured test 41a
goes.

### Will give wrong anatomy

**9. As written, the deep and the intermediate bed exist only where the retina is thick.** (A)
Place: 2.2, table ("where inner_um >= t_crit + 20", "+ 32"); 3.2, step 3; 5.1, item 2.
Evidence: `c2_thin_retina.py`, `c1_places_far.py`. The inner retina of the layer model is 187,
151, 127, 115, 107, 98, 89, 80 um at 1 to 8 mm temporal. Read at every place, the condition
takes the deep bed away from 54 % of the fine retina beyond 1.5 mm in the average eye (from
5.8 mm), from 43 to 71 % in the eight grown eyes (from 3.8 to 6.9 mm), from 59 % of the
standard temporal field (17 to 96 % in the eight eyes); with t_crit at +2 SD and layers at -2
SD from 2.9 mm, 10 % of a 6 mm macular field. Bed 2 is lost on 7 % of its ellipse (0 to 39 %).
Lavia 2020 has the deep bed at 0.83 of its plateau at 8 mm. In units (`field.py`, lines 156,
556, 611) the edge is a closed contour about the fovea, and the rules of the slope are
switched off beyond 1.5 mm; the specification kept that switch for g_b and for the depths and
lost it for the edge.
Remedy: "bed b exists outside the closed contour about the fovea on which inner_um = t_crit +
start_b (`zone_radius(theta, start_b)`)". Add a target: each bed present at 6 and at 8 mm
temporal in an eye with t_crit at +2 SD.

**10. Sleeves beside veins make a zone that is not there and cut the bed to pieces.** (A)
Place: 3.2, step 3; 3.3; risk 16; targets I1 to I3, H3.
Evidence: `b1_sleeve.py SEED 2.3 spec|arteries`, eight eyes, central 3 x 3 mm; picture
`b1_4242_sleeves.png`. Beside kept arteries the sleeve works: capillary length within 20 um
of the wall over the plateau 0.05 / 0.03 / 0.08 for 20-30 / 30-45 / 45-70 um, width by missing
length 32 / 35 / 38 um, nothing beside pathway vessels. Beside kept veins of 15 to 70 um the
bed reaches half of its plateau only 13 to 17 um from the wall, and a capillary runs along
both sides (1.3 to 1.65 times the plateau at 25 to 31 um). The research table (row 31) has
"none prominent"; the anatomy judge found 0 um in all three designs under 45 um; graders tell
arteries from veins by this zone (row 52). 34 ± 3 % of the capillary length of bed 1 is border
capillary along a kept vessel. The strips of never-thinned empty cells are walls: bed 1 has
33 ± 4 connected parts in the field (about one per crossing of a kept artery and a kept vein;
5.2, item 7 allows no capillary between beds), its largest part holds 0.57 ± 0.13 of it, and
the parts that have no feeding or no draining place, which rule 8 takes out, are 8.8 ± 1.6 %
of bed 1 (about 3 % of all beds; H3 allows 0.5 %). Read in `units/proto/field.py`: units'
`vein_clearance_um` keeps junctions 7 um off a vein whose lumen reaches the sheet; capillaries
pass under it and enter it.
With sleeves beside arteries only, same eyes: 3.9 ± 1.0 parts, largest 0.99, removed 0.5 ±
0.4 %, border share 18 %, no zone beside veins, arteries as before (0.04 / 0.01 / 0.03; 35 /
39 / 42 um).
Through the instrument prototype (`r1_render_sleeves.py`, `r1_4242_sleeves_instrument.png`:
preset triton_3mm, superficial slab, bed 1 and the drawn vessels only, every lumen saturated,
no artifacts): as specified, every kept vessel, vein or artery, lies in a black corridor and
the bed stands as islands between the corridors; with arterial sleeves only the veins lie in
the mesh and the corridors mark the arteries.
Remedy: kinds 1, 2 and 3 beside kept arteries only (a tree cannot enclose anything); beside a
kept vein no empty cell, and the dip of step 10 keeps capillaries out of its lumen. Add
targets: half of the plateau within 5 um of the wall of kept veins under 45 um; at least 0.95
of bed 1 of a field in one connected part.

**11. The fill-in of the beds was a share of points and became a share of length.** (A)
Place: 2.2 (g_b in the column "target length per area"); 3.2, step 1; target B2; package 11.
Evidence: `a1_fovea.py`, eight eyes; picture `a1_4242_fovea.png`. Units' `rise` is "the share
of the points of a bed that exist" and multiplies points per area (`_piecewise(...) ** 2 *
rise(...)`, `field.py` lines 173 to 178 and 361), so its factor on length is the square root:
0.28 at the ring, not 0.08. With g_b on the length, as written, growth's generator (which
cannot thin a bed below a gap of 0.12 mm except by deleting cells) has 1.8 centres of bed 1 per
mm2 between 45 and 100 um outside the outline (plateau 248): every loop of the outer row of the
ring is one radial cell of about 100 um, and in the rendering of fault 10 the ring is followed
by a palisade of such cells. B2 is 0.67 ± 0.10 (target 0.78 ± 0.08; the 0.85 quoted is of
units' own generator); with the fill-in on cells 0.74 ± 0.10. B1 holds (31.6 ± 0.9), the ring
is one closed chain in 8 eyes of 8.
Remedy: g_b multiplies cells per area (n = g_b (L excess patch / 1.945)^2); `rise_svp`,
`rise_icp`, `rise_dcp` join the parameters that package 11 calibrates, on B2 and B3.

**12. The "I" pathways and the sleeves take a third of the places out of the lattice of the
superficial bed.** (A)
Place: 5.2, item 1 ("If P is 'I': no feeding place in bed 1 in this cell"); 5.1, item 2;
targets F4, F5; package 6.
Evidence: `a3_e10_on_generator.py`: the author's E10 repeated with its own solve and measure
(0.864 against its 0.866). On the generator of 3.1 the alternating places are as even as on
E10's mesh (0.87 at 0.25 mm, 0.78 at 0.18 mm; density noise changes nothing). With 21 % of the
feeding cells without their place: 0.98 and 9.8 % slow at 0.25 mm, 0.89 and 9.5 % at 0.18 mm;
places at random give 1.06 and 8.6 %. `c3_plan.py`: a pathway holds 1.2 feeding cells on
average, so the kind acts cell by cell, as in this test. The bed 1 of A1 at the fovea (real
fill-in and stretch, no sleeves; `a2_ring_flow.py`): 1.03 to 1.09 and 8.5 to 9.4 % slow in its
plateau with the "I" cells, 0.98 to 1.02 and 5.8 to 6.9 % without them. On top, 27 ± 3 % of
all cells of bed 1 lose their place to a sleeve (fault 10; 18 % with arterial sleeves only),
which no run here includes. Targets F4 (0.90) and F5 (6 %) are missed in bed 1 before real
ties and three beds have had their say, and the gate of package 6 then sends the design back
to growth's places for a reason that has a cure.
Remedy: the kind of a pathway says where its own ties go, not whether the cell has a place:
the place of bed 1 of a cell whose nearest pathway is "I" is tied to the nearest "SI" pathway
or kept artery within reach (E2 stays 79 : 21 by pathways). A place whose point lies in a
sleeve is moved out of it (fault 2). The gate reports beds one by one.

**13. With units' layers the Zeiss rule cuts through the deep bed, and the layer file does
not hold what the instrument reads.** (A)
Place: 1.3 (`PREFIX_layers.npz`, "an instrument cuts its slabs between these boundaries"),
2.1 (outer retina), question 4.
Evidence: `g1_depth.py`, four eyes; `physics/proto/octa_instrument.py` (`LAYER_ORDER`, lines
279 to 348). The preset's rule is superficial to 0.7 x (RPE - 110 um), deep to RPE - 110 um.
`z_rpe` of the layer file is, by 2.1, Bruch's membrane; the instrument has RPE and BM 20 um
apart. With `z_rpe` as the instrument's RPE the deep bed lies in the superficial slab on 78 to
88 % of a 3 mm field at the fovea and 59 to 69 % of a 6 mm field (the tile maker measured 78
to 89 % on units' networks; question 4 speaks of the intermediate bed only). With an RPE 20 um
above it: 22 to 25 % and 5 to 6 %, the bed 10 um below the cut in the median, at a gate of 6.3
um. Triton: bed 2 wholly superficial, bed 3 deep. AngioVue: both deep; its optional slab
"deep" begins 6 um below the border on which bed 3 lies. The instrument reads eleven
boundaries (ILM, NFL_GCL, GCL_IPL, IPL_INL, INL_OPL, OPL_ONL, HFL_ONL, ELM, EZ, RPE, BM) and a
reflectance for each of ten layers; the layer file has six, and no reader for it exists in the
instrument (the tile maker used the instrument's own flat layers).
Remedy: the layer file carries `z_hfl_onl`, `z_elm`, `z_ez`, `z_rpe` (the surface a device
fits) and `z_bm`, each with its source. A target and a test: by each preset's own rule at
least 95 % of bed 3 between 1 and 3 mm lies in the slab that the device calls deep, and where
bed 2 lies is stated per device. If the layer model is right and the rule still cuts the bed,
the rule of the preset is what has to be looked at; someone has to decide before deep slabs
are rendered for Zeiss.

**14. A drawn vessel can lie inside the terminal ring.** (A)
Place: 2.4, items 1 to 4 (cap at 0.93 R_e); target D3.
Evidence: `g2`, `g3` in the log. The engine lets channels come to 0.90 of its outline and drawn
vessels "a little further in". Eye 3003 (t_crit 84.5 um): the outline sits at the cap on 31 %
of its length and 0.14 mm of drawn vessel lies inside it, up to 29 um. Over 300 eyes that are
not grown (zone area 0.269 ± 0.101 mm2, as the specification says): the outline reaches beyond
0.90 R_e somewhere in 23 % of eyes and sits at the cap somewhere in 13 %. The label of the
zone is the polygon through the ring, so the label then holds a vessel; D3 allows 3 um.
Remedy: cap at 0.86 R_e, or, for a grown eye, at the innermost wall of a drawn vessel in that
direction less 30 um; say that the statistics of 200 eyes that are not grown (D1) are made
without the second cap.

**15. Target A7 is quoted from a mesh that the specification does not build.** (A)
Place: 3.2, step 9; D14; target A7.
Evidence: `k1_courses.py`. Step 9 on the honeycomb of 3.1: length over chord 1.03; 1.05 once
a tenth of the length is out and some vessels have a bend (1.07 by length). A7 asks for at
least 1.10 and names units (1.12). Units' vessels between junctions run through several mesh
points (100 um long); here a vessel is one straight edge of 48 um (60 um after removal), and a
Catmull-Rom curve through two points is their chord.
Remedy: either the tolerance says what this mesh can give (1.04 to 1.08), or `swing` and
`warp` are calibrated on A7 in package 11 and looked at afterwards.

**16. What rule 8 takes out is already in the flows of the plan, and can differ between
fields.** (A)
Place: 3.2, step 8; 5.4 ("what is conserved"); targets F1, H3, J1; risk 16.
Evidence: `b1_sleeve.py`, K4 in the log. Per 3 mm field 20 parts go, 5 of them with feeding
places only: 7 of 43 feeding places of bed 1 lie in removed parts. Their demand entered the
arterial tree in the plan, so the node where their tie left is out of balance (F1 wants 0).
In 3 of 8 eyes one removed part is longer than 0.8 mm (up to 1.03 mm), the halo less the rim
of 0.3 mm: it is "wholly inside" in one field and reaches the rim in another (J1). A part that
reaches the rim and has no venous root is not solved, and can reach into what is saved.
Remedy: after fault 10 is cured little is left; for the rest, give a part without a way a
place of the missing kind at its junction nearest to a vessel of that kind, instead of taking
it out, so that nothing is removed and nothing depends on the field.

**17. The depth of a thin vessel steps by 120 to 150 um at the edge of the disc.** (A)
Place: 3.4, rule 2 ("large = 1 on the disc, else smoothstep((2R - 20) / 40)").
Evidence: K6 in the log, four eyes. 16 to 23 vessels thinner than 60 um cross the edge of the
disc in each eye (7 to 16 thinner than 20 um). On the disc they ride under the ILM, outside
it they lie on the NFL/GCL border, and the nerve fibre layer is 180 to 230 um thick there: a
step of 118 to 151 um in the median (up to 252 um) between two neighbouring pieces of 12 um,
16 to 20 steps of more than 30 um per eye. The specification rejects growth's `lowered` for
near-vertical pieces of this kind.
Remedy: `large` goes from 1 to the rule of the calibre over 0.3 mm outside the edge of the
disc.

### Will look wrong

**18. Three fifths of all tips get a straight tie of 160 um of their own.** (L)
Place: 5.2, item 6; target E1.
Evidence: `c3_plan.py`, four eyes, within 3.2 mm of the fovea. The lattice ties to the
nearest piece of a vessel (median 73 to 79 um, 90th percentile 167 to 196 um, nearly none
fails: that part is sound). A third of the arterial pathways are chosen by no cell, and 59 to
63 % of arterial tips and 49 to 61 % of venous tips have no tie within 30 um. Item 6 gives
each a tie to the nearest place: 4.5 arterial and 4 venous ties per mm2, 147 to 163 um in the
median and 200 to 216 um at the 90th percentile, straight, 10 to 12 um wide, to places that
have a tie already: 1.1 to 1.35 mm/mm2 beside the 2.2 to 2.4 mm/mm2 of all ties of the
lattice. No design drew them; the raters named straight spokes.
Remedy: there are 7 arterial tips and 8 feeding cells per mm2. Let a cell take a free tip of
its kind when one lies within about 0.2 mm (nearest first, order by a hash), and the nearest
piece only otherwise; then few tips are left for item 6. Measure both ways in package 6.

**19. The deep bed gets 25 straight arterioles per mm2.** (L)
Place: 5.2, item 5 and the paragraph on the course of a tie; 5.1, item 3.
Evidence: `k1_courses.py` (K2). A feeding lattice of 0.20 mm with every cell, fed from the
nearest feeding place of bed 2 (8 per mm2): 3.1 terminal arterioles on one diving arteriole
(up to 5), 139 um long in the plane in the median (198 um at the 90th percentile), of which,
after the descent over 75 um, 64 um (123 um) run level at the depth of the deep bed: 225
straight vessels of 8.4 um in a 3 mm field, 3.4 mm/mm2 against 21.7 mm/mm2 of deep capillary,
and the fastest vessels of the slab. Item 4 says of the venous side "no straight spoke is
drawn (the raters named the stars of growth)".
Remedy: a terminal arteriole dives where the diving arteriole ends (within 30 um in the
plane) and the blood spreads along ways of the deep mesh, widened by what they carry, as item
4 does for the venules; or the deep places stand at the diving arterioles. Test in E10b's
setting before choosing.

**20. Places on a square lattice with little jitter repeat.** (L)
Place: 5.1, items 1 and 3; trait 17.
Evidence: arithmetic. A displacement uniform in a disc of 0.2 pitches leaves the first Bragg
peak of the lattice at (2 J1(ka) / ka)^2 = 0.66 of its full intensity for all cells and 0.82
for the feeding cells alone. Ties end on these points and the terminal arterioles of fault 19
on a lattice of 0.20 mm. A network trained on the pictures can learn the period; the raters
named "regular polygons" for less.
Remedy: package 6 measures evenness against jitter (0.2, 0.35, 0.45; at 0.45 the peak is 0.08)
and takes the largest jitter that keeps F4; or places from a hard core on the 23 um lattice
with two colours.

**21. The terminal ring runs at half speed.** (L)
Place: 5.1, item 2 (g_b >= 0.5).
Evidence: `a2_ring_flow.py`, four eyes. The nearest place lies 60 to 150 um outside the ring.
Speed in the ring over the plateau: 0.37 to 0.66; 22 to 46 % of its length below a quarter of
the plateau mean; the loops behind it 0.24 to 0.44. Through the instrument's flow response the
ring is 10 to 17 % dimmer than the bed. A place wherever bed 1 is does not help in every eye
(a lattice of 0.25 mm seldom puts one near the ring).
Remedy: places of the ring's own: every 0.25 mm of outline one, feeding and draining in turn,
on the first junction behind the ring, tied like any place; or let the tips that end near the
ring feed and drain it.

**22. A capillary runs along both sides of every kept artery.** (L)
Place: 3.2, step 3; test 19a.
Evidence: `b1_sleeve.py`. Test 19a requires that "the border edges on either side are two
chains without a gap". With arterial sleeves only, 18 ± 2 % of the capillary length of bed 1
is such a chain (34 % as specified), at 35 to 45 um from the wall, as long as the artery. Real
zones are bordered by the arcades of loops.
Remedy: none proposed without pictures; show a superficial slab with and without the chains
(a border edge dropped where a hash says so, the cells behind it opened) to the next panel.

**23. Near the disc the network is deeper than the instrument's volume, and far out it is
higher.** (L)
Place: 3.4, rule 5; 2.2 (sheets of bed 0); 1.3 (`depth`).
Evidence: `g1_depth.py`, K5 in the log; `octa_instrument.py` (`TOP_UM` -45, `INNER_BOTTOM_UM`
205). Disc fields of 4.5 mm: the nerve fibre layer is up to 377 to 442 um thick; the deep bed
lies below 205 um on 15 to 21 % of the field, bed 1 on 4 to 7 %, a quarter of bed 0 on the
nerve head (eye 4242). Temporal field: after the lift of rule 5, 18 to 24 % of the kept vessel
length has lumen above the ILM; the instrument's slabs start at the ILM and "vessels above the
ILM" is on its list of things to add, while rule 5 says "the instrument has to read this as a
bulge". The sheets of bed 0 change level where the layer passes 62 and 125 um: a step of 15
um, and of 14 and 29 um, in one piece of 20 um.
Remedy: the instrument takes the bottom of its volume from the layer file; the format says
that `depth` may be negative and the instrument's design takes the bulge on as a requirement,
or rule 5 keeps the lumen under the ILM and lets the lower wall pass z_inl_opl. Blend the
levels of the sheets over 10 um of thickness.

### Tests that can pass with a wrong implementation, targets without a definition

**24. The test field never meets most of the rules.** (M, many)
Place: section 8 ("one eye, fields of 1.2 mm"), tests 27 to 41b.
Evidence: K7 in the log, eight eyes. In 1.2 mm at the fovea: no bed 0 in the field (the layer
is under 17.9 um; a thin single sheet on 5 to 35 % of the margin); no disc; no thin bed; no
vessel nearer than 30 um to the limit of rule 5 (test 32, H2); kept arteries of 20 um or more:
none in 2 eyes, under 0.5 mm in 5 (test 41b). Test 36 compares 1.2 mm with 2.4 mm at the
fovea, where the reach of every rule is smallest (0.3 mm), and is meant to say "whether the
halo is wide enough" for bed 0 (1.1 mm) and thin beds. Test 16 uses a uniform density. Test 31
looks at roles 9 to 12 only (ties are 2 to 8). Test 37 passes empty on a processor without
AVX-512.
Remedy: three fixtures: 1.2 mm at the fovea, 1.5 mm on the edge of the disc, 1.5 mm at 6 mm
temporal-superior; tests 32, 33, 36 on all three; test 16 with a density that falls from 30
to 4 mm/mm2 across the box; test 31 on every role; test 37 skipped, not passed, where the
feature is absent.

**25. A pinned hash of rounded tables fails where nothing is wrong.** (M)
Place: test 38; 1.2, rule 2.
Evidence: the engineering judge measured, between numpy's code paths, places within 5e-16 mm,
lumens within 2e-12 and flows within 1e-9. Rounded to any number of digits that still tests
something, one of 10^5 flows lies on the other side of a rounding step, and the hash differs
on the test machines of the repository though the network is the same.
Remedy: pin the hash of what is whole (names of strands, roles, beds, kinds, the graph) and
compare places, lumens and flows with a stored table to the tolerances of 1.2.

**26. Test 20 cannot be written as it stands.** (M)
Place: test 20.
Evidence: `t20_caliber.py`. Seed 57 with `eye_caliber_sd` 0 and 0.2: 60,195 and 60,196 rows;
the geometry inserts another number of nodes. The same sites are drawn in both.
Remedy: compare the flags of the rows that have a site, by (site, type).

**27. Targets and names that are missing or not defined.** (U)
Place: section 7; 1.3.
Evidence and remedy, one line each:
- No target for kept veins, for the number of parts of a bed, for the slab that a bed lies in
  by a preset's rule (faults 10, 13): add them.
- "Capillary: lumen under 10 um", while roles 3 and 8 have 9.8 um with a spread of exp(0.10 z):
  half of them change class by a hashed number, and all of them with the lumen trait. Define
  the class by role, as `kind` is.
- A place splits a capillary into two vessels between junctions; `strand` gives both the name
  of the edge, though they carry different flows (2 % of strands). Name a half by (edge, end).
- A site names an arterial and a venous pathway at once 22 to 36 times per eye within 3.2 mm
  (`c3_plan.py`); `pathway` and `meta["pathways"]` cannot tell them apart. Name by (type, site).
- "Main course" has no definition; it decides 4 to 6 names of 3,600 per eye. Say "the child of
  the larger flow, then of the lower site".
- `avascular_zone.outline_mm` is "the closed polygon through the nodes of the ring as written";
  a field that cuts the ring writes an open chain. Build the whole ring whenever a field
  touches it, or write the outline from the plan.
- Whether `tie_reach` is tested on the distance or on the distance less the bonus of a tip;
  where deep feeding places exist; the jitter and angle of the deep lattice; how the area "nearer
  to a foot than to any other and within 0.5 mm" is computed: say each.

### Minor

**28. "The pressure at every node" makes the solve ten times as large as it needs to be.** (M)
Place: 5.4 "per field"; section 9 (cost).
Evidence: `h1_solve_cost.py`. Three beds on 9 x 9 mm (the built region of a 6 mm field): every
piece node 716,000 unknowns, 1.6 s, peak 660 MB; junctions only 87,000, 0.3 s, 383 MB. For a
12 mm field about 2 million unknowns and 1.3 to 1.5 GB, against "under 1 GB".
Remedy: solve on junctions with the pieces of a vessel in series; pressures of inner nodes by
their share of the resistance.

**29. `tree_flow` per row cannot balance a segment that two ties leave.** (M)
Place: 1.1 (`EyePlan`), 5.4, rule 4; F1.
Evidence: reading. A tie enters at "a position on the segment"; the flow of the pieces of a
row steps down there. One number per row is the flow of its distal end only.
Remedy: the plan keeps the roots of ties per row in order; piece flows are made from them.

**30. The trees leave less pressure than the beds need in some eyes.** (U)
Place: 5.4 (arterial pressures "reported, not imposed"), F7, risk 19.
Evidence: `c3_plan.py`, `a4_venous_pressure.py`. Arterial tree at feeding roots 46 to 52 mmHg
(median), venous tree at draining roots 24 to 33; between neighbouring roots the trees leave
14 to 29 mmHg in the median. One bed takes 12 mmHg from place to place at 121 pL/s, a feeding
tie of 80 um 3, a draining tie 2. In eye 3011 less than 15 mmHg is left at 55 % of the places
and less than nothing at 5 %: there the arterial node of the table has a lower pressure than
the bed it feeds, in more than "the first piece".
Remedy: report per field the share of arterial roots whose tree pressure is below the solved
one, and decide whether `blood_flow` or the calibres of pathway vessels are to give.

**31. Collecting venules come out short of their count.** (M)
Place: 5.2, item 3 (`collecting_apart` 0.25, new); target E4.
Evidence: `c3_plan.py`, with "within 0.45 mm" read from tip to tip and one pass of the 0.25 mm
rule: 3.7, 2.6, 3.9, 2.4 feet per mm2 in the ring 0.5 to 1.4 mm (target 3 to 5; measured 3.5
to 4.3); the rule drops 16 to 22 feet per eye.
With 0.18 mm the four eyes have 4.1, 2.8, 4.5, 3.4; with 0.10 mm 4.1, 3.5, 4.5, 3.4.
Remedy: `collecting_apart` at 0.10 to 0.18 mm, calibrated with the cover on E4; say how both
distances are measured.

**32. Three statements of 3.1 and 3.2 that are not so.** (M)
Place: 3.1, step 5; 3.2, step 7.
Evidence: `f1_saturation.py`; reading. (a) A centre is decided by candidates within three to
four gaps after two passes, not two (a candidate is open or not by its neighbours' neighbours);
harmless, because what is saved lies 1.1 mm inside the built region. (b) The limit of 0.5 mm
bites below about 4.5 mm/mm2, not 9: at 5 to 9 the mesh is closed and 5 % long; at 3.7 it
leaves 1.8 with half of the junctions two-way; at 2 nothing. (c) One `cross_score` cannot
give three excesses (1.07, 1.09, 1.10); and "its two junctions stay joined by a way of at most
six vessels" does not say whether the way may use the other candidates that go in the same
round.
Remedy: correct (a) and (b); one score per bed; the way is looked for in the mesh without any
candidate of the round.

## What was attacked and held

So that an implementer knows what can be built on:

- **The generator** delivers its target: made over asked 0.99 to 1.02 from 11 to 44 mm/mm2,
  0.97 at 60 (`f1_saturation.py`). The lattice of 23 um does not saturate. `foam_length` 1.945
  holds.
- **The ring** of growth on the outline of units is one closed chain in 8 eyes of 8, and B1 is
  met (31.6 ± 0.9 mm/mm2).
- **The sleeve beside arteries** meets I1, I2 and I3 on eight eyes; the author's account of
  where the border falls is right.
- **The lattice of places** is as even on the generator's honeycomb as on the mesh of E10
  (0.87 against 0.86), and density noise of 0.10 does not hurt it.
- **Venous pressures as boundary condition** do not spoil it: with the spread measured on real
  venous trees (a root and its four nearest differ by 3.4 to 7.5 mmHg in the median) SD over
  mean goes from 0.87 to 0.89 (0.92 at the upper end), and no draining place gives blood
  (`a4_venous_pressure.py`).
- **The demand of a feeding cell** is 330 to 500 pL/s in the macula, as the author says; F3 is
  within reach at 0.25 mm.
- **Ties of the lattice** are short (75 to 80 um in the median) and nearly every cell finds a
  vessel within 0.30 mm; no tie of the lattice crosses the avascular zone in four eyes (the
  ties of tips were not checked for this).
- **The engine names** that the specification relies on exist; `network.provenance` has no
  time stamp, so identical bytes are possible; the fibre axis and the layer formulas of 2.1
  are units' and growth's code, term for term.
- **Cost of the plan**: a whole eye is 61,700 rows, 3.4 m of vessel, 317,000 pieces of 12 um.

## Files

All under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/`:

- `spec_attack.md`: this report. `spec_attack_log.md`: the running log.
- `attack_work/speclib.py`: the rig. `attack_work/protos/`: the byte copies it uses.
- `attack_work/s1_fields.py` (fault 1); `a1_fovea.py`, `a1_picture.py`, `a1_*.json`,
  `a1_4242_fovea.png` (11); `a2_ring_flow.py`, `a2_*.json` (21); `a3_e10_on_generator.py`,
  `a3_e10_on_generator.json` (12); `a4_venous_pressure.py`, `.json` (30, and what held);
  `b1_sleeve.py`, `b1_picture.py`, `b1_*_2.3_spec.json`, `b1_*_2.3_arteries.json`,
  `b1_4242_sleeves.png`, `r1_render_sleeves.py`, `r1_4242_sleeves_instrument.png` (10, 16, 22); `c1_places_far.py`, `c1_*.json` (2); `c2_thin_retina.py`,
  `.json` (9); `c3_plan.py`, `c3_*.json` (3, 18, 27, 30, 31); `f1_saturation.py`, `.json` (2,
  32); `g1_depth.py`, `.json` (13, 23); `g2_vessels_in_zone.json`, `g3_cap.json` (14);
  `h1_solve_cost.py`, `h1_solve_cost.jsonl` (28); `k1_courses.py`, `k1_courses.json`,
  `k2_terminal_arterioles.json` (15, 19); `k3_misc.py`, `.json`; `k4_removed_extent.json` (16);
  `k5_disc_depths.json` (23); `k6_disc_edge.json` (17); `k7_test_field.json` (24);
  `t20_caliber.py`, `.json` (26).
