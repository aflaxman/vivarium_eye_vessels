# The blind panel of the three capillary designs, scored

Scored on 3 December 2026 from the three ratings files and the key, by the writer of the
specification, who rated nothing. Scripts and all numbers:
`spec_work/score_panel.py`, `spec_work/panel_scores.json`, `spec_work/panel_tables.txt`
(this folder). The running log of this work is `spec_log.md`.

## 1. The result in five sentences

1. Every rater told every real tile from every simulated tile: the lowest score of a real
   tile was 80, 68 and 70 (raters 1, 2, 3), the highest score of a simulated tile 12, 15 and
   12. No tile of any design, slab or device was scored above 50, and none was near 50.
2. The three designs lie 1 to 3 points above a stand-in network that has no capillary model
   worth the name (mean probability of being real: mesh 7.9, units 7.5, growth 6.2, stand-in
   4.9; real exports 89.6).
3. The designs differ from each other only in the deep slab, and by little: mesh 10.3, units
   9.1, growth 7.2, stand-in 4.9. In the superficial slab all four lie between 4.8 and 6.0.
4. What the raters wrote says more than what they scored: the same faults are named for
   every design, and half of them are faults of the instrument prototype, of the way the
   slabs were cut and of the vessel trees, which the three designs share.
5. The panel therefore decides nothing between the designs by itself. It does say what a
   capillary model has to show before a slab can pass, and that is used in the specification.

## 2. What was shown and to whom

- 64 tiles of 608 x 608 pixels, each a 3 x 3 mm field at the fovea: 32 real, 32 simulated;
  32 superficial slabs, 32 deep slabs.
- Real: 8 healthy right eyes of OCTAGON (Topcon Triton) and 8 right eyes of AROMA graded
  "Good" (Zeiss PLEX Elite), each with its superficial and its deep slab (the Zeiss deep slab
  with projections removed). 16 different eyes among the 32 real tiles, each seen in both
  slabs. No ROSE image.
- Simulated: the networks of mesh, units and growth for seeds 2001 and 57, and the stand-in
  for seeds 2001 and 2003, each through the instrument prototype with the presets
  `triton_3mm` and `plex_3mm`, superficial and deep. That is 8 tiles per design: 2 eyes x 2
  presets x 2 slabs.
- Slabs were cut by bed label: superficial = nerve fibre layer bed and superficial bed,
  deep = intermediate and deep bed together.
- Three raters, all AI vision models, each working alone on the tiles folder. Each gave per
  tile a probability of being a real export (0 to 100), a score for anatomy and one for the
  instrument (the raters used 2 to 9; rater 2 defines 9 as "nothing unnatural" and 2 as
  "wrong in kind" for anatomy, 9 as "noise, grain and artifacts as a device gives them" and
  3 as "clean drawing with noise sprinkled on" for the instrument), and a reason in words.
  192 scores in all.

## 3. Scores

Each cell of the tables B and C reads: mean probability of being real; share of scores above
50; mean anatomy score; mean instrument score. A "score" is one rater on one tile, so a cell
of table A with 4 tiles holds 12 scores.

**A. By group and slab, three raters together**

| Group | Slab | Tiles | Mean probability of being real (lowest to highest score) | Scored above 50 | Anatomy | Instrument |
|---|---|---|---|---|---|---|
| real exports | superficial | 16 | 92.2 (85 to 97) | 100 % | 9.0 | 8.3 |
| real exports | deep | 16 | 87.0 (68 to 96) | 100 % | 8.3 | 7.9 |
| real exports | both | 32 | 89.6 (68 to 97) | 100 % | 8.7 | 8.1 |
| mesh | superficial | 4 | 5.5 (3 to 8) | 0 % | 2.8 | 3.8 |
| mesh | deep | 4 | 10.3 (4 to 15) | 0 % | 3.4 | 4.3 |
| mesh | both | 8 | 7.9 (3 to 15) | 0 % | 3.1 | 4.1 |
| units | superficial | 4 | 6.0 (4 to 10) | 0 % | 2.5 | 3.9 |
| units | deep | 4 | 9.1 (4 to 12) | 0 % | 3.1 | 4.1 |
| units | both | 8 | 7.5 (4 to 12) | 0 % | 2.8 | 4.0 |
| growth | superficial | 4 | 5.1 (3 to 8) | 0 % | 2.5 | 3.8 |
| growth | deep | 4 | 7.2 (3 to 10) | 0 % | 2.6 | 4.0 |
| growth | both | 8 | 6.2 (3 to 10) | 0 % | 2.5 | 3.9 |
| stand-in | superficial | 4 | 4.8 (2 to 8) | 0 % | 2.6 | 3.8 |
| stand-in | deep | 4 | 4.9 (2 to 10) | 0 % | 2.4 | 3.7 |
| stand-in | both | 8 | 4.9 (2 to 10) | 0 % | 2.5 | 3.7 |

**B. By device (real) or instrument preset (simulated)**

| Group | Slab | Topcon (real: Triton; simulated: preset `triton_3mm`) | Zeiss (real: PLEX Elite; simulated: preset `plex_3mm`) |
|---|---|---|---|
| real exports | superficial | 94.3; 100 %; 9.0; 8.8 (8 tiles) | 90.0; 100 %; 9.0; 7.9 (8 tiles) |
| real exports | deep | 92.8; 100 %; 9.0; 8.5 (8 tiles) | 81.2; 100 %; 7.7; 7.3 (8 tiles) |
| mesh | superficial | 4.8; 0 %; 2.7; 3.7 (2 tiles) | 6.2; 0 %; 2.8; 4.0 (2 tiles) |
| mesh | deep | 9.3; 0 %; 3.5; 4.0 (2 tiles) | 11.3; 0 %; 3.3; 4.7 (2 tiles) |
| units | superficial | 4.8; 0 %; 2.2; 3.8 (2 tiles) | 7.2; 0 %; 2.8; 4.0 (2 tiles) |
| units | deep | 7.7; 0 %; 3.2; 3.7 (2 tiles) | 10.5; 0 %; 3.0; 4.5 (2 tiles) |
| growth | superficial | 4.2; 0 %; 2.3; 3.5 (2 tiles) | 6.0; 0 %; 2.7; 4.0 (2 tiles) |
| growth | deep | 6.0; 0 %; 2.7; 3.7 (2 tiles) | 8.5; 0 %; 2.5; 4.3 (2 tiles) |
| stand-in | superficial | 3.2; 0 %; 2.5; 3.5 (2 tiles) | 6.5; 0 %; 2.7; 4.0 (2 tiles) |
| stand-in | deep | 2.0; 0 %; 2.0; 3.0 (2 tiles) | 7.8; 0 %; 2.8; 4.3 (2 tiles) |

**C. By rater**

| Group | Slab | Rater 1 | Rater 2 | Rater 3 |
|---|---|---|---|---|
| real exports | superficial | 92.5; 100 %; 9.0; 8.1 | 93.6; 100 %; 8.9; 8.4 | 90.5; 100 %; 9.0; 8.5 |
| real exports | deep | 89.8; 100 %; 8.5; 8.0 | 87.9; 100 %; 8.4; 8.0 | 83.4; 100 %; 8.2; 7.7 |
| mesh | superficial | 5.0; 0 %; 3.2; 4.0 | 5.5; 0 %; 2.5; 4.0 | 6.0; 0 %; 2.5; 3.5 |
| mesh | deep | 8.2; 0 %; 3.0; 4.0 | 11.8; 0 %; 4.2; 4.5 | 11.0; 0 %; 3.0; 4.5 |
| units | superficial | 5.2; 0 %; 2.5; 4.0 | 6.0; 0 %; 2.5; 4.2 | 6.8; 0 %; 2.5; 3.5 |
| units | deep | 8.0; 0 %; 3.0; 4.0 | 8.8; 0 %; 3.2; 4.0 | 10.5; 0 %; 3.0; 4.2 |
| growth | superficial | 5.2; 0 %; 3.0; 4.0 | 4.5; 0 %; 2.0; 3.8 | 5.5; 0 %; 2.5; 3.5 |
| growth | deep | 5.8; 0 %; 2.0; 4.0 | 7.5; 0 %; 3.0; 4.0 | 8.5; 0 %; 2.8; 4.0 |
| stand-in | superficial | 5.2; 0 %; 3.2; 4.2 | 4.2; 0 %; 2.0; 3.5 | 5.0; 0 %; 2.5; 3.5 |
| stand-in | deep | 6.0; 0 %; 2.5; 4.0 | 3.8; 0 %; 2.2; 3.5 | 5.0; 0 %; 2.5; 3.5 |

**D. The three designs against each other on matched tiles.** Tiles of the three designs
that show the same eye through the same preset in the same slab form a triple (8 triples,
24 comparisons per pair of designs: 8 triples x 3 raters).

| Pair | Slab | First higher | Second higher | Equal | Mean difference |
|---|---|---|---|---|---|
| mesh against units | superficial | 1 | 6 | 5 | -0.50 |
| mesh against units | deep | 6 | 0 | 6 | +1.25 |
| mesh against growth | superficial | 5 | 3 | 4 | +0.42 |
| mesh against growth | deep | 12 | 0 | 0 | +3.08 |
| units against growth | superficial | 7 | 1 | 4 | +0.92 |
| units against growth | deep | 10 | 0 | 2 | +1.83 |

| Eye | Preset | Slab | mesh (tile: raters 1, 2, 3) | units | growth |
|---|---|---|---|---|---|
| seed 2001 | plex_3mm | deep | 035: 12, 10, 12 | 045: 12, 8, 10 | 016: 8, 8, 10 |
| seed 2001 | plex_3mm | superficial | 033: 5, 5, 8 | 028: 6, 5, 8 | 046: 6, 5, 8 |
| seed 2001 | triton_3mm | deep | 057: 5, 12, 10 | 023: 4, 10, 10 | 027: 3, 8, 8 |
| seed 2001 | triton_3mm | superficial | 062: 6, 3, 4 | 021: 4, 4, 4 | 044: 4, 3, 3 |
| seed 57 | plex_3mm | deep | 050: 12, 10, 12 | 051: 12, 9, 12 | 040: 9, 8, 8 |
| seed 57 | plex_3mm | superficial | 048: 5, 6, 8 | 047: 7, 7, 10 | 056: 6, 4, 7 |
| seed 57 | triton_3mm | deep | 029: 4, 15, 10 | 053: 4, 8, 10 | 038: 3, 6, 8 |
| seed 57 | triton_3mm | superficial | 019: 4, 8, 4 | 003: 4, 8, 5 | 022: 5, 6, 4 |

**E. Agreement of the raters.** On the real tiles the three raters order the tiles alike
(rank correlation 0.83, 0.88, 0.94 for the three pairs of raters). On the simulated tiles
raters 2 and 3 agree (0.82) and rater 1 agrees less with either (0.30 with rater 2, 0.55
with rater 3). In the deep slab raters 2 and 3 put mesh first, units second, growth third
and the stand-in last (mean ranks among the 16 simulated deep tiles: 2.8, 7.0, 9.9, 14.4
and 4.2, 5.4, 10.6, 13.8); rater 1 puts mesh and units together (6.2, 6.8) and growth with
the stand-in (10.5, 10.5).

## 4. The reasons the raters gave

The raters agree on these almost word for word. For every group the words are theirs,
shortened; tile numbers in brackets.

### 4.1 Real exports

Superficial: trees that taper through four or five orders, a dense irregular wavy capillary
mesh that fills every gap up to the avascular zone, capillaries that run radially near the
fovea, a capillary-free strip beside the arterioles, a zone that is an irregular polygon
bounded by a ring of terminal capillary loops and different in every eye, grain as the
device gives it, white broken motion lines. Deep, Topcon: grainy dotted capillaries in
lobules, fans and vortices that converge on short, branching, tapering stems, a zone with a
ragged gradual edge, black shadows or textured copies of the large superficial vessels.
Deep, Zeiss: dim worm-like tapering pieces in feathery combs and leaf-like units, a large
ragged dark zone. The lowest real scores (68 to 72) are dim Zeiss deep slabs, called "a poor
scan, not a drawing".

### 4.2 What is said of every simulated tile, whatever the design

These hold for the stand-in as for the three designs, so they are not judgments of a
capillary design:

- **The trees** (the node table of the package, the same in all four): smooth tubes of
  constant width with little taper, only two or three calibers and nothing between trunk and
  capillary, blunt ends, trunks that pass within 0.3 to 0.5 mm of the centre, trunks that
  close into arcades. Rater 1 measured that the amount of wide vessel is not the fault
  (structures of 7 pixels or more cover 0.4 to 2.7 % of the frame, inside the real 0.6 to
  3.3 %) but that wide and medium vessels end at the same distance from the fovea (ratio of
  the two distances 0.9; 0.65 in real tiles).
- **The avascular zone**: no terminal ring and no border in the superficial slab ("a round
  shaded disc", "a smudge", "a soft blob", all 16 simulated superficial tiles); in the
  Topcon deep slab a round disc of bright speckle inside a darker ring, in the Zeiss deep
  slab only a soft dimming. The speckled disc is made by the layer model that the tile maker
  had to give the instrument (flat layers with a steep pit), not by any design.
- **The instrument**: lines of even brightness without grain, glow, regular beads of
  brightness along the trunks (Zeiss preset), blotchy noise in blobs with bright dots and a
  regular weave, one even grey hairline per picture through the middle of the zone, smooth
  grey bands in the deep slab where a real slab has a dark shadow or a textured copy.
  Instrument scores are 3.7 to 4.1 for all four groups against 8.1 for real exports.
- **No capillary bed in the superficial slab**: in the Zeiss preset the superficial tiles of
  all three designs show "no capillary bed", "noise in place of capillaries", "capillaries
  only as twig scraps" (028, 033, 046, 047, 048, 056), the same words as for the stand-in
  (001, 014). In the Topcon preset the beds show only "in patches" or as "a faint cobweb".
  The tile maker measured why: the capillaries are faint beside the wide vessels (mean grey
  of the simulated superficial slabs 50 and 39 against 74 and 55 in real ones), the
  intermediate bed is missing from the superficial slab although the devices' own slab rules
  would put it there, and the instrument dims slow capillaries.

### 4.3 What is said of each design

| | Superficial slab | Deep slab |
|---|---|---|
| **mesh** | "Fine irregular mesh in patches, the least artificial of the drawn capillary beds" (062, rater 1); "polygon cells plus odd concentric arcs beside a trunk" (019); "cobweb that thins toward the middle" | "Open-loop network, less regular than the polygon kind" (057); "most even of its kind, yet smooth closed loops" (029); "sparse wavy network thinning out towards a round shaded centre; no lobules or collecting channels" (035); "thin unbroken closed cells of even dim brightness" (050); "wide empty ring round the zone" (029) |
| **units** | "Hair-thin capillaries crossing like loose fibres with free ends" (003); "hair-like free-ending sprouts instead of a capillary mesh" (021); "many small vessels crossing without joining" (021); "tangle of thin twigs crossing each other and the trunks" (021); "tufts of twigs" (047) | "Smooth closed loops with very bright clumps" (023); "clumps of thick bright net" (053); "tangle of glowing wiggly wires with saturated stretches, no lobules" (023); "sparse tortuous lines with gaps of pure noise" (045); "sparse broken net with node blobs" (051) |
| **growth** | "Faint regular polygon mesh in patches" (022); "fine honeycomb between smooth tubes" (022); "honeycomb in islands" (044); "foam only in patches, twigs ending blind" (044) | "Asterisk nodes with straight spokes and clusters of closed polygons" (027); "spider nodes with straight spokes and saturated hubs" (027); "asterisk nodes at regular spacing" (038); "net in islands with star nodes, wide empty areas" (016, 040); "capillaries only in scattered clusters ...; pattern fits no real dropout" (040) |
| **stand-in** | "Closed polygon mesh like cracked glaze over the whole field, cells too regular" (026); "even honeycomb" (037) | "Honeycomb of equal cells edge to edge" (042, 060); "perfectly even polygon foam"; "no lobules or fans" (005, 041) |

Read together:

- **No design has the order of a real deep slab.** All three raters say of all three designs
  "no lobules", "no fans or vortices converging on collecting venules". Rater 2: a real
  vortex is "a fan of curved capillaries converging over 100 to 200 um"; what growth draws in
  its place is "bright blobs with five to eight straight spokes, about 40 to 60 um across".
- **Closed cells of one line width** are named for all three and for the stand-in. Mesh is
  called the least regular of them, the stand-in the most.
- **Gaps and islands in the deep slab** (growth 016, 040; units 045, 051) are not missing
  capillaries. The tile maker showed (growth, eye 57) that the nets are complete when every
  lumen is rendered at full signal: a third of the capillaries get less than half of their
  signal because the design's flow is slow and uneven and because the instrument divides the
  mean speed of the blood by a reference speed of red cells. So this reason is a judgment of
  the flow of a design, as the instrument reads it, and growth, whose flow is the slowest
  (11 pL/s per capillary against 19 to 22 in the other two), pays most.
- **Free ends and vessels that cross without joining** are named for units only, in its
  Topcon superficial tiles (003, 021): its capillaries of the nerve fibre layer do not join
  each other, and it adds the most arterioles and venules of its own (85 and 76 crossings of
  an artery and a vein between vessels of 12 um or more in a 3 mm field, where the node
  table has 56 and 30).

## 5. What the panel supports, and what it does not

**It supports:**

1. *No design, through this instrument and this way of cutting slabs, passes for a real
   export, in either slab or device.* The separation is complete for each of three raters
   (lowest real score 68, highest simulated score 15), and the raters name concrete,
   checkable reasons.
2. *A capillary model matters only a little to that verdict today.* The stand-in, whose beds
   are three crude even meshes at fixed depths, is scored 4.9 where the designs are scored
   6.2 to 7.9. Most of what gives a tile away is shared by all four: the trees, the zone
   without a ring, the instrument.
3. *An even honeycomb is the worst deep bed.* Raters 2 and 3 put the stand-in's deep tiles
   last among the simulated ones, and all three give its Topcon deep tiles the lowest score
   of the panel (2, 2, 2 twice). Broad loop sizes and wiggly strands (mesh) are scored
   highest.
4. *The star drawn for a vortex and the patchy flow cost growth its deep slab.* Growth is
   below mesh in 12 of 12 matched deep comparisons and below units in 10 of 12, and the
   reasons given are the asterisk nodes and the islands.
5. *What a real slab has and no design has*, in the raters' words: a terminal ring of
   capillary loops round a zone of irregular outline, a capillary bed that fills every gap,
   capillaries that run radially near the fovea, lobules and fans in the deep bed that
   converge on tapering stems, density that varies over the field, a calibre hierarchy
   between trunk and capillary.

**It does not support:**

1. *A ranking of the three designs.* The differences are 1 to 5 points on a scale of 100, at
   its floor, on 4 tiles per design and slab from 2 eyes. In the superficial slab there is no
   difference at all. In the deep slab the order mesh, units, growth is the same for raters 2
   and 3, but rater 1 does not separate mesh from units, and the order follows the flow of
   the designs as the instrument renders it as much as their geometry.
2. *Any statement about one bed.* The deep tiles hold the intermediate and the deep bed
   together, as the task defined them. By the presets' own depth rules the intermediate bed
   would lie in the superficial slab of both devices. So no rater has seen a deep bed alone,
   and the simulated superficial tiles lack a bed that the real ones hold.
3. *Any statement about anatomy as measured.* The raters judged a look. The length per
   area, the loop areas, the depths and the wiring of the designs are in `anatomy.md`; a
   design can be nearest there and lowest here (growth).
4. *Independence of the scores.* Raters 2 and 3 sorted the tiles into about ten "looks"
   and scored by look, so the 32 simulated tiles are a handful of judgments, not 32. The
   simulated tiles show three eyes many times (eye 2001 in 16 tiles), with the same trees,
   field centre and motion line in every design; all three raters saw that and say they did
   not use it, which cannot be checked.
5. *A comparison with the stand-in on equal terms.* The stand-in has no speeds and was
   rendered with every lumen at full signal; the designs were rendered with their speeds.
   One display factor per device and kind of slab was fitted by the tile maker on the design
   tiles (1.81 for the Topcon deep slab).
6. *What human graders would say.* The raters are three AI vision models. They are not
   ophthalmologists or trained graders, and three of them are one kind of judge three times.
   Their complete agreement on real against simulated is strong because the difference is
   gross; their small differences between designs are not.

## 6. What the specification takes from the panel

- The panel is not used to choose between the designs. Where the anatomy judge and the
  engineering judge decide, they decide.
- The raters' reasons become requirements with a test (specification, sections 3 and 7):
  one terminal ring of closed loops on an outline that differs from eye to eye; deep-bed
  units that converge on a collecting venule through curved, tapering venules over 0.1 to
  0.2 mm, and no stars; loop sizes with a broad distribution; no capillary that ends blind
  and no capillary-calibre vessel that crosses another in one bed without a junction, except
  where the specification says so and labels it; and a bound on the share of capillary
  length that runs slowly enough to lose its signal.
- The thin drawn twigs are treated as the task allows (specification, section 4), because
  the calibre hierarchy and the crowding at the fovea are named in all 16 simulated
  superficial tiles.
- A next panel has to be built so that it can rank beds: one tile per simulated eye, slabs
  cut by depth with the layer model of the network, the deep bed alone as well as the deep
  complex, a rendering with every lumen at full signal beside the one with speeds, and the
  same treatment for the control. These are in the list of open risks.
