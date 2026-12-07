# The truth in depth in the OCTA data set of the package: specification

Finished on 5 December 2026, 11:57 UTC.

**What it specifies, in five lines.**
1. For every scene of an OCTA data set (one eye, one field, one preset): the four files of its network, always.
2. One truth volume a scene: for every voxel (one A-scan across, 5 um deep, counted from the inner limiting
   membrane) how much of it is lumen, a hard label, and the piece, kind, bed and calibre of the widest vessel in
   it, drawn from the network as tubes in space by one rule and from nothing else.
3. Beside it, and never called truth: what the instrument's depth cells hold over the field, and for every scan
   what that scan could show.
4. The crossings of arteries and veins as a table, with which vessel is on top in the volume.
5. The modules, doors, tests, sentences of the README, entries of the data dictionary and places in the documents
   with which this enters format version 1 of the data set. Nothing of a signal volume.

**What it rests on.** The plan for three dimensions (decision D28; `three_d/spec_truth/inputs/plan_of_the_judge.md`),
its steps 3 (package form) and 6. The scratch form of the voxel truth (`three_d/exp1/truth`), built for the first
experiment and checked by someone who did not build it. The instrument's branch `wip/octa-instrument`, read at
commit 772b677 for the draft and at commit 4eef793 for the answers to its readers (between the two, seven lines of
`octa/acquire.py` differ and nothing else under `octa/`). The port's branch `wip/capillary-port` at commit 0b83394.

**Its state.** A specification that two readers attacked and that was answered: section 15 has every finding and
what was changed, section 16 what was checked and what was not. Nothing of it is built, and no branch was changed
for it.

## 0. What this text is, and how it cites

**What it is for.** From this text the truth in depth can be built into the package and into the data set that
`octa_dataset` writes: product T of the plan for three dimensions (decision D28), its steps 3 (package form) and 6.
T is, for every scene of a data set: the four files of its network, one truth volume that gives every voxel what the
network has there, drawn as true tubes in space, and the crossings of arteries and veins. The signal volume V of the
plan is left its place (section 10) and nothing of it is specified here.

**What binds.** The plan: the A-scans of the scene across and depth cells of 5 um from the inner limiting membrane; the
arrays it names; "the wider has it"; per scan what the scan could show; the crossings from the network's description;
the network's files always; the truth enters format version 1 of the OCTA data set before that version is reviewed
(the plan's decision 2). Where this text adds to the plan's list or parts from a sentence of it, it says **ADDS** or
**PARTS** and gives the measurement.

**How a source is cited.**
- `PLAN` = `three_d/spec_truth/inputs/plan_of_the_judge.md`. `ST 3.2` = section 3.2 of
  `three_d/spec_truth/scope_truth.md` (the scratch form of the voxel truth as built and checked, with file and line).
  `SP 21` = statement 21 of `three_d/spec_truth/scope_package.md` (the package as it stands, with file and line).
- `[R]`, `[U]`, `[M]` = number files of probes in `three_d/spec_truth/design_rule/`, `design_user/` and
  `design_maintainer/`; the file is named at the number. `[K]` = `three_d/spec_truth/write/check_readme_lines.json`
  (the lines of code of section 7.5, run on a planted data set of 8 x 8 A-scans, a right and a left eye; no eye, no
  instrument). `[F]` = `three_d/spec_truth/write/probe_form_eye600{1,5}_plex_3mm.json`: a truth file and a cells
  file written in exactly the form of this text for each of two prototype eyes (the scratch tubes with their chord
  ends rounded; `layer` from eight surfaces; `shown` not made), and the same lines run on them.
- `W:` = the instrument's branch (`wip/octa-instrument`, commit 772b677), `P:` = the port's branch
  (`wip/capillary-port`, commit 0b83394), `SI` = the instrument's specification (`instrument_spec_v3.md`). A line
  of the instrument's branch that an answer to a reader cites was read at commit 4eef793.
- `[A]` and `[B]` = number files of the two readers of the draft, in `three_d/spec_truth/attack_numbers/` (the
  equalities and costs made again on six prototype eyes on the grid of this text) and
  `three_d/spec_truth/attack_build/` (the rule built again from its words). `[X]` = number files of the answers, in
  `three_d/spec_truth/fix/`: `blink_again.json`, `flow_factor_zero.json`, `numeric_again.json`,
  `flow_factor_of_drawn_scans.json`, `readme_lines_mended.json`, `spare_at_the_edge.json`, each beside the script
  that made it.
- **Every eye behind a number is a simulated prototype network** (`eye6001_3mm_fovea` to `eye6006_3mm_fovea`), read
  through `scene.legacy_network`: not an eye of the package, flow not solved, kinds 1 and 2 include the arterioles and
  venules of the beds, six surfaces, an inner surface that is a plane. Unless a line says otherwise the preset is
  `plex_3mm` (300 A-scans, 10 um; under no notice). Numbers taken on the pattern of `angiovue_3mm` are counts, sizes,
  seconds and volumes of tubes; none is a number of that preset.
- "Assumed" marks a value without a measurement; "my arithmetic" a number computed by hand.
- **On which grid a number was taken.** A number cited from `ST` was measured on a pattern of 304 A-scans without
  the rounding of R3.4, and three of them (84 %, 4.1 % and 21.6 %, ST 3.5) are sums over eight 3 mm fields. Where
  a number was made again on the grid of this text (300 A-scans of 10 um, 64 cells, rounded chords), that number
  stands and says `[A]`.

**Words.** A *scene* is one eye, one field and one preset; `<prefix>` is its name. A *scan* is one acquisition of a
scene; `<id>` is its name (SP 2, 3). A *piece* is one row of the segment table of a network: a straight stretch
between two nodes. A *depth cell* is 5 um of depth. A *sample line* is a line along the beam on which lumen is
measured. A *unit* is 1/20480 of a voxel.

## 1. The grid

**R1.1 Across: the A-scans of the scene at rest.** A volume has `a_scans` rows and `a_scans` columns at the pitch
`1000 field_mm / a_scans` um; row 0 is the superior edge and column 0 has the smallest x, as in every picture.
*Reason:* in all six presets a picture has one pixel an A-scan (SP 6), so voxel (k, i, j) lies under pixel (i, j) of
every picture and label of a scan that did not move; `kind`, `bed` and `piece` cannot be resampled.
*Where that does not hold:* a run may give a preset another number of export pixels (`--params`; up to 1,024 on at
most 512 A-scans, `W:octa/dataset.py:1231-1241`; the tests of the command do, `W:tests/test_octa_dataset.py:880-888`).
Its pictures and labels are then resampled (`W:octa/labels.py:1766-1772`, bilinear). The volumes stay on the
A-scans; the row of a scene says `pixels`, and R1.6 says what then holds.

**R1.2 Along depth: cells of 5 um below the inner limiting membrane of the layer model.** Cell number c holds the
depths from 5 c to 5 c + 5 um; c may be negative. Depth 0 is the zero of the column `depth` of the network, not the
surface `z_ilm` of a layer file (SP 62), so the volume is flat at its top. The cells are the instrument's
(`raster.DZ_UM`, SP 59). A voxel is a half-open box. Of its six faces it has three: its top, its superior face
and its face of smaller x (in a volume as it is drawn, before a flip); a place on one of the three others belongs
to the next voxel. The raster decides this in whole steps along depth (R3.4) and by rounding down in the
coordinates of the grid across (R3.7), where rows are counted downward from the superior edge and columns from the
smallest x, as the instrument counts its fine pixels (`W:octa/scene.py:350-362`).

**R1.3 The reach: one standard axis, which grows in whole blocks only where a lumen needs it.** A file begins at cell
`FIRST_CELL` = -4 (20 um above the membrane) and has `CELLS` = 64 cells (to 300 um). If a lumen of a piece that can
reach the field lies above or below (node depth less or plus the lumen radius), the axis grows by blocks of 16 cells,
upward or downward, until it holds every lumen. More than `MOST_CELLS` = 128 cells (assumed) are refused (R8.6). Every
file and every row says `first_cell` and `cells`, and the README prints how many scenes have the standard axis.
*Reason:* index k then means one depth in every standard file and the files stack into a batch; 64 can be halved
six times; the axis rests on nothing of a preset; no lumen is ever cut or left out. *Measured:* lumen between 0 and
175 to 185 um in three 3 mm fields ([U] `probe_file_eye600{1,3,5}_plex_3mm.json`); the walls of six 3 mm fields
between 3.2 and 182 um (ST 3.7); the scene of the one 6 mm prototype field that was drawn has 52 cells (ST 1.3),
which end at 250 um if they begin at cell -2 as at 3 mm (my arithmetic), and its lumens end above that. Empty cells
cost a thousandth on disk: as half floats `lumen` packs to 1,024,817 bytes on 64 cells and to 1,025,618 on the
scene's own 68 ([U], eye 6001); as whole units on 64 cells it packs to 1,041,797 ([F]). The files of six eyes on
the standard axis leave no lumen outside and hold lumen in their planes 4 to 38, 39 or 40 ([A]).
*Assumed, measured by the pilot (package F):* that the standard axis holds the eyes of the package at 6 mm and
about the disc, and that no lumen rises more than 20 um above the membrane.

**R1.4 A file says its grid in two arrays, in the order of its axes.** `origin_mm` holds the place of the centre of
voxel (0, 0, 0): its depth, its y and its x. `step_mm` holds what one step along each axis adds: to the depth
(0.005), to y (negative: rows run from superior down), to x (negative in an eye that is written as a left eye). Both
are 64-bit numbers at full precision, in the frame of the network's node table. So

    depth_mm, y_mm, x_mm = origin_mm + (k, i, j) * step_mm
    (k, i, j) = floor(((depth_mm, y_mm, x_mm) - origin_mm) / step_mm + 0.5)     # elementwise

without a branch for a left eye. The same six numbers stand in the row of the scene (7.3), and a test holds them
equal. `first_cell` gives the instrument's number of cell 0 of the file, `lines` the sample lines along one side of
an A-scan (R3.2). *Reason:* a file that is copied out of its data set still says where its voxels are; one
convention (centres, axis order) for all three axes; `abs(step_mm)` is the spacing that array tools ask for.
*Checked:* the two lines find the voxel of each of 200 planted nodes, in a right and in a left eye ([K]).
*One limit, said in the dictionary and in the README:* the two lines compute in millimetres, where 0.005 and most
pitches are no binary fractions. For a place inside a voxel they give that voxel. For a place on a face of a
voxel, or within a last digit of one, they may give either neighbour, in any eye and along any axis. Of the 63
faces between the cells of the standard axis the second line puts 5 into the cell above (the depths 0.145, 0.15,
0.205, 0.21 and 0.215 mm; both readers and [X] `numeric_again.json` found the same five). Of the faces between
the columns of a right eye it gives 21 of 303 to the column before on 304 A-scans over 3 mm, 15 of 319 on 320, 30
of 399 on 400 A-scans over 6 mm, 32 of 499 on 500, and none on 300 A-scans with the centre at 0 ([X]; the first
three also [A]). The raster itself decides in um and in whole steps (R1.2). Nodes do lie on faces: 1,118 of the
147,930 nodes of prototype eye 6001 have a depth of exactly 0.01 mm ([B]). A test plants its nodes off the faces.

**R1.5 A left eye.** Every array of a volume file that has a column axis is flipped along that axis as it is
written, as the pictures are (SP 5); `origin_mm[2]` and `step_mm[2]` then say so. The files of the network are not
flipped (SP 53). The line that flips a label today, `stored[:, ::-1]` (`W:octa/dataset.py:2658-2662`), turns the rows
of an array of three axes: volumes are flipped by `truth.flipped` (R8.2), which the dictionary's `axes` steer. It gives
views and copies nothing; the writer makes an array contiguous as it packs it.

**R1.6 Pictures on another grid.** For a scene with `pixels` other than `a_scans`, voxel (k, i, j) does not lie
under pixel (i, j) of a picture or a label. A pixel and a voxel then meet in millimetres only: by the lines that
the README has today for the centre of a pixel (`pixel_um`, `W:octa/dataset.py:4683-4690`) and by the two lines
of R1.4. The equality with the 2D lumen label (4.1, 7) is claimed for scenes with `pixels == a_scans` only, the
README counts both kinds of scene (7.5, sentences 9 and 12), and its lines of code pick a scene of the first kind.

## 2. What a voxel holds

One file a scene, `truth/<prefix>.npz`. Every volume array has the axes (depth, row, column) and the shape
(`cells`, `a_scans`, `a_scans`), so `array[k]` is an en face plane.

| array | type | unit, codes | no vessel | meaning | a voxel that several pieces claim |
|---|---|---|---|---|---|
| `lumen` | uint16 | units; the share is `lumen / 20480` | 0 | The part of the voxel that lies inside the lumen of any piece: the steps of its sample lines that do (R3.4), each place counted once. A lumen of less than one step on every line can be 0. | the union: counted once |
| `vessel` | uint8 | 0, 1 | 0 | The hard label of the data set: 1 where `lumen >= 10240` (half of the 20,480 units of a voxel) or a centre line passes (`centreline >= 0`). **ADDS** | either makes it 1 |
| `piece` | int32 | row of `networks/<prefix>_segments.parquet` | -1 | The widest piece with lumen in the voxel. | the larger lumen radius; among equals the earlier row |
| `kind` | uint8 | 1 artery, 2 vein, 3 capillary | 0 | The kind of `piece`. | as `piece` |
| `bed` | int8 | 0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, 4 between beds | -1 | The bed of `piece`. **Every drawn artery and vein has bed 1**, wherever it lies: the role table of the exchange format says so (`P:retina/interchange.py:216-217`). Bed 1 is therefore not "the superficial capillaries". | as `piece` |
| `calibre_um` | float32 | um | 0 | The lumen diameter of `piece`: `float32(2.0 * (radius * 1000.0))` of its row. | as `piece` |
| `centreline` | int32 | row of the segment table | -1 | The widest piece whose axis passes through the voxel (R3.7). **ADDS** | the larger lumen radius; among equals the earlier row |
| `kinds` | uint8 | bits: 1 artery, 2 vein, 4 capillary | 0 | Every kind that has lumen in the voxel. **ADDS** | all are named |
| `beds` | uint8 | bit `1 << bed` | 0 | Every bed that has lumen in the voxel; the bit of bed 1 also for every drawn artery and vein. **ADDS** | all are named |
| `layer` | uint8 | 0 to 11 (below) | every voxel has one | How many of the eleven surfaces of the layer file lie at or above the centre of the voxel, at the centre of its A-scan. | does not depend on pieces |
| `origin_mm`, `step_mm` | float64, (3,) | mm | | R1.4 | |
| `first_cell`, `lines` | int64, (1,) | | | R1.3, R3.2 | |

**R2.1 `layer`.** 0 above `z_ilm`; 1 `z_ilm` to `z_nfl_gcl` (nerve fibre layer); 2 to `z_gcl_ipl` (ganglion cell
layer); 3 to `z_ipl_inl` (inner plexiform); 4 to `z_inl_opl` (inner nuclear); 5 to `z_opl_onl` (outer plexiform); 6 to
`z_hfl_onl`; 7 to `z_elm`; 8 to `z_ez`; 9 to `z_rpe`; 10 to `z_bm`; 11 below `z_bm`: the surfaces of
`interchange.SURFACES` in their order (`P:retina/interchange.py:252-264`), each read as the instrument reads it,
bilinear between the points of the layer file (`surfaces.from_layer_grid`). The scratch form knows eight surfaces
(ST 4.1); eleven are new, and so is lumen in layer 0.

**R2.2 The arrays are of one mind.** `lumen > 0`, `piece >= 0`, `kind > 0`, `bed >= 0`, `calibre_um > 0`,
`kinds > 0` and `beds > 0` hold in the same voxels; `kinds` has the bit of `kind` and `beds` the bit of `bed`;
`vessel` is `(lumen >= 10240) | (centreline >= 0)` on the stored arrays. `truth.check` raises for a file in which one
of these fails, with its name. All of them hold in the files of two eyes ([F]).

**Why the plan's list is changed.**
- **`lumen` is a whole number of units, not a floating-point share (PARTS).** No sum of floating-point numbers then
  decides a byte, the lumen of a field is one whole number whatever the bands and the order of the pieces, and no
  voxel that the rounded chords reach is stored as 0. (The rounding of the chords itself takes the lumen out of
  79 to 115 voxels a field: R3.4.) As a byte 6,466 to 7,491 voxels with lumen a field would be written as 0
  (ST 3.4; 6,327 to 7,347 on the grid of this text, [U]). Cost: one divisor, which the first line of code of the
  README holds; 0.90 to 1.06 MB packed against 0.55 to 0.65 as a byte ([R] `eye600N_plex_3mm_fine4.json`).
- **`centreline` and `vessel`.** "At least half lumen" keeps 19.4 % of the voxels that a capillary's axis passes on
  cells of 5 um (ST 3.6): it is no mask of the capillaries. The package's 2D masks are "half covered, or on the
  centre line" (SP 149 to 151), and the first experiment's protocol takes that rule to voxels (its 3.1). `vessel` is
  that rule, stored, so that every user of the data has the same hard label, and so that nobody takes `kind > 0` for
  it: that marks 336,956 to 407,229 voxels a field against 149,546 to 178,499 of `vessel` (six eyes on the grid of
  this text, [A]). `vessel` holds 77.0 to 78.3 % of the lumen volume, and its voxels together have 1.39 to 1.77
  times the lumen volume ([A]): a count of `vessel` is no volume, and the README says both numbers of the run. Of
  the voxels on a centre line, 109,122 of 148,298 (eye 6001) and 78,888 of 130,429 (eye 6005) are less than half
  lumen ([F]).
- **`kinds` and `beds`.** One kind a voxel is not the whole truth: 12,800 to 18,900 of the 337,000 to 407,000 lumen
  voxels of a field hold two kinds and 761 to 1,341 an artery and a vein ([R] `last.json`). A score of arteries
  against veins has to be able to leave these out. The plan's "about 2 %" of voxels with two claimants (PLAN:25) is
  not what was measured: 84 % of the lumen voxels hold more than one piece, mostly neighbours along one vessel, and
  4.1 % hold two kinds (ST 3.5: sums over eight fields).
- **The en face share of the instrument's cells is in a file of its own (PARTS), section 4.3.**

**Not in the file:** speed (the flow is not solved, SP 117); a number for a whole drawn vessel (the format has none,
SP 111; `segments.strand[piece]` names the vessel between two junctions on every piece that is not drawn); the
avascular zone; the classes of the first experiment (`klass`, `both`, `under`, `k`: they are that experiment's,
ST 1.6).

## 3. The rule that draws a tube

**R3.1 A piece in space is every point within its lumen radius of the straight line between its two nodes**: a
cylinder with a ball of the same radius at either end. Its ends are the node table's `x`, `y` and `depth`, its
radius the column `radius` of the segment table, also where a preset draws a narrower lumen (SP 68). The lumen is the
**union** of the pieces. Every piece with a radius above 0 is drawn (the instrument's raster leaves out 0.2 um or
less, SP 67; the prototypes hold none, ST 1.1). *Reason:* it is the sentence of the 2D data set, "all that lies
within the radius of a segment of its axis" (SP 149), taken to space; the truth is the graph's, not a device's.
What follows from it, each held by a planted test:
- **A bend has no gap and no double count**: both pieces bring a ball to the node. A vessel in four pieces is the
  vessel in one (to 5e-14 um in the scratch form, ST 1.3). Nodes nanometres apart do nothing to a union.
- **Where the radius changes** the wider ball reaches into the thinner piece: a rounded shoulder of
  (2 pi / 3) (R1^2 - R2^2)^1.5 beyond the thinner tube (my arithmetic).
- **A free end is round**: the lumen reaches one radius beyond the node and no further.
- **No piece is cut at the border.** A voxel of the field takes the lumen of every piece that reaches it; a network
  holds field and margin (SP 105) and a scene refuses a field that does not lie inside (SP 128). A vessel that leaves
  the field has no end there. `truth.volume` sees the tables and not what lies beyond them, so it has a door of its
  own for a field at the edge of a network (R8.3). Top and bottom: R1.3.

**R3.2 Sample lines.** A voxel is cut by `lines` x `lines` sample lines along the beam, one through the centre of
each of that many equal squares of its A-scan. `lines` is the smallest multiple of 4 for which the lines are at most
2.5 um apart: 4 for a pitch up to 10 um (the three 3 mm presets), 8 up to 20 um (the three 6 mm presets); a pitch
above 20 um is refused. With 4 the lines are the centres of the instrument's fine pixels. **PARTS** from the scratch
form, which has 4 at every pitch. *Reason:* with 4 lines on a pitch of 18.75 um a level lumen of 4 um between two
rows of lines has no voxel at all ([R] `planted.json`), and 0.4 to 4.3 % of the capillary length of six fields is
thinner than a fine column of that pattern (ST 4.2). With lines 2.5 um apart only a lumen thinner than 3.5 um along
the beam, or 2.5 um when level, can pass between them (my arithmetic). Counted ([X] `numeric_again.json`): with 4
lines on 18.75 um a lumen of 4 um along the beam has no line at 43 % of the places where it can stand, and one of
6 um at 1.9 %; with the lines of this rule a lumen of 4 um has at least one line on every pitch of the six
presets. A multiple of 4 keeps the shift of a displaced
A-scan a whole number of lines (R5.4).

**R3.3 The chord of a piece on a sample line is a closed form.** A piece is convex, so a line meets it in one
stretch of depth. The formulas are written with their brackets, because the order of the operations decides last
digits (R3.8); a square is a product, and no sum runs over an axis.

*The numbers that go in* (fixed by this text, **ADDS**; in 64-bit numbers). With `left = centre_x - field_mm / 2.0`,
`top = centre_y + field_mm / 2.0` and `pitch_um = field_mm * 1000.0 / a_scans`: an end of a piece is
`X = (x - left) * 1000.0`, `Y = (top - y) * 1000.0`, `Z = depth * 1000.0` and its radius `r = radius * 1000.0`, from
the columns of the two tables; sample line n of the `lines * a_scans` along a side lies at
`(n + 0.5) * (pitch_um / lines)`, along X and along Y alike. The scratch form takes its ends from the fine grid of
a scene by other operations (`three_d/exp1/truth/tubes.py:199-200`), so the two agree to a tolerance, not to the
last bit (section 12, package A).

*The chord.* With the line at (qx, qy) and the piece from A to B, all in um:
- `dx = Bx - Ax`, `dy`, `dz` alike; `L = sqrt((dx * dx + dy * dy) + dz * dz)`; `ux = dx / L`, `uy`, `uz` alike;
  `f = ux * ux + uy * uy`; `rr = r * r`. A piece with L = 0 is a ball and has no cylinder.
- `wx = qx - Ax`, `wy = qy - Ay`, `ww = wx * wx + wy * wy`. The ball at A: `s = rr - ww`; if s >= 0, from
  `Az - sqrt(s)` to `Az + sqrt(s)`. The ball at B alike, with `vx = qx - Bx`, `vy = qy - By` and
  `s = rr - (vx * vx + vy * vy)`.
- The cylinder, if f > 1e-12 and L > 0: `c = wx * ux + wy * uy` and `D = f * rr - (f * ww - c * c)`. If D >= 0:
  `enter = (c * uz - sqrt(D)) / f` and `leave = (c * uz + sqrt(D)) / f`. Where |uz| > 1e-12 the end planes are
  `p = (0.0 - c) / uz` and `q = (L - c) / uz`, and `enter = max(enter, min(p, q))`, `leave = min(leave, max(p, q))`;
  else the cylinder is kept only if 0 <= c <= L. It counts if leave > enter, from `Az + enter` to `Az + leave`.
- The chord reaches from the least top to the greatest bottom of the parts that exist, and exists if its bottom is
  greater than its top. A piece with f <= 1e-12 is along the beam: the span of its two balls.

This is the arithmetic of the scratch module (`three_d/exp1/truth/tubes.py:269-359`). The builder ports it
operation by operation and not line for line: the scratch lines 280, 283 and 316 use the power operator and a sum
over an axis, which R3.8 keeps out of the module; here a square is a product and the three terms under the root of
L are added in the order written. Across the limit of 1e-12 nothing jumps: a tube of 8 um turned from the beam by
0 to 1e-5 rad keeps its volume to 1e-8 ([R] `tilt.json`). The ends of a piece come from the tables by one function
(`truth.tubes_of`, R8.2), so that the data set and a recipient who draws the truth again start from the same
numbers. The rule as written here was built again from its words by one reader: a tube along the beam, one at 45
degrees, two that cross and a shoulder gave what the text says ([B] `planted_own.json`).

**R3.4 Whole units.** Both ends of a chord are rounded to whole steps (`floor(x * 256 + 0.5)` with 4 lines,
`floor(x * 64 + 0.5)` with 8), and a chord without length after that is none. A cell of 5 um then always has
**20,480 units**: 16 lines x 1,280 steps, or 64 lines x 320 steps. On each line the chords of all pieces are merged
where they overlap or touch; the `lumen` of a voxel is the number of steps of merged chord inside its depths, summed
over its lines. **PARTS** from the scratch form, which sums 64-bit heights in layers of 2.5 um. *Reason:* after the
rounding everything is a whole number, so sums, largest values and bitwise "or" do not depend on their order, on
bands or on a library. *Measured* with a wrapper round the scratch module, six fields ([R]
`eye600N_plex_3mm_fine4.json`): the units of the voxels equal the units of the lines as whole numbers (eye 6001:
2,165,414,765 both); `lumen > 0` exactly where `piece >= 0`; the rounding moves a share by 0.00022 at most and the
lumen of a field by less than 4 parts in 10 million; 116 to 174 of 337,000 to 407,000 lumen voxels change their
`piece`; fine rows drawn 96 at a time give the same store as 256 at a time.
*What the rounding takes away:* a chord whose two ends round to the same step is none; such a chord is shorter
than one step (1/256 um). 115, 79 and 79 voxels of eyes 6001, 6003 and 6005 hold lumen as computed and none after
the rounding, of 398,193, 337,035 and 407,308; none gains lumen ([U] against [R]; made again in one process for
eye 6001, [A] `rounding_eye6001_plex_3mm.json`). The dictionary says so in the entry of `lumen`.

**R3.5 Who has a voxel.** `piece` is the widest piece with a chord of at least one step inside the voxel on one of
its sample lines; among equal radii the earlier row. `kinds` and `beds` name every kind and bed with such a chord.
*Known and said in the dictionary:* this follows the lines, not the box: in 294 of 2,000 lumen voxels another piece
is the widest whose lumen reaches the box without meeting a line (ST 3.7, on 304 A-scans). It keeps R2.2 true.

**R3.6 What "the wider has it" does to the thinner.** `lumen` is of all pieces; the labels are of one. Lumen summed
over the voxels labelled with a bed or a kind, against the same drawn alone, on the grid of this text: nerve fibre
bed 0.90 to 0.93 (six eyes); capillaries 0.95 and arteries and veins 1.02 (eye 6001; [A]). **A sum over labels is
not the volume of a bed.** The row of a scene therefore holds the volume and the length of every kind and bed
drawn alone (7.3).

**R3.7 The centre line, and where it is not exact.** `centreline` is found without sample lines: a voxel is marked
when the straight line between the two nodes of a piece passes through its half-open box; the widest such piece
has it. It is found in 64-bit arithmetic, as the scratch form finds it (`three_d/exp1/truth/tubes.py:440-476`):
the places at which the axis crosses the faces of the grid are computed as quotients and put in order, and the
voxel that holds the middle of each stretch between two of them is marked. All axis length of a field lies in
marked voxels (ST 3.7), but for what follows.
*Where an axis passes through an edge or a corner of a voxel, or within a last digit of one,* two crossings that
are one place can come out a last digit apart, or the reverse. A voxel that the axis only touches may then be
marked: 1 of 21, 3 of 37 and 1 of 27 voxels of three planted lines through edges, none of 32 of a fourth ([X]
`numeric_again.json`; 0 to 4 of 20 to 88 voxels in six lines of [A] `corner.json`). And a voxel that the axis
passes for less than a last digit of its length may be left out (1 of 27 in a fifth planted line, [X]). Such a
voxel has `centreline`, and so `vessel`, by that digit. It is the same on every machine (single operations, R3.8).
In an eye it arises by chance only, because coordinates are not round; in planted tests it arises by design. So:
the tests plant their axes off edges and corners; one test plants an axis through edges and holds no more than
that every voxel which the axis passes for more than 1e-9 um is marked and every marked voxel is passed or
touched; and the dictionary says "a voxel that an axis only touches at an edge may be marked". A rule with a least
length of axis in a voxel was not taken (section 14).
A centre-line voxel can hold no lumen (a thin axis between the lines); the builder counts them
(`centreline_voxels_without_lumen`: 0 in six fields, [R] `last.json` and [A]).

**R3.8 The same network gives the same arrays on every machine: argued, held by two stored digests, not shown.**
Up to the rounding the rule uses addition, subtraction, multiplication, division and the square root of 64-bit
numbers, one operation at a time, and comparisons; IEEE 754 fixes the last bit of each, and the formulas of R3.3
fix their order. What guards it:
- **The names of `tubes.py`.** A test reads the syntax tree of the module and holds the exact set of numpy names
  that it uses, as `tests/test_octa_raster.py` holds the raster's (`of_numpy == arithmetic | order_and_choice |
  making | types`, lines 1348 to 1388 of the instrument's branch), with no power operator and no matrix product
  among its operators. A list of forbidden names would let `inner`, `vdot`, `tensordot` and the hyperbolic
  functions pass; an exact set does not. The set has no `hypot`, `exp`, `log`, circular function, `mean`, `dot`,
  `matmul`, `einsum`, `interp` and nothing of `linalg`.
- **Sums.** A syntax tree cannot tell a sum of floating-point numbers from a sum of whole numbers. That no sum of
  floating-point numbers over an axis decides a byte is held by what such a sum would break: the test that bands
  of 1, 7 and all rows and a shuffled order of the pieces give the same bytes.
- **A stored digest of the rule:** the SHA-256 of the arrays of `tubes.shares` for one planted set of tubes.
- **A stored digest of the whole truth:** the SHA-256 (`truth.digest`) of all arrays of `truth.volume` for the
  network of the test helpers. It covers what `tubes.py` does not make: `layer`, `calibre_um`, `origin_mm` and
  `step_mm`. `layer` rests on the reading of a surface between the points of a layer file, which is built of
  single numpy operations today (`W:octa/surfaces.py:179-191`) and which no test of this text holds to that; if it
  changes, this digest says so.
Continuous integration runs both digests on three Python versions. **Not shown:** every digest so far is from one
machine (ST 3.4; numpy 2.4.6 for [A]). If a digest fails elsewhere, the promise becomes "on one machine", as the
instrument's rule has it (SP 143). The promise is about drawing the arrays from the files of a network: a network
that the package grows differs in its last digits between processors, and so does its truth. Reading a file is
another matter: R7.2.
*Where a last digit decides.* A chord end is rounded to a whole step, so a difference in a last digit moves a
step only at a tie: about one chord end in 1.4e11 for each last digit of difference, where a field has about 4.35
million chord ends ([A], from 2,175,399 chords of [R]). `centreline` and `layer` are comparisons without a
rounding: they are the same on every IEEE machine and are decided by a last digit only at an edge (R3.7) or where
a voxel centre lies within a last digit of a surface.

**R3.9 How close a share is to the true share of volume.** `lumen / 20480` is exact along the beam to one step
and sampled across.

*A tube along the beam is counted by whole sample lines.* Its volume in the voxels is the number of lines inside
its lumen, times the square of their distance, over pi r^2 (the balls at its ends add a little). Least and
greatest number of lines inside a lumen over all places where its axis can stand between the lines, and what that
is of its true area ([X] `numeric_again.json`, 160,000 places a case; the 4 x 4 row of 6 um also [B]
`lines_in_a_lumen.json`: 4 lines at 55.2 % of the places, 5 at 37.4 %, 6 at 7.4 %):

| pitch, lines, distance | lumen 4 um | 6 um | 8 um | 12 um | 40 um |
|---|---|---|---|---|---|
| 10 um, 4 x 4, 2.5 um | 1 to 4: 0.50 to 1.99 | 4 to 6: 0.88 to 1.33 | 7 to 12: 0.87 to 1.49 | 16 to 21: 0.88 to 1.16 | 195 to 208: 0.97 to 1.04 |
| 9.375 um, 4 x 4, 2.34 um | 1 to 4: 0.44 to 1.75 | 4 to 7: 0.78 to 1.36 | 8 to 12: 0.87 to 1.31 | 19 to 24: 0.92 to 1.17 | 224 to 232: 0.98 to 1.01 |
| 12 um, 8 x 8, 1.5 um | 4 to 7: 0.72 to 1.25 | 10 to 14: 0.80 to 1.11 | 20 to 24: 0.90 to 1.07 | 46 to 52: 0.92 to 1.04 | 551 to 565: 0.99 to 1.01 |
| 15 um, 8 x 8, 1.875 um | 2 to 5: 0.56 to 1.40 | 7 to 12: 0.87 to 1.49 | 13 to 16: 0.91 to 1.12 | 30 to 37: 0.93 to 1.15 | 353 to 364: 0.99 to 1.02 |
| 18.75 um, 8 x 8, 2.34 um | 1 to 4: 0.44 to 1.75 | 4 to 7: 0.78 to 1.36 | 8 to 12: 0.87 to 1.31 | 19 to 24: 0.92 to 1.17 | 224 to 232: 0.98 to 1.01 |
| 18.75 um, 4 x 4, 4.69 um (not this rule) | 0 to 1: 0 to 1.75 | 0 to 2: 0 to 1.55 | 1 to 4: 0.44 to 1.75 | 4 to 7: 0.78 to 1.36 | 52 to 61: 0.91 to 1.07 |

So a lumen of 6 um along the beam on lines 2.5 um apart is 0.88, 1.11 or 1.33 of its volume and never within a
tenth of it; planted with its axis on a line it has 5 lines, between two lines 6, between four 4 (my arithmetic),
and a test holds the three counts exactly. `tubes.lines_inside(diameter_um, pitch_um)` gives the least and the
greatest count for the README (R8.2).

*Level tubes: a sample, not a bound.* Single tubes 60 um long at random places, before the rounding of R3.4: the
volume of the voxels over the volume of the body, least to greatest over the places of the sample (24 or 12 a
case; 4 for the rows of 40 um); then the error of a share against 16 x 16 lines, root mean square; worst ([R]
`planted.json`, seed 20261205; the places follow from the order of the draws in `design_rule/probe_rule.py:94-124`
and cannot be made again from this text). The column "along the beam" is such a sample too: the table above has
what the rule can give, and 2,000 places gave 0.885 to 1.311 for 6 um, 0.893 to 1.151 for 12 um and 0.977 to
1.026 for 40 um ([B] `planted_own.json`).

| pitch, lines | lumen | level, along the rows | level, at 30 degrees | along the beam |
|---|---|---|---|---|
| 10 um, 4 x 4 | 6 um | 0.93 to 1.11; 0.022; 0.08 | 0.989 to 1.007; 0.008; 0.03 | 0.89 to 1.10; 0.025; 0.06 |
| | 12 um | 0.94 to 1.04; 0.024; 0.11 | 0.994 to 1.004; 0.009; 0.09 | 0.89 to 1.15; 0.030; 0.09 |
| | 40 um | 0.992 to 1.002; 0.021; 0.13 | 0.999 to 1.001; 0.008; 0.07 | 0.993 to 1.026; 0.022; 0.09 |
| 18.75 um, 4 x 4 | 4 um | **0.00** to 1.55; 0.025; 0.13 | 0.91 to 1.06; 0.009; 0.04 | **0.00** to 1.78; 0.028; 0.04 |
| 18.75 um, 8 x 8 | 4 um | 0.74 to 1.20; 0.013; 0.05 | 0.98 to 1.01; 0.002; 0.01 | 0.45 to 1.74; 0.011; 0.03 |
| | 6 um | 0.90 to 1.11; 0.013; 0.05 | 0.99 to 1.01; 0.002; 0.01 | 0.79 to 1.34; 0.010; 0.02 |

In words: no bias shows; one thin tube along the rows, the columns or the beam can be off by a tenth to a third of
its volume, and a lumen of 4 um along the beam by half; a bed is not: by lattice points its voxels hold 0.998 to
1.003 of the union of its tubes on two patterns (4.2, 9). "At least half lumen" moves with the lines (5 % of such
voxels for a level tube of 12 um, 17 % along the beam, [R]): a threshold other than that of `vessel` is the
recipient's rule.

## 4. What has to agree with what

### 4.1 Equal to the last bit (each a test)
1. **Within the file:** R2.2.
2. **With the network's tables:** `kind`, `bed` and `calibre_um` of a voxel are those of row `piece` of the segment
   table as the data set holds it.
3. **With the layer file:** `layer` is the count of R2.1, read from `networks/<prefix>_layers.npz`. Checked for eight
   surfaces by other code: 0 voxels differ (ST 3.7).
4. **Units are conserved:** the sum of `lumen` over a file equals the steps of merged chord over the field between
   the top and the bottom of the axis, as whole numbers; it is the column `lumen_units` of the scene's row. No lumen
   lies outside the axis (R1.3).
5. **The truth is drawn again from the files:** `truth.volume` on the four files of `networks/` and the grid numbers
   of the row gives the arrays of `truth/`, byte for byte, flipped for a left eye.
6. **With the instrument's cells:** `cover` (4.3) is `Scene.cell(c).cover` over the field for every cell that the
   scene holds and 0 for the others, byte for byte; its largest value over the cells `slab_first` to `slab_end` of a
   slab is `Scene.slabs[slab].lumen`, byte for byte.
7. **With the 2D lumen label**, in one numerical environment, for a scene whose pictures have one pixel an A-scan
   (`pixels == a_scans`, R1.6): for a scan that did not move, that largest cover as 32-bit numbers over 255, then
   the mean of the sixteen fine pixels of each A-scan by the expression of `Grid.blocks`
   (`reshape(a, 4, a, 4).mean(axis=(1, 3))`), is `lumen_<slab>` of `labels/<id>.npz` with a largest difference of 0
   (two presets, seven slabs, still and moving: ST 3.3, SP 89; made again for 24 slabs of six eyes on `plex_3mm`,
   still scans, [A]). For a scan that moved the same holds once each volume reads through its shifts and the
   volumes are averaged; the cells of the slab stay those of the A-scan's own place (SP 86). That is a test of the
   package on a scene, not a line that a recipient can run. For a scene with another number of pixels the label is
   resampled, and nothing is claimed. *Mind:* the same mean taken block by block in a loop differs by 1.2e-7
   ([K]); the README's line is the expression above.
8. **The grid numbers** of a file, of the row of its scene and of the rows of its scans.

### 4.2 Within a stated tolerance
9. **Volume.** For all pieces, and for each kind and each bed drawn alone, with at least 5 mm of vessel over the
   field: units x voxel volume / 20480 is the volume of the union of the tubes within **1 %**
   (`truth.VOLUME_TOLERANCE`; an assumed bound, four times the largest gap measured). The union is counted by a
   second computation, lattice points 1.5 um apart, each once. Measured by that computation: 0.9981 to 1.0012 for
   every bed of three eyes on a pattern of 304 A-scans without the rounding (ST 3.1;
   `three_d/exp1/truth/check/volume_by_graph.json`); and on the grid of this text with its rounding 0.9991 to
   1.0025 for every bed, 0.9998 to 1.0002 for every kind and 0.9999 and 1.0001 for all pieces (eyes 6001 and
   6005, the whole field, [A] `union_eye600{1,5}_plex_3mm.json`). A count by random points has a wider
   range of its own, 0.9935 to 1.0028 (ST 3.1), and is not the reference of the test. **The reference is not pi r^2
   length:** against it a bed drawn alone has 0.999 (nerve fibre bed), 0.982 to 0.987 (the three other beds) and
   1.07 and 1.09 (between beds: a ball at each of 1,033 free ends), all pieces 0.97 (lumens lie inside one another
   at every branch; ST 3.1, made again in [A]). The plan's "within 2 %" (PLAN:76) holds against the union only.
10. **Planted tubes:** a tube along the beam has the sample lines of R3.9 in three planted places, exactly; a
    level tube and one at 45 degrees have the units of the rule asked point by point, within one step an end.

### 4.3 The en face share that the instrument's cells hold
**R4.1** `cells/<prefix>.npz` holds `cover`: uint8, (cells, 4 `a_scans`, 4 `a_scans`), for every depth cell of the
truth's axis and every fine pixel of the field the share of the pixel that lies over lumen in the cell, times 255, as
the instrument draws it; and for every slab of the scene `slab_first_<slab>` and `slab_end_<slab>`: int16,
(`a_scans`, `a_scans`), the cells of the slab at each A-scan as indices of the depth axis of the file (index n
belongs when first <= n < end), cut to the cells of the file. Fine pixel (R, C) belongs to A-scan (R // 4, C // 4).
*Reason, and why this parts from the plan's one file (PARTS):* the plan's sentence "the largest en face share over a
slab is today's 2D lumen label, exactly" (PLAN:76) holds on fine pixels only. Averaged over the sixteen fine pixels
of an A-scan first, the largest value over a slab is never above the label and falls short of it by 0.047 on average
for `superficial` (label mean 0.473), by up to 0.548 in one pixel, and by more than 0.05 in about 24,000 of 90,000 pixels
(23,975 by SP 90 and `scope_package/probe_cells_eye6001_plex_3mm.json`; 23,983 made again, [A]: a shortfall is a
multiple of 1/4080 and 0.05 is 204/4080, so ties decide). And the cover is the instrument's drawing (level tubes
with an edge one fine pixel wide, the radius that the preset draws; SP 64 to 68), not the truth: it has another grid
and another owner, so it has another folder and is never called truth. Cells of a slab below the last cell of the
file hold no cover (the scene's cells hold every lumen it draws, SP 60), so cutting them changes no largest value.
*Checked* ([F], eyes 6001 and 6005, the four slabs of `plex_3mm`): no cover lies outside the file, and the largest
`cover` over the cells of a slab as the file has them is `Slab.lumen` byte for byte in every fine pixel, also for
`retina`, whose cells end below the file at 58,581 and 70,757 of 90,000 A-scans. Made again for 24 slabs of six
eyes ([A]).

### 4.4 What cannot hold, and is said and counted
11. **The truth and the cells are two rasters.** In six fields 337,000 to 407,000 voxels hold lumen by the true
    tubes and 352,000 to 421,000 hold cover; 4,200 to 5,300 are in the truth only and 18,800 to 21,500 in the cells
    only ([R] `eye600N_plex_3mm_fine4.json`). Between beds the level rule keeps 0.72 to 0.73 of the height of steep
    pieces (ST 4.2). Columns `voxels_truth_only`, `voxels_cells_only`.
12. **The projection of `lumen` is not the 2D label,** for the same reason: 3,493 to 4,035 A-scans a field have
    cover and no lumen (six eyes, [A]; 3,493 to 3,976 in three, [U] `probe_crossings_*.json`).
13. **A sum over labels is not the volume of a bed** (R3.6).
14. **The faults of depth of the eyes.** The truth shows them as they are; the raster mends none.

| fault of the eye | how the truth shows it | counted as |
|---|---|---|
| an artery and a vein through each other | one lumen; `kinds` has both bits | `lumen_units_artery_and_vein`: units that the arteries drawn alone and the veins drawn alone both hold; no assumed rule is needed. 1.2 to 3.8 million units a field, 0.13 to 0.27 % of the lumen of arteries and veins ([R] `last.json`) |
| a crossing whose depths are not in the planned order, or whose lumens meet | section 6 | columns of the crossings, and their counts |
| lumen above the inner surface; a wall of a wide vessel below the inner retina; a bed outside its layer | lumen of that bed in that layer | `lumen_units_by_bed_and_layer`: 5 x 12 whole numbers, each bed drawn alone. It states the nerve fibre bed below `z_nfl_gcl` (21.6 % of its length, summed over eight fields, ST 3.5; 20.6 to 23.0 % of its lumen below the second surface in six eyes on the grid of this text, [A]) without an assumed band |
| two capillaries, or a capillary and a wide vessel, through each other | one lumen | **not here.** Telling it from a junction needs a rule on the graph; the scratch rule is assumed, was not varied, and misses shallow overlaps (ST 3.5, 3.7). It is the eye's own count (step 7 of the plan) |

Faults that a raster could make are 0 by a test or counted: a gap or a double count at a node (planted tests); lumen
outside the axis (0 by R1.3); a piece over the field that no line meets (`pieces_without_a_line`; 0 of 380,232 in a
stand-in of four copies of a 3 mm field with 4 x 4 lines, [R] `big_500x12um_fine4.json`; not counted with the 8 x
8 lines that R3.2 asks at that pitch); a centre-line voxel without lumen (R3.7); a
result that depends on bands or order (a test).

## 5. What a scan could show

**R5.1 What it is.** `shown/<id>.npz` holds `shown`: uint8, 0 or 1, (cells, `a_scans`, `a_scans`) on the depth axis
of the scene's truth, on the A-scans of the scan as its pictures are written. It is 1 where, in at least one
volume of the scan, both of these hold for the A-scan at (row, column):
- *it read flow in that depth cell:* the cell's signal without noise is above 0 and the looks that the A-scan sees
  there are above 0 (`acquire.cells_at_a_scans`, `acquire.looks_seen`; SP 95, 96; the words of the first
  experiment's protocol, 3.3);
- *the volume left some of it:* the factor by which the acquisition multiplies the flow of that A-scan in that
  volume is above 0. The factor is the gain of the B-scan, which is 0 where a blink took it
  (`W:octa/acquire.py:1026-1036`), times what the reflectance of the scan makes of the flow at the A-scan, which
  is 0 where the reflectance lies a decade or more below the median scan (`compose.flow_factor`,
  `W:octa/compose.py:256-274`; both are applied at `W:octa/acquire.py:1519` and `1545-1547`).

It is 0 in a cell that the scene does not hold.
**PARTS** from the definition of the first experiment (its protocol, 3.3), which has the first condition alone:
its scans have no motion and no line artifacts (its 2.3). In a data set the randomiser draws a blink in 9.9 % of
the scans at amount 1 (`W:octa/randomise.py:276`), a blink lies in the first volume (`W:octa/motion.py:34`),
neither of the two functions of the first condition knows of it, and four of the six presets have one volume.
*Measured* on the planted little eye of the instrument's test helpers (no eye of the model; `plex_3mm` on 100
A-scans of 10 um, one volume, one blink a scan): with the first condition alone 997 to 2,890 voxels are 1 in
bands of 300 to 900 A-scans that a blink took, where the picture before display is 0 on the middle B-scan in
three of four scans (0.004 in the fourth, a band of three B-scans); with the second condition none is, and no
voxel outside the band changes ([X] `blink_again.json`; the reader who found it had 2,214 to 4,979 voxels in six
scans, [B] `blink_little_eye.json`). On a preset of two volumes (`angiovue_6mm_hd` on the same planted eye) the
band keeps what the second volume read: 1,019 to 2,986 of 1,058 to 3,068 voxels ([X]). The factor of the
reflectance is exactly 0 at one decade and at 1.2 decades below the median scan ([X] `flow_factor_zero.json`).
*Measured for the scans of the randomiser:* of 2,400 scans drawn at amount 1 (400 seeds; three presets without a
notice; healthy and clinic; the reflectance on 100 x 100 A-scans) none has an A-scan at that level: the lowest
reflectance lies 0.81 to 0.87 decades below the median scan, where the flow is gone at 1.0, and 44 of 400 scans
have a blink ([X] `flow_factor_of_drawn_scans.json`). So in a data set of today's ranges it is the blink that the
second condition takes out; a run whose `--params` widen the ranges can reach the level (with tilt and vignette
at 1, far above their ranges of 0.05 to 0.30 and 0 to 0.2, 1,644 of 10,000 A-scans do). The rule holds either way.

**R5.2 From which settings.** The width of the beam of the scan, the count of looks and the inset of the preset, the
flow weight of each piece, the number of volumes of the device, the shifts of the scan, its blinks, and its
reflectance (signal strength, tilt, vignette, the shadows of floaters) where that takes the flow to nothing. Not
the noise, the speckle, the tails, the removal or the display, and not the slabs. A dark line dims a B-scan and a
shadow dims an A-scan: while the factor stays above 0, `shown` does not change, and whether a dimmed vessel stands
out is not what `shown` says.

**R5.3 Whose it is.** The scan's, and so the instrument's: a folder of its own, never called truth, and under the
notice where the preset is (section 11). It is computed from the instrument's cells (level tubes), not from the true
tubes.

**R5.4 Where each A-scan read.** The file also holds `shift_px`: int8, (volumes, `a_scans`, `a_scans`, 2), the shift
of every A-scan in whole fine pixels along x and y, as the record of the shot has it (SP 83 to 85). For a left eye
`shown` and `shift_px` are flipped along their column axis and the x of a shift changes its sign, so that one rule
holds in the frame of the picture as written: the A-scan at (row, column) read `cover` at the fine columns C + sx
and the fine rows R - sy of its own fine pixels (R, C). **Where that points outside the file:** a shift reaches 24
fine pixels, six A-scans (`W:octa/motion.py:127`), and `cover` holds the field and nothing beside it, where the
instrument's own grid reaches 32 fine pixels further (`W:octa/scene.py:157-158`). An A-scan near the border of the
field may so have read beside the field, which no file holds. Whoever reads `cover` through `shift_px` leaves out
every fine pixel for which C + sx or R - sy lies outside 0 to 4 `a_scans` - 1; an index below 0 would read the
other edge of the field without an error. The row of the scan gets `a_scans_displaced` (the A-scans with a shift
other than 0 in a volume), `a_scans_beside_field` (the A-scans of which a fine pixel was read outside the file in
a volume) and `voxels_shown`.

**R5.5 The truth of a scene is the scene at rest.** For a scan with `a_scans_displaced` 0, voxel (k, i, j) of
`shown` is voxel (k, i, j) of the truth; and where the pictures of the scene have one pixel an A-scan (R1.6),
pixel (i, j) of its pictures and labels lies over it. A displaced A-scan read a place that is in general no A-scan
of the truth (a shift is a whole number of fine pixels, SP 84): the truth as such a scan read it is in no file,
and `truth.volume(..., shifts=...)` draws it (a line of the README; a test holds it against a plain reading).

**What the README must not let anyone conclude** (measured): `shown` is no part of the lumen: 628,746 to 695,656
voxels a field are shown and hold no lumen, because the beam is wider than a capillary ([U], three eyes; 1,088,511
shown where 398,193 hold lumen in eye 6001, [M] `probe_shown_eye6001_plex_3mm.json`). In a still scan 0.9 to 2.5 %
of the `vessel` voxels are not shown, nearly all of them the lower part of wide lumens ([U]). And it does not say
that a vessel stands out from the noise or from a tail: `visible_<slab>` says the first per slab, and nothing says
the second in depth until V. Cost: 0.21 to 0.23 MB a scan as bytes; 2.4 to 4.4 s ([U]), of which the mask is 0.07 s once the
cells under the beam are read, which the acquisition reads for its picture anyway ([M]).

## 6. The crossings of an artery and a vein

**R6.1 From where.** The key `crossings` of the network's description: a list of `x`, `y` (mm) and `artery_on_top`
(SP 118), the only place where a network says which vessel is on top. It lists the places where a segment of a drawn
artery crosses one of a drawn vein in the plane; no capillary is in it (SP 119). It is the order that the eye
**planned** (SP 122); it carries no piece and no depth (SP 120).

**R6.2 Measured, not copied.** For every listed crossing whose place lies in the field, `truth.crossings` looks at
the pairs of a drawn artery piece and a drawn vein piece (roles of `interchange.TREE_ROLES`) whose axes cross in
the plane, an end of a piece counting as part of it. It takes the pair whose crossing point lies nearest the
listed place, within `CROSSING_REACH_UM` = 2 um; among pairs at one distance (a crossing on a node that two
pieces of one vessel share) the pair with the smaller artery row, then the smaller vein row. It takes the depth of
each axis at the crossing point and the two radii from the network. `artery_above` is 1 where the artery's axis is
the shallower and 0 where the vein's is; where the two axes have one depth it is -1, as without pieces, and
`gap_um` is below 0. *Reason:* a label "artery on top" that the volume beside it contradicts is the first thing a
reader finds. *Measured* on the lists of six networks ([R] `crossings.json`): 475 crossings in the 3 mm fields;
for all 475 two pieces cross within 2 um of the place; the depths show the listed order in 461 and the other order
in 14, so no two axes had one depth; in 5 the lumens lie through each other (by 7.1 and 16.8 um at the worst). On
three of those eyes, counted apart ([U] `probe_crossings_*.json`): 251, of which 242 in the listed order, 9 in the
other, 3 with lumens that meet; the largest distance between a listed place and its crossing point was 0.0 um.
**The 2 um are assumed:** nothing measured asks for a reach above 0, and the networks of the package may list
their crossings otherwise. **Not looked at:** whether a listed crossing lies on a node of a drawn piece, where the
rule of the rows decides. The capillary specification has lumens through each other in 6 of 623 crossings of
eight eyes (SP 122).

**R6.3 As what table.** `crossings.parquet`, one row per crossing in the field of a scene, made at the closing step
from the rows of the scenes (7.3 has the columns). `artery_on_top` keeps the name and the meaning of the
description's entry: the planned order. `artery_above` is what the truth volume shows. The row of a scene counts
both, where they differ, where `gap_um` is below 0 and where no two pieces were found.

## 7. The files

### 7.1 The format
**R7.1 `.npz`, the format of the data set's label files, and nothing else in version 1.** A zip of `.npy` members
that `numpy.load` reads one array at a time. *Reasons:* the README already reads labels so; the package has a writer
that gives the same bytes twice (`_npz`, SP 8) and a check that reads names, types and shapes from the heads of the
members (SP 20); no requirement is added (SP 167 to 170); MONAI reads it by key and the one public simulated 3D OCTA
set gives its simulated volumes as numpy files (checked at the sources on 5 December 2026, `design_user.md`, head).

**R7.2 Compression and bytes.** Deflate as the label files have it (zlib's default level; no time of writing). The
same run gives the same bytes in every file of the truth, on one machine with one set of libraries, as for every
other file (SP 56; three processes gave one SHA-256 for the truth file and one for the cells file of eye 6001,
[A]). The row of a scene holds `truth_sha256`: the SHA-256 of the names, types, shapes and bytes of the arrays of
the truth file as written, and the README has the lines that compute it. **What it promises:** whoever reads the
file gets that digest on any machine, whatever library packed it, because it is of the arrays and not of the
packed file. **What it does not promise:** that another machine draws those arrays from the network; that is R3.8.
*For the builder:* a level that is handed to the archive does not reach a member that is opened with a `ZipInfo`
([M] `probe_bands_eye6001_plex_3mm.json`: the same bytes with no level, level 1 and level 9); none is asked for.
The writer turns a number without axes into an array of one element ([K]), so the dictionary gives the shape (1,).

### 7.2 The tree (new or changed; all else as SI 7.3)

    networks/<prefix>_nodes.parquet, _segments.parquet, _layers.npz, .json
                              the four files of the network of a scene: always (was: with --keep-networks)
    truth/<prefix>.npz        the truth volume of a scene (section 2)
    cells/<prefix>.npz        what the instrument's depth cells hold over the field, and the cells of each slab (4.3)
    scenes/<prefix>.json      the row of one scene, with its crossings; written last of the files of a scene
    shown/<id>.npz            what one scan could show, and where each of its A-scans read (section 5)
    scenes.parquet            one row per scene (closing step)
    crossings.parquet         one row per crossing in the field of a scene (closing step)
    volumes.json              the data dictionary of the volume files, for a program (closing step)

The files of a scene are written before its first scan: network, truth, cells, then its row. `shown/<id>.npz` is
written before the row of its scan. A scene is done when its row is there: a scene without a row is drawn again and
its files are written again, with the same bytes (`interchange.save` writes over files that are there). A data set of legacy
networks holds none of these, and its dictionary describes none of them (7.3, "A run of legacy networks").

### 7.3 Every file, as the data dictionary will say it

**`truth/<prefix>.npz`**: the table of section 2, word for word, with "axes: depth, row, column; shape: `cells` x
`a_scans` x `a_scans` of the scene's row" for each volume array.

**`cells/<prefix>.npz`** (the instrument's drawing; not truth)

| array | type | axes, shape | unit, codes | meaning |
|---|---|---|---|---|
| `cover` | uint8 | depth, fine row, fine column; `cells` x 4 `a_scans` x 4 `a_scans` | share x 255; 0 none | The share of the fine pixel that lies over lumen in the depth cell, as the instrument draws it: level tubes, the radius that the preset draws. Where pieces overlap the larger value stands. |
| `slab_first_<slab>`, `slab_end_<slab>` | int16 | row, column; `a_scans` x `a_scans` | index along depth | The cells of the slab at the A-scan: index n belongs when first <= n < end; cut to the cells of the file. |
| `first_cell` | int64 | (1,) | | The instrument's number of the first cell of the file. |

**`shown/<id>.npz`** (the scan's; not truth)

| array | type | axes, shape | unit, codes | meaning |
|---|---|---|---|---|
| `shown` | uint8 | depth, row, column; `cells` x `a_scans` x `a_scans` | 0, 1 | 1 where, in at least one volume of the scan, the A-scan read a signal above 0 without noise in the depth cell, saw looks above 0 there, and the volume left some of its flow: no blink took its B-scan and the reflectance did not take the flow to nothing (R5.1). 0 in a cell that the scene does not hold. |
| `shift_px` | int8 | volume, row, column, (x, y) | whole fine pixels | Where each A-scan read: at the fine columns C + x and the fine rows R - y of its own fine pixels (R, C), in the frame of the picture as written. Where C + x or R - y lies outside 0 to 4 `a_scans` - 1, it read beside the field, which no file holds. |
| `first_cell` | int64 | (1,) | | As above. |

**`scenes.parquet`** (one row per scene; `scenes/<prefix>.json` holds the same and the rows of its crossings)

| column | kind | unit | meaning |
|---|---|---|---|
| `scene`, `eye`, `field`, `preset`, `mirrored`, `run` | text, whole number, text, text, true or false, text | | The name of the scene (`<prefix>`), what it is of, whether it is written as a left eye, the digest of the run. |
| `centre_x_mm`, `centre_y_mm`, `field_mm`, `a_scans`, `pitch_um`, `pixels` | numbers; whole numbers | mm, um | The centre in the frame of the eye before a flip, at full precision; the pattern; the pixels along a side of the pictures of the scene, which are other than `a_scans` where the preset exports another grid (R1.6). |
| `first_cell`, `cells`, `lines` | whole numbers | | The depth axis (R1.3) and the sample lines along one side of an A-scan (R3.2). |
| `origin_depth_mm`, `origin_y_mm`, `origin_x_mm`, `step_depth_mm`, `step_y_mm`, `step_x_mm` | numbers | mm | `origin_mm` and `step_mm` of the truth file. |
| `network_nodes`, `network_segments` | whole numbers | | Rows of the two tables of the network. |
| `voxels_lumen`, `voxels_vessel`, `voxels_centreline` | whole numbers | voxels | Voxels with `lumen > 0`, with `vessel` 1, with `centreline >= 0`. |
| `first_lumen_cell`, `last_lumen_cell` | whole numbers | index along depth | The first and the last plane that holds lumen; -1 without lumen. |
| `voxels_two_kinds`, `voxels_two_beds`, `voxels_artery_and_vein` | whole numbers | voxels | From `kinds` and `beds`. |
| `centreline_voxels_below_half`, `centreline_voxels_without_lumen`, `pieces_without_a_line` | whole numbers | | Centre-line voxels with `lumen` below 10240; with `lumen` 0; pieces over the field that no sample line meets. |
| `lumen_units`, `lumen_units_in_vessel` | whole numbers | units | The sum of `lumen`; the same over the voxels of `vessel`. |
| `lumen_mm3`, `lumen_mm3_<kind>`, `lumen_mm3_bed<n>` | numbers | mm^3 | Lumen over the field: all pieces; each kind (`artery`, `vein`, `capillary`) and each bed (0 to 4) drawn by itself. Units x voxel volume / 20480. Bed 1 holds every drawn artery and vein. |
| `length_mm_<kind>`, `length_mm_bed<n>` | numbers | mm | Length of axis over the field, in space. |
| `lumen_units_artery_and_vein` | whole number | units | Lumen that the arteries drawn alone and the veins drawn alone both hold. |
| `lumen_units_by_bed_and_layer` | JSON text | units | Five lists of twelve whole numbers: for each bed drawn alone, its lumen in each `layer`. |
| `voxels_truth_only`, `voxels_cells_only` | whole numbers | voxels | `lumen > 0` and no cover in the sixteen fine pixels of the cell; the reverse. |
| `crossings`, `crossings_artery_above`, `crossings_order_not_as_planned`, `crossings_lumens_overlap`, `crossings_without_pieces` | whole numbers | | Counts of the rows of `crossings.parquet` of the scene. |
| `truth_sha256` | text | | R7.2. |

**`crossings.parquet`**

| column | kind | unit | meaning |
|---|---|---|---|
| `scene`, `eye`, `crossing` | text, whole numbers | | The scene, and the number of the crossing in it, in the order of the description. |
| `x_mm`, `y_mm` | numbers | mm | The place, as the description lists it (the frame of the eye before a flip). |
| `row`, `column` | whole numbers | | The A-scan of the volumes that holds it, as written. |
| `artery_on_top` | true or false | | The order that the eye planned: the entry of the description. |
| `artery_piece`, `vein_piece` | whole numbers | row of the segment table | The drawn piece of each kind whose axis crosses the other's nearest the place; -1 where none crosses within 2 um. |
| `artery_depth_um`, `vein_depth_um` | numbers | um | The depth of each axis at the crossing point; NaN without pieces. |
| `artery_calibre_um`, `vein_calibre_um` | numbers | um | The two lumen diameters; NaN without pieces. |
| `gap_um` | number | um | The distance of the two axes along depth less both radii; below 0 the lumens lie through each other. |
| `artery_above` | whole number | 1, 0, -1 | 1 where the artery's axis is the shallower one, 0 where the vein's is: what the truth volume shows; -1 without pieces, or where the two axes have one depth. |

**`scans.parquet`** gets `scene` (text), `a_scans_displaced`, `a_scans_beside_field` and `voxels_shown` (whole
numbers; `voxels_shown` is -1 in a run of legacy networks, which writes no `shown`). **`run.json`** gets
`truth.written` in place of `networks.kept`. **`dataset.json`** gets the count of scenes and
`noncommercial_scenes` (a count per preset under the notice). **`volumes.json`** holds the entries of
`truth.VOLUMES` with their tables of codes as lists. The four files of a network are described by the exchange format
(`retina/interchange.py`); the dictionary names them and says that they are never flipped.

**How one source makes it.** `truth.VOLUMES` holds for every array of a volume file its file, type, axes, unit or
codes, the value without a vessel and its definition; `TABLES` gets `scenes.parquet` and `crossings.parquet`;
`other_files(fine_labels, truth, harness)` has the switch `truth` where it has `keep_networks` today
(`W:octa/dataset.py:846-900`). `DATA_DICTIONARY.md` gets a section "Volumes" between "Labels" and "Other files".
`check_dictionary` holds, for every scene with a row, `truth/<prefix>.npz` and `cells/<prefix>.npz`, and for every
scan `shown/<id>.npz`, against names, types and shapes, with `cells` and `a_scans` from the row, read from the
heads of the members (today it knows arrays of two axes only and holds a network by its presence, SP 21).
`_FOLDERS` gets `truth`, `cells`, `shown` and `scenes` (SP 22). A volume file of a scene without a row is refused.

**A run of legacy networks.** `check_dictionary` refuses a data set that lacks a file which its dictionary
describes (`W:octa/dataset.py:4801-4807` expects the files of a network only when they were kept). So the
dictionary of such a run describes none of the new files: with `truth` false, `other_files` leaves out
`networks/`, `truth/`, `cells/`, `shown/`, `scenes/`, `scenes.parquet`, `crossings.parquet` and `volumes.json`;
`DATA_DICTIONARY.md` has no section "Volumes" and no table of scenes or of crossings; and none of them is written.
`scans.parquet` has all its columns in every run: `scene` and the two counts of A-scans come from the name of the
scene and from the record of the shot, and `voxels_shown` is -1. `test_legacy_networks_write_no_truth_and_the_readme_says_so`
holds all of it through `check_dictionary`. Legacy runs are a tested way of the command today (eight places of
`W:tests/test_octa_dataset.py`).

### 7.4 Sizes
Packed, one 3 mm scene of 300 A-scans, each array measured apart: `lumen` 0.90 to 1.06 MB, `piece` 0.93 to 1.07,
`calibre_um` 0.86 to 0.97, `centreline` 0.49 to 0.56, `kind`, `bed`, `kinds`, `beds` 0.23 to 0.27 each, `layer` 0.06
to 0.07 ([R], six eyes, 67 to 70 cells), `vessel` 0.14 to 0.16 ([U], three eyes, 64 cells). **The truth file: 4.32
to 4.89 MB** in six eyes, written in the form of this text (4,318,870 to 4,889,830 bytes, [A]; those of eyes 6001
and 6005 also [F], with the same bytes; 1.1 to 1.3 s to pack; MB = 10^6 bytes). **The cells file: 2.61 to 2.96
MB** with its eight slab arrays ([A]; `cover` is 92 MB unpacked on 64 cells). `shown` 0.21 to 0.23 MB a scan as
bytes ([U]; 0.17 MB is of bits packed eight to a byte, which is not this form). The network 9.5 MB (SP 15: the prototype's own
files, not as `interchange.save` writes them). **A 3 mm scene with one scan: about 17.5 MB of truth, cells,
network and `shown` beside about 1.1 MB of pictures and labels** (8.9 MB for 8 scans, SP 43).
**The network is written once a scene, and so once for every preset of a field:** the name of a scene holds the
number of its preset, and the command reads the network of an eye in a field for every preset of that field
(`W:octa/dataset.py:1165-1168, 2846-2858`). A run of the three 3 mm presets so holds the same 9.5 MB three times
an eye (my arithmetic). The first data set has one preset. One copy an eye and field was not taken (section 14).
**6 mm: nothing was measured as a file of an eye.** By the lumen voxels of the one 6 mm prototype field that was
drawn (998,384 against 405,336 at 3 mm, with 4 x 4 lines; `three_d/exp1/truth/cost_eye6001_6mm.json` and
`cost_eye6001_3mm.json`) and of a stand-in of four copies of a 3 mm field on 500 A-scans of 12 um (1,232,056 lumen
voxels with 4 x 4 lines, [R]; 1,369,442 with the 8 x 8 lines that R3.2 asks there, 11 % more, and a truth file of
11.5 MB with an empty `layer`, [A] `big_500x12um.json`): assumed 12 to 15 MB of truth, about 8 MB of cells and 24
to 35 MB of network a scene. In memory a voxel takes 20 bytes: 115 MB for 300 x 300 x 64 and 320 MB for 500 x 500
x 64 (my arithmetic).

### 7.5 The README: a section "The truth in depth"
Every number in braces is computed from `run.json` and the rows. Each sentence is built by the module and held by
the test named; the sentences of what the truth is NOT are 6 to 10 and 13.

| # | sentence, word for word | test |
|---|---|---|
| 1 | "For every scene this data set holds the network of its vessels (`networks/`) and a truth volume (`truth/`): for every voxel of the field how much of it is lumen, and the kind, the bed, the calibre and the piece of the widest vessel in it. The volume is drawn from the network as tubes in space, by one rule, and from nothing else. There are {N} scenes." | `test_the_readme_counts_the_truth_volumes_of_the_run` |
| 2 | "A piece of vessel is every point within its lumen radius of the straight line between its two nodes; the lumen is the union of the pieces. `lumen` over 20480 is the part of a voxel's sample lines along the beam that lies in lumen ({n} x {n} lines an A-scan for {preset}): exact along depth to one step of 1/{s} um, sampled across. By the tests of the package the lumen of a bed is the volume of the union of its tubes within {t} %. One vessel is not counted so closely: a lumen of {d} um that runs along the beam is counted by whole sample lines, as {a} to {b} of its volume by where it stands between them. `centreline` marks every vessel wherever it stands." ({t} is `truth.VOLUME_TOLERANCE`, {d} `truth.THIN_LUMEN_UM`, {a} and {b} come from `tubes.lines_inside` for each pitch of the run: no number of this sentence is typed.) | `test_the_readme_states_the_rule_and_the_lines_of_the_run` |
| 3 | "A volume has the axes (depth, row, column). A voxel is one A-scan wide and 5 um deep: {p} x {p} x 5 um for {preset}. `origin_mm` and `step_mm` of a file give the place of every voxel in the frame of the network, also for an eye that is written as a left eye, whose volumes are flipped as its pictures are; the files of a network are never flipped. For a place on a face between two voxels the lines below may give either of the two. {N} of {M} scenes have the standard depth axis of 64 cells from 20 um above the inner limiting membrane." | `test_the_readme_gives_the_voxel_of_every_preset_of_the_run` |
| 4 | "`vessel` is the hard label of this data set: 1 where a voxel is at least half lumen or the centre line of a vessel passes through it. Here it holds {p} % of the lumen volume, and its voxels together have {q} times the lumen volume: a count of `vessel` voxels is not a volume. {c} % of the voxels on a centre line are less than half lumen. Any other threshold on `lumen` is a rule of your own." | `test_the_readme_numbers_on_the_hard_label_are_those_of_the_rows` |
| 5 | "Where several vessels have lumen in a voxel the widest has its `piece`, `kind`, `bed` and `calibre_um`, and `kinds` and `beds` name them all: {a} voxels hold two kinds, {b} of them an artery and a vein. A sum of `lumen` over the voxels of one bed is therefore not the volume of that bed. The volume and the length of every bed and kind, each drawn by itself, are columns of `scenes.parquet`. Bed 1 is not the superficial capillaries alone: every drawn artery and vein has bed 1, wherever it lies." | `test_the_readme_counts_the_voxels_of_two_kinds_and_says_what_a_sum_is_not` |
| 6 | "The truth volume is geometry. It is no picture of a device and no volume that a device could deliver: it has no signal, no noise, no tail under a vessel, no blur of a beam and no motion, and no scan was read to make it. This data set holds no angiography volume; its pictures are en face projections of slabs." | `test_the_readme_says_what_the_truth_volume_is_not` |
| 7 | "It is flat at its top: depth is counted from the inner limiting membrane of the model at each A-scan. A real retina is curved, and a real volume is not flattened so." | the same |
| 8 | "It is lumen and nothing else: no vessel wall, no tissue, no capillary that the network does not have and nothing of the nerve head. It is the truth of a simulated eye, not a grading: no person labelled a voxel, and nobody has held it against a real volume." | the same |
| 9 | "The pictures of the same scene are drawn by another rule. The instrument draws every piece as a level tube (`cells/`), so a steep vessel is shorter in depth in what the pictures are made of than in the truth. Here {a} voxels hold lumen and no cover, and {b} cover and no lumen. For a scan that did not move, of a scene whose pictures have one pixel an A-scan ({n} of {m} scenes here), the largest `cover` over the cells of a slab, over 255 and averaged over the sixteen fine pixels of each A-scan, is the label `lumen_<slab>` (the line `label` below). A projection of `lumen` is not." | `test_the_readme_counts_where_truth_and_cells_part` |
| 10 | "The eyes have faults of depth, and the truth shows them as they are; none is mended. Here {a} units of lumen lie in an artery and in a vein at once ({b} % of the lumen of arteries and veins), and the lumen of each bed lies among the layers as follows: {table of beds by layers, in % of the bed}. The row of bed 1 holds every drawn artery and vein with the superficial capillaries. Vessels through each other away from a crossing of an artery and a vein are not counted." | `test_the_readme_counts_the_faults_of_depth_of_the_run` |
| 11 | "`crossings.parquet` lists the {n} places where a drawn artery crosses a drawn vein in a field; no crossing of a capillary is listed. `artery_above` says which of the two is on top in the volume: the artery in {m}. `artery_on_top` is the order that the eye planned; the two differ in {k} crossings, the lumens lie through each other in {l}, and for {j} no two pieces were found." | `test_the_readme_counts_the_crossings` |
| 12 | "`shown/<id>.npz` says for every voxel whether the scan could have shown flow there: whether an A-scan read a signal above 0 in that depth cell before any noise, in a volume that left some of it. It is 0 in a B-scan that a blink took, unless a second volume read the place. {N} of {M} scans did not move: for them voxel (k, i, j) of `shown` is voxel (k, i, j) of the truth, and for the {p} of {q} presets of this run whose pictures have one pixel an A-scan, pixel (i, j) of a picture lies over it; for the others a pixel and a voxel meet in millimetres, by the lines for a pixel and for a voxel. In the scans that moved {d} A-scans read another place (`shift_px`), {e} of them beside the field, which no file holds; the truth as such a scan read it is in no file, and `truth.volume` of the package draws it from the shifts." | `test_the_readme_counts_the_scans_that_did_not_move` |
| 13 | "`shown` is a mask to lay on the truth, not a label and not a part of the lumen: the beam is wider than a capillary, so it is also 1 beside a vessel. It is computed from the instrument's cells. It does not say that a vessel stands out from the noise or from a tail, and a dark line or a shadow that only dims a vessel does not change it. `bed` is a label of the network and not a slab of a device; `slab_first_<slab>` and `slab_end_<slab>` of `cells/` say which depth cells a picture reads." | `test_the_readme_says_what_shown_and_bed_are_not` |
| 14 | "Split by eye. Two scenes of one eye show the same vessels, whatever their field or preset." | `test_the_readme_says_to_split_by_eye` |
| 15 | For a data set of legacy networks, in place of 1 to 14: "This data set was made from networks of before the exchange format. It holds no network, no truth volume and no crossings." | `test_legacy_networks_write_no_truth_and_the_readme_says_so` |
| 16 | The notice, where a preset of the run carries it (section 11). | `test_the_notice_names_the_truth_the_cells_and_shown` |

**Reading it.** These lines stand in the README as they are, and `test_the_readme_lines_on_the_truth_run_as_written`
runs them on a data set with a right and a left eye, a preset with one pixel an A-scan and one with another
export, and at least one scan that did not move. It holds that `voxels` has only voxels of the volume, that every
node in the volume falls into a voxel whose `centreline` names a piece at least as wide, that `label` is
`lumen_<slab>` of the scan that the lines pick, and that `same` is true. Three of the lines guard against a
wrong reading:
- *`in_volume`.* A network holds field and margin. Of the 147,930 nodes of prototype eye 6001 only 90,553 lie in
  the volume and 29,519 get an index below 0, of which numpy would read 26,340 at the other side of an array
  without an error ([B] `nodes_outside_eye6001.json`); for eye 6005 it is 79,530 of 130,189 in the volume, 25,421
  below 0 and 22,581 read at a wrapped place ([X] `readme_lines_mended.json`).
- *`still`.* `not_shown` is right only for a scan that did not move. The line picks one and stops with an
  `IndexError` for a scene that has none.
- *`one_pixel_an_a_scan`.* The label is the largest cover only where the pictures have one pixel an A-scan.

The lines ran as written on the files of prototype eye 6005 in the form of this text, with the columns `a_scans`,
`pixels` and `a_scans_displaced` added to its two tables ([X]: all 79,530 nodes in the volume lie in a voxel whose
`centreline` names a piece at least as wide; `same` is true). An earlier form of the lines ran on a planted data set
([K]) and on two prototype eyes ([F]). Today's test counts the lines of the README
(`len(reading) == 9 and len(formula) == 5`, SP 29); both numbers change. `np`, `pd` and `hashlib` are numpy,
pandas and the module of the standard library, imported as the README's lines do today.

    scenes = pd.read_parquet("scenes.parquet")
    scene = scenes.iloc[0]["scene"]
    truth = np.load(f"truth/{scene}.npz")
    share = truth["lumen"] / 20480.0
    vessel = truth["vessel"] > 0
    # 0 none, or a centre line without lumen; 1 artery, 2 vein, 3 capillary
    classes = np.where(vessel, truth["kind"], 0)
    lumen_mm3 = truth["lumen"].sum(dtype=np.int64) / 20480.0 * abs(np.prod(truth["step_mm"]))

    origin, step = truth["origin_mm"], truth["step_mm"]       # depth, y, x: the order of the axes
    k, i, j = 12, 3, 5
    depth_mm, y_mm, x_mm = origin + np.array([k, i, j]) * step
    nodes = pd.read_parquet(f"networks/{scene}_nodes.parquet")
    places = nodes[["depth", "y", "x"]].to_numpy()
    voxels = np.floor((places - origin) / step + 0.5).astype(int)   # one (k, i, j) per node
    # a network holds field and margin: keep the nodes that lie in the volume
    in_volume = ((voxels >= 0) & (voxels < truth["lumen"].shape)).all(axis=1)
    voxels = voxels[in_volume]

    segments = pd.read_parquet(f"networks/{scene}_segments.parquet")
    piece = truth["piece"]
    strand = np.where(piece >= 0, segments["strand"].to_numpy()[piece], -1)

    one_pixel_an_a_scan = scenes[scenes["pixels"] == scenes["a_scans"]]
    scene = one_pixel_an_a_scan.iloc[0]["scene"]
    truth = np.load(f"truth/{scene}.npz")
    vessel = truth["vessel"] > 0
    cells = np.load(f"cells/{scene}.npz")
    cover = cells["cover"]
    slab = "superficial"
    depth = np.arange(cover.shape[0])[:, None, None]
    in_slab = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])
    in_slab = np.repeat(np.repeat(in_slab, 4, axis=1), 4, axis=2)
    fine = np.where(in_slab, cover, 0).max(axis=0)
    a = fine.shape[0] // 4
    label = (fine.astype(np.float32) / np.float32(255)).reshape(a, 4, a, 4).mean(axis=(1, 3))
    cover_a_scans = cover.reshape(cover.shape[0], a, 4, a, 4).sum(axis=(2, 4), dtype=np.uint16)

    scans = pd.read_parquet("scans.parquet")
    still = scans[(scans["scene"] == scene) & (scans["a_scans_displaced"] == 0)]
    scan = still.iloc[0]                                      # a scan that did not move
    shown = np.load(f"shown/{scan['id']}.npz")["shown"] > 0
    not_shown = vessel & ~shown                               # vessel that this scan could not have shown

    digest = hashlib.sha256()
    for name in sorted(truth.files):
        array = np.ascontiguousarray(truth[name])
        digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        digest.update(array.tobytes())
    same = digest.hexdigest() == scenes[scenes["scene"] == scene].iloc[0]["truth_sha256"]

In words, not as code: a network that takes (channel, depth, height, width) gets `share[None]`; a converter to
another file format needs the order of the axes and `abs(step)` as the three spacings.

## 8. The code

**R8.1 Two new modules; no requirement, no console script, no data file.**

| module | holds | loads |
|---|---|---|
| `octa/tubes.py` | The rule of section 3 and nothing else: pieces as arrays, sample lines, chords, whole units, the centre line. No scene, no file, no table. | numpy |
| `octa/truth.py` | The truth of a scene in the types of its file, its axis and its layers, the cells, what a scan could show, the crossings, the numbers of a row, the digest, the flip of a left eye; `VOLUMES`, the source of the dictionary of volumes. | numpy, `tubes`, `surfaces`, `scene`, `acquire`, `interchange` |
| `octa/dataset.py` | The files, the rows, the tables, the dictionary, the check, the README. | as today |

**PARTS** from the plan, which names `octa/raster.py` and `octa/labels.py` (PLAN:73). A test holds the exact numpy
names of `raster.py`, and the scratch raster uses eighteen others (SP 70); two rules for a lumen in one module would
be mixed up; `labels.labels(scene, shot)` is per scan and the truth per scene. Both modules load no Vivarium and no
growth engine and enter `OF_THE_LABELS` and `PUBLIC` of `tests/test_octa_package.py` (SP 144).

**R8.2 Public functions.**

    tubes.Tubes(ends_um, radius_um, kind, bed, row)          # a record of arrays; ends as (piece, end, (x, y, depth))
    tubes.Plane(rows, columns, pitch_um, lines)
    tubes.lines_per_a_scan(pitch_um: float) -> int
    tubes.lines_inside(diameter_um: float, pitch_um: float) -> tuple[int, int]
    tubes.check_tubes(tubes: Tubes, plane: Plane) -> None
    tubes.shares(tubes: Tubes, plane: Plane, top_um: float, step_um: float, count: int,
                 use: np.ndarray | None = None, shifts: np.ndarray | None = None,
                 band: int = 16) -> dict[str, np.ndarray]

    truth.depth_axis(nodes, segments, centre_mm, field_mm) -> tuple[int, int]
    truth.tubes_of(nodes, segments, centre_mm, field_mm, a_scans) -> tuple[tubes.Tubes, tubes.Plane]
    truth.volume(nodes: pd.DataFrame, segments: pd.DataFrame, meta: Mapping[str, Any],
                 layer_grid: Mapping[str, np.ndarray], centre_mm: tuple[float, float],
                 field_mm: float, a_scans: int,
                 shifts: np.ndarray | None = None) -> dict[str, np.ndarray]
    truth.check(arrays: Mapping[str, np.ndarray], segments: pd.DataFrame) -> None
    truth.measures(nodes, segments, meta, layer_grid, arrays) -> dict[str, Any]
    truth.against_cells(scene: Scene, lumen: np.ndarray, first_cell: int) -> tuple[int, int]
    truth.cells(scene: Scene, first_cell: int, cells: int) -> dict[str, np.ndarray]
    truth.shown(scene: Scene, shot: Shot, first_cell: int, cells: int) -> dict[str, np.ndarray]
    truth.crossings(nodes, segments, meta, arrays) -> list[dict[str, Any]]
    truth.flipped(arrays: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]
    truth.digest(arrays: Mapping[str, np.ndarray]) -> str

- `tubes.shares` gives `lumen` (whole units), `piece`, `centreline`, `kinds`, `beds` and `pieces_without_a_line` on
  a depth grid whose top and step are whole numbers of steps (5 um is 1,280 steps of 1/256 um; 12.5 um is 3,200).
  `use` says which pieces are drawn (a kind or a bed by itself); `shifts` are those of one volume of a displaced
  scan, in whole fine pixels; `band` is the number of A-scan rows that are drawn at a time and changes no byte.
- **`truth.volume` takes the tables and the description of a network and the pattern, not a scene and not a
  preset.** It gives the arrays of section 2 in the frame of the eye. *Reason:* the truth then rests on nothing of
  a preset but its field and its A-scans, and anyone with the package can draw it again from the four files of a
  network (4.1, 5). The description is there for the door at the edge of a network (R8.3). `shifts` is there for a
  scan that moved; the data set does not use it. **A truth on another depth step is `tubes.shares`** (a test holds
  12.5 um). `truth.volume` has no argument for it in version 1, because the hard label, `truth.check`,
  `first_cell` and the divisor of the README are those of a cell of 5 um.
- `tubes.lines_inside` gives the least and the greatest number of sample lines inside a lumen of that diameter
  along the beam, over `PLACES` x `PLACES` places of its axis in one square of lines (R3.9); the README prints it.
- `truth.measures` gives the columns of 7.3 that need a kind or a bed drawn by itself. It computes the chords of a
  band once and unites them by group: the three kinds, the five beds, and arteries and veins together: nine
  unions beside the truth's own. `truth.against_cells` counts `voxels_truth_only` and `voxels_cells_only` cell by
  cell from `scene.cell(k).cover` while the truth is held, so that the cover of all cells is never alive beside
  the truth (one cell of the fine grid is 4 MB at 500 A-scans). `truth.flipped` gives the arrays of any volume
  file as a left eye is written (R1.5, R5.4), as views.
- Constants of the format, not settings: `FIRST_CELL`, `CELLS`, `BLOCK_CELLS` = 16, `MOST_CELLS`, `UNITS` = 20480,
  `CROSSING_REACH_UM`, `VOLUME_TOLERANCE` = 0.01, `THIN_LUMEN_UM` = 6.0 (assumed: about the lumen of a capillary; the pilot
  may set it to the median capillary of its eyes) and `tubes.PLACES` = 256. A data set has no setting of the truth,
  and a params file gets no section for it.

**R8.3 Doors** (SP 140). `tubes.check_tubes` refuses, by name and with the first row: an end that is not finite, a
radius below 0, a kind or a bed that the format does not have, a pitch above 20 um. `truth.volume` refuses tables
without one of the columns that it reads, a description without its `field`, a layer file without one of the
eleven surfaces, shifts of another shape than the A-scans, and **a field at the edge of the network.** A network
holds the pieces whose middle lies in its field and margin, so a piece just outside can reach in by half its
length and its radius, and the tables do not have it. The field of the truth therefore has to lie inside field and
margin of the network (`meta["field"]`: `centre`, `side`, `margin`, as `W:octa/scene.py:1443-1461` reads them)
with the widest lumen radius and half the longest piece of the tables to spare on every side; the message names
the side and the lengths. *Measured:* that spare is 46 and 62 um in two prototype 3 mm fields (longest piece 39.7
and 42.7 um, widest radius 26.6 and 40.7 um; [X] `spare_at_the_edge.json`). A scene asks for a border of 86 to 161
um for the six presets (`W:octa/scene.py:427-436`), so a field of these networks that a scene takes, the truth
takes. *Assumed* for the networks of the package, whose vessels near the disc are wider; the pilot counts it.
`truth.cells`, `truth.against_cells` and `truth.shown` refuse a scene of a legacy network (its description says
`legacy`), before an array is made.

**R8.4 How the data set command calls them, and with which options.** In `_fill`, for a scene without a row, before
its first scan (a sketch):

    net, grid = made.network, made.scene.grid
    interchange.save(out / "networks" / prefix, net.nodes, net.segments, net.meta, net.layer_grid)
    arrays = truth.volume(net.nodes, net.segments, net.meta, net.layer_grid,
                          grid.centre_mm, grid.field_mm, grid.a_scans)
    truth.check(arrays, net.segments)
    first_cell, cells = int(arrays["first_cell"][0]), arrays["lumen"].shape[0]
    measured = truth.measures(net.nodes, net.segments, net.meta, net.layer_grid, arrays)
    parted = truth.against_cells(made.scene, arrays["lumen"], first_cell)        # cell by cell
    written = truth.flipped(arrays) if left else arrays                         # views, no copy
    row = _scene_row(run, made, arrays, measured, parted,
                     truth.crossings(net.nodes, net.segments, net.meta, written))
    row["truth_sha256"] = truth.digest(written)
    _write(out / "truth" / f"{prefix}.npz", _npz(written)); del arrays, written
    cover = truth.cells(made.scene, first_cell, cells)                          # after the truth is dropped
    _write(out / "cells" / f"{prefix}.npz", _npz(truth.flipped(cover) if left else cover)); del cover
    _write_whole(out / "scenes" / f"{prefix}.json", _json(row))

and in `_write_scan`, after the labels, `truth.shown(made.scene, shot, first_cell, cells)` goes into
`shown/<id>.npz`. The closing step makes `scenes.parquet` and `crossings.parquet` from the rows of the scenes, as it
makes `scans.parquet`; it still reads no network and renders nothing (SP 24).
- **The truth, the cells, the network and `shown` are always written. No option leaves them out, and
  `--keep-networks` (`keep_networks`) goes.** *Reason:* the plan says "with every data set" (PLAN:25), and a data
  set in which a file may be missing makes every loader branch.
- **`--legacy-networks` writes none of them.** A network of before the format cannot be saved (SP 12) and has six
  surfaces (ST 4.1). `run.json` records `truth.written` false, so the choice is part of the digest of a run, and the
  README says sentence 15. Such runs are for tests of the command; `legacy_network` leaves the package with the
  port's last wave (SI, section 12).
- `--fine-labels`, `--png-labels` and every other option stay as they are. No picture of the truth is written.

**R8.5 Bounds on memory and time.**
- `tubes.shares` draws the lines in bands of 16 A-scan rows, lays each band on the voxels and drops it. The truth of
  a scene is measured, written and dropped before the cover of its cells is made, and both before the first scan
  of the scene: the sketch of R8.4 is in that order, and the order is part of the rule.
- **Measured, scratch form (all at once, 4 x 4 lines):** a 3 mm field of 91,112 to 108,260 pieces: 2.6 to 6.1 s to
  draw and 1.6 to 2.8 s to lay on the grid, peak of the process 831 to 924 MB with the scene ([R], six eyes); the
  6 mm prototype field of 401,540 pieces on 400 A-scans: 12.2 and 14.3 s, 3.3 and 3.9 s, peak 1,731 and 1,753 MB, of
  which about 0.6 GB is the scene (ST 3.4). The scratch form does not fit beside a scene at the bound of the command
  (512 A-scans under 2 GB, SP 40, 45), and with 8 x 8 lines it cannot draw at all under an address limit of 4 GB
  ([R] `run_all.err`).
- **Measured, in bands, one 3 mm scene in a process of its own** (eye 6001 on the grid of this text: the scene, the
  truth laid on the voxels in bands of 16 rows, `layer`, both files packed and written; no network files, no
  crossings, no draws by kind and bed, no scan; [A] `cost_eye6001_plex_3mm_*.json`): 9.0 and 10.1 s and a peak of
  708 MB. Of that the scene takes 1.5 to 2.2 s, the truth in bands 3.7 to 4.3 s, packing it 1.1 to 1.3 s, the
  cells and their packing 0.8 to 1.0 s. Six eyes: 7.2 to 9.4 s, and 638 to 684 MB after the truth. All at once
  the same takes 1,154 to 1,281 MB ([A]; 1,220 and 1,252 MB in [F]).
- **Measured, the draws by kind and bed** (nine unions, the chords computed again for each, which the builder
  need not do; [A]): 5.4 to 7.6 s a 3 mm scene, and 70 s on the stand-in for 6 mm with 8 x 8 lines.
- **Measured, in bands, a stand-in for 6 mm** (380,232 pieces, four copies of a 3 mm field, on 500 A-scans of 12
  um; no scene, no layer, no cover): the drawing alone 9.1 s and a peak of 240 MB with 4 x 4 lines, 37 s and 561
  MB with 8 x 8 ([R] `bands_500x12um_*.json`; both band heights that were tried give the same whole number of
  steps); drawn and laid on the voxels with 8 x 8 lines 41.7 s, 3.2 s to pack, and a peak of 1,305 MB in a form
  that keeps 64-bit stores which a builder does not need ([A] `big_500x12um.json`). One band of 32 A-scans at
  3 mm took 128 MB of new memory ([M] `probe_bands_eye6001_plex_3mm.json`).
- **Estimated, not measured; the bound of 2 GB is not shown to hold.** At the largest pattern of the six presets:
  the scene about 0.6 GB (measured on 400 A-scans only: 583 and 621 MB, ST 3.4; never on 500 or 512), the arrays
  0.32 GB, one band with 8 x 8 lines 0.56 GB: about 1.5 GB while the truth is drawn and measured. After it is
  dropped: the scene and the cover of all cells (0.26 GB at 500 A-scans on 64 cells), about 0.9 GB (my
  arithmetic). With the cover alive beside the truth it would be 1.74 GB, and 2.06 GB with a copy for a left eye:
  that is why R8.4 has its order. The command's own 6 mm test stands at 1.7 to 1.9 GB at 512 A-scans today (SP 40).
  Package B measures the whole at 512 A-scans before the bound becomes a test; if it does not hold, the truth of
  that test is drawn in a process of its own.
- **Other costs, measured:** `cover` 0.7 s; packing the truth file 1.1 and 1.6 s, reading it 1.3 s ([M]
  `probe_files_eye6001_plex_3mm.json`); a still scan with its labels 12.8 to 14.3 s at 3 mm ([A]), so the truth,
  its measures and the cells add about the time of one scan to a scene. **Not measured:** the crossings; a scene
  of 6 mm; anything on the pattern of the preset of the first data set.
- **As tests, each in a process of its own:** a 3 mm scene with its truth, its measures and its cells under 1.0 GB
  and 60 s (assumed bounds; in bands 708 MB, and about 18 s with the draws by kind and bed, [A]); the bound at
  6 mm as above.

**R8.6 What is refused, and when.** Before a run begins, as a usage error that names the entry, where the pattern
of a preset is checked today (`W:octa/dataset.py:1231-1241`): **a preset whose pitch is above 20 um**, with its
name, its field and its A-scans, unless the run is of legacy networks. `--params` may give a preset any field on
up to 512 A-scans (6 mm on 256 A-scans are 23.4 um), and the truth of every scene is always written: without this
door the run would stop in `tubes.check_tubes` after an eye was grown, against the rule of the command
(`W:octa/dataset.py:2932-2939`). Nothing else is new before a run: a pattern of at most 512 A-scans has at most
512 x 512 x 128 voxels. During a run, as a `DatasetError` that leaves what was written: a scene whose lumens need
more than `MOST_CELLS` cells, named with the eye, the field and the depth that asks for it; a field that
`truth.volume` refuses at the edge of its network (R8.3); a truth that fails `truth.check`; a scene out of memory
(today's sentence, SP 38, names the truth volume too).

## 9. The tests

Every test file sets numpy to raise (SP 147). **The budget is not known.** The merged tests are near the 45
minutes of continuous integration (SP 177), and on a stand-in the truth, its packing and the draws by kind and bed
add about 115 s to the one 6 mm test ([A]). Package B measures the new tests. Until then the 6 mm test draws the
truth without the measures, one scene is built per file and shared, and the aim (assumed) is 3 minutes for all
new tests on the shared machine.

**`tests/test_octa_tubes.py`** (planted tubes on a plane of 8 A-scans of 10 um; no scene)

| test | holds |
|---|---|
| `test_a_level_tube_has_the_units_of_the_plain_rule` | every sample line against "is this point within the radius?" asked every 0.01 um; within one step an end |
| `test_a_tube_at_45_degrees_has_its_true_height` | the same; more cells than a level tube of the same piece (the fault of the cells, PLAN:11) |
| `test_a_tube_along_the_beam_fills_every_cell_between_its_ends` | cells 3 to 12 hold lumen and no other; from ball to ball, none empty |
| `test_a_tube_nearly_along_the_beam_is_the_tube_along_it` | angles on both sides of the limit of R3.3; shares within 1e-5 |
| `test_two_tubes_that_cross_are_counted_once_and_the_wider_has_the_voxel` | units of both together = units of each less the units in both; `piece`; both bits in `kinds` and `beds` |
| `test_among_equal_radii_the_earlier_row_has_the_voxel` | planted, with the order of the rows turned round |
| `test_a_tube_that_ends_in_the_field_is_round_at_its_end` | lumen one radius beyond the node and none further |
| `test_a_tube_that_leaves_the_field_gives_what_lies_over_the_field` | no end at the border; nothing wraps round |
| `test_a_vessel_in_four_pieces_is_the_vessel_in_one` | the same units voxel for voxel; no empty line at a sharp bend |
| `test_two_radii_meet_in_a_rounded_shoulder` | the units beyond the node against the form of R3.1 |
| `test_a_piece_of_no_length_is_a_ball_and_two_nodes_5_nm_apart_change_nothing` | ST 1.1, 3.2 |
| `test_a_tube_above_the_membrane_lies_in_cells_below_0` | lumen in negative cell numbers; none lost |
| `test_the_shares_are_those_of_points_asked_one_by_one` | random tubes; the rule evaluated point by point, as the 2D data set tests its masks (SP 133) |
| `test_the_volume_of_random_tubes_is_that_of_their_union` | within 1 %; the union by lattice points |
| `test_pi_r2_length_is_not_the_reference` | a planted branch and a free end, so that nobody mends the test above with it |
| `test_a_tube_along_the_beam_is_counted_by_whole_sample_lines` | the known limit, held: a lumen of 6 um on lines 2.5 um apart with its axis on a line, between two lines and between four has 5, 6 and 4 lines, exactly; `lines_inside` gives 4 and 6 (R3.9) |
| `test_a_tube_between_the_sample_lines_is_counted_and_its_centre_line_is_marked` | `pieces_without_a_line` is 1 |
| `test_sample_lines_are_at_most_2_5_um_apart` | `lines` for the six pitches; 20,480 units a voxel for both; a pitch above 20 um refused |
| `test_units_are_conserved` | sum of `lumen` = steps of merged chord, as whole numbers; on two depth grids |
| `test_all_axis_length_lies_in_marked_voxels` | axes planted off edges and corners; a node on a face, planted in whole steps of the raster, belongs to the voxel that has that face (R1.2) |
| `test_an_axis_through_edges_marks_what_it_passes_and_may_mark_what_it_touches` | R3.7: every voxel passed for more than 1e-9 um is marked; every marked voxel is passed or touched |
| `test_bands_and_the_order_of_the_pieces_do_not_change_a_byte` | bands of 1, 7 and all rows; pieces shuffled, `piece` mapped back |
| `test_a_displaced_a_scan_reads_through_its_shift` | against a plain reading of the lines |
| `test_a_depth_step_of_12_5_um_is_3200_steps` | the grid that a later volume needs is served; 51,200 units a voxel |
| `test_the_arrays_of_the_planted_network_have_this_digest` | the stored SHA-256 (R3.8) |
| `test_the_module_computes_with_five_operations` | the syntax tree: the exact set of numpy names of the module, no power operator and no matrix product (R3.8) |
| `test_what_tubes_cannot_be_is_refused_by_name` | R8.3 |

**`tests/test_octa_truth.py`** (a small network of the exchange format with eleven surfaces, from
`tests/octa_helpers.py`; one scene, shared)

| test | holds |
|---|---|
| `test_the_types_of_the_file_and_the_values_without_a_vessel` | section 2, array by array |
| `test_the_arrays_are_of_one_mind` | R2.2, and `truth.check` raises by name when one is broken |
| `test_kind_bed_and_calibre_are_those_of_the_piece_in_the_segment_table` | 4.1, 2 |
| `test_vessel_is_half_lumen_or_a_centre_line` | on the stored arrays; a capillary thinner than a voxel is `vessel` along its whole line |
| `test_the_layer_of_a_voxel_is_that_of_the_layer_file_read_plainly` | eleven surfaces; a planted lumen above the inner surface is in layer 0 |
| `test_the_standard_axis_and_how_it_grows` | -4 and 64; a planted lumen above or below adds blocks of 16; beyond `MOST_CELLS` refused; no lumen outside |
| `test_the_arrays_of_the_helper_network_have_this_digest` | the stored SHA-256 of all arrays of `truth.volume`, `layer` among them (R3.8) |
| `test_a_field_at_the_edge_of_a_network_is_refused` | R8.3: a planted piece just outside; the message names the side |
| `test_origin_and_step_find_the_voxel_of_a_node` | right and left eye, nodes planted off the faces; the six numbers of row and file are equal |
| `test_the_truth_is_drawn_again_from_the_tables` | 4.1, 5 |
| `test_the_cover_is_the_scene_s_and_0_outside_its_cells` | 4.1, 6 |
| `test_the_largest_cover_over_a_slab_is_the_2d_lumen_label` | 4.1, 7: every slab of two presets, still and moving |
| `test_the_volume_of_each_kind_and_bed_drawn_by_itself` | 4.2, 9 |
| `test_the_numbers_of_a_row_are_those_of_the_arrays` | every column of 7.3 by a second, plain computation |
| `test_shown_is_what_the_two_functions_of_the_acquisition_give` | still, moving, two volumes; 0 outside the scene's cells |
| `test_shown_is_0_where_a_volume_left_no_flow` | a blink in a preset of one volume: 0 in its band; in a preset of two volumes: what the second volume read; a reflectance a decade below the median: 0 (R5.1) |
| `test_an_a_scan_that_read_beside_the_field_is_counted` | a shift at the border of the field: `a_scans_beside_field` (R5.4) |
| `test_a_left_eye_flips_columns_and_the_x_of_a_shift` | R1.5, R5.4: `cover` read through `shift_px` as written gives what the scan read, for the A-scans that read inside the file |
| `test_a_planted_crossing_is_measured_not_copied` | depths that contradict the listed order; pieces, depths, gap |
| `test_a_crossing_without_pieces_is_counted` | -1, NaN, the count of the row |
| `test_a_legacy_network_is_refused_before_an_array_is_made` | R8.3 |
| `test_the_truth_of_a_3mm_scene_in_a_process_of_its_own` | memory and time (R8.5) |

**`tests/test_octa_dataset.py`** (added to; the tests of the table of 7.5 and the test of its lines are among them)

| test | holds |
|---|---|
| `test_a_data_set_has_a_network_a_truth_and_cells_for_every_scene_and_shown_for_every_scan` | a run with every preset |
| `test_two_runs_give_the_same_bytes_in_every_file_of_the_truth` | today's test, wider |
| `test_a_scene_that_was_stopped_is_written_again_with_the_same_bytes` | 7.2 |
| `test_the_truth_of_a_data_set_is_the_rule_applied_to_its_network` | from the files alone: drawn again byte for byte, and a sample of voxels by the rule point by point |
| `test_the_dictionary_describes_every_array_of_a_volume_file` | and refuses an array more or less, another type or shape, a volume file of a scene without a row |
| `test_the_codes_and_divisors_of_the_volumes_are_read_from_their_sentences` | 20480, 255, the codes, held against the files (SP 30) |
| `test_the_files_of_a_network_are_not_flipped` | a left eye |
| `test_the_command_has_no_option_to_keep_networks` | the help; `test_the_command_hands_every_option_on_to_the_run` changes with it |
| `test_two_presets_of_one_pattern_give_the_same_truth_and_other_cells` | two runs on the same networks whose preset differs in inset, slabs and beam (through params): `truth/<prefix>.npz` has the same bytes, `cells/<prefix>.npz` other bytes |
| `test_a_preset_with_another_export_keeps_its_volumes_on_the_a_scans` | `pixels` in the row; the README counts it; nothing is claimed of its label (R1.6) |
| `test_a_pitch_above_20_um_is_a_usage_error_before_an_eye_is_grown` | beside the test of 513 A-scans (R8.6) |
| `test_legacy_networks_write_no_truth_and_the_readme_says_so` | through `check_dictionary`: none of the new files, no section "Volumes", `voxels_shown` -1 (7.3) |
| the existing 6 mm test in a process of its own | with truth and cells; the bound of 2 GB is held only once package B has measured it at 512 A-scans (R8.5) |

Tests that fix today's layout by exact lists change (SP 31): the tables, the public names, the count of lines.

## 10. What waits, and what the README says the truth is not

**The README says it is not** (7.5, sentences 6 to 10 and 13): a picture or a volume of a device; a signal; curved
as a retina is; wall or tissue; a grading; held against a real volume; the instrument's own drawing; free of the
eyes' faults; the volume of a bed when summed over a label; "the vessels" when cut at half; a slab; visibility.

**What waits.**
- **The faults of depth in the eyes** (step 7 of the plan): the port's work. Until they are 0 the truth shows and
  counts them (4.4). Vessels through each other away from a crossing get their count with step 7; if a data set has
  left by then, as a new format version. Volumes at 6 mm wait for that step (PLAN:92).
- **The signal volume V** (step 9). Nothing of it is specified here. Its place: it is per scan and gets folders of
  its own; this text names none. So that nothing of the truth has to move for it: the truth is per scene under
  `truth/`; `VOLUMES` describes any volume file with its axes; `tubes.shares` already takes a depth step and shifts,
  so the truth on V's grid, as a scan read it, is the same code (a test holds 12.5 um); `shown` is defined on the
  cells of the truth, and V defines its own. The cover has no form on another depth step (ST 4.2).
- **One truth for a scan of two volumes that read different places** (a share can be averaged, a kind cannot,
  ST 4.3), and a truth file per displaced scan: with V.
- **Other devices and 6 mm.** The rule is ready for every preset (8 x 8 lines above 10 um). Sizes and times at 6 mm
  are estimates, 8 x 8 lines were never drawn on an eye, and no truth of a 6 mm field was held against a second
  computation (ST 4.4).
- **Speed:** no array; the flow is not solved. **Also not in version 1:** a copy in NIfTI, a number for a whole
  drawn vessel, the avascular zone as a volume, a faster raster.

## 11. The notice

By the words of the notice (`presets_noncommercial.NOTICE`, the one constant that holds them, and the shipped file
that a test holds equal to it) [Left out of this copy: words of the notice of three device presets.] the three presets are covered, not the presets
alone, and a preset goes as a whole: its values and its evidence (SP 159, 161; the owner's decision D26, SI 10.2).
This text does not repeat the words, which may still change (SP 162). For a scene of `angiovue_3mm`, `triton_3mm`
or `triton_6mm`:

| file | covered | why, by the text |
|---|---|---|
| `cells/<prefix>.npz` | **yes** | A label rendered with the preset: its lumens are drawn with the radius that the preset draws, on its grid, and its slabs are cut by its rules. |
| `shown/<id>.npz` | **yes** | A label of a scan rendered with the preset: it follows its beam and its count of looks. |
| `truth/<prefix>.npz` | **yes, by the plain reading** | It is a label, and it is made with the preset: on its A-scans and its field. It takes nothing else from it (R8.2 and its test), and no number that was fitted on the two data sets enters it. The notice does not draw that line. |
| its rows in `scenes.parquet` and `crossings.parquet` | as its rows in `scans.parquet` today | They hold counts of those labels. |
| `networks/<prefix>...` | **no** | The graph of the eye: no value of a preset is in it, and it is neither a picture nor a label (SP 164). |

**R11.1** The section "Notice" of the README names the folders `truth/`, `cells/` and `shown/` of those presets
beside the pictures and labels and prints how many scenes each rendered; `dataset.json` gets `noncommercial_scenes`.
No file carries the words in itself, as no label file does today (SP 164); the words stay in the one constant
(SP 165), and they may still change (SP 162). [Left out of this copy: a passage written for the owner of the project.]

## 12. The work

**Merged first.** The instrument's branch (E34): every package below lives under `octa/`. The port (E29) with its
fix, and one role table: for package F, for a run without `--networks`, and for the crossings on real networks. The
truth reads `interchange.TREE_ROLES` and never a role number.

| # | package | files | done when | needs |
|---|---|---|---|---|
| A | The rule | `octa/tubes.py`, `tests/test_octa_tubes.py` | Its tests pass, also alone. Before the rounding of R3.4 is added, the heights of eye 6001 at 3 mm are those of the scratch module within 1e-9 um (a check outside the tests; the tolerance is assumed, because the ends come from the tables by other operations than the scratch form's). The stored digest holds on the three Python versions of continuous integration. The drawing in bands with 8 x 8 lines on 500 A-scans is measured in a process of its own. | the instrument's branch as a place; numpy alone |
| B | The truth of a scene | `octa/truth.py`, `tests/test_octa_truth.py`, `tests/octa_helpers.py` (a network with eleven surfaces), `tests/test_octa_package.py` | The agreements of section 4 pass on two presets, still and moving. Memory at the largest pattern and the time of the draws by kind and bed are measured and stand in `docs/model.md`. `PUBLIC` has the names. | A |
| C | The data set | `octa/dataset.py`, `tests/test_octa_dataset.py`, `tests/test_packaging.py` | A data set with every preset passes `check_dictionary`; two runs give the same bytes; a stopped scene is written again; `--keep-networks` is gone from the help; a legacy run writes none of the new files. | B |
| D | The dictionary and the README | `octa/dataset.py`, `octa/truth.py` (`VOLUMES`) | Every sentence of 7.5 has its test; the lines run as written, also for a left eye; codes and divisors are read from the sentences. | C |
| E | The documents | `CLAUDE.md`, `docs/model.md` 12, `docs/validation.md` 7.5, the instrument's specification | Section 13 is done; the counts of tests and of public names are those of the code. | D |
| F | The pilot (step 6 of the plan) | none of the package | 8 scenes of the package's own eyes are written and read back by the lines of the README alone; sizes and times are measured; the depth reach, the crossings and the faults are counted; the assumptions of this text are measured or changed. Then the review of format version 1. | the port merged; the plan's decision 2 |
| G | The faults of depth (step 7) | the port's | Each fault is 0, or a column and a sentence. | the port's list after its merge |

A to E can be built on the instrument's branch before the port is merged. **Effort, an estimate:** by the plan 4
to 6 days for A and B and 3 to 5 days for C to F (PLAN:75, 87). The answers to the readers add about a day
(assumed): the second condition of `shown`, the two doors, the scenes with another export, the run of legacy
networks and their tests. So 8 to 12 working days after the two branches are merged, the last one or two of them
for package F, the pilot on the package's own eyes.

**Asked of the port:** the rows of the two drawn vessels of a crossing in the description (`artery`, `vein`), which
the maker has and does not write (SP 120). The format allows further keys. Until then the pieces are found by
geometry (R6.2).

## 13. The places that change in the documents

**The instrument's specification.**
- 1.1, `write_dataset`: the argument `keep_networks` goes; two modules join the list: "`tubes.py`: the rule that
  draws a piece of vessel as a tube in space, in whole units of sample lines along the beam. `truth.py`: the truth in
  depth of a scene (`volume`, `cells`, `shown`, `crossings`, `measures`), from the tables of its network."
- 6, the head, one sentence more: "What the network has in every voxel of a scene is the truth in depth (6.11): it
  is of a scene, not of a scan, and `labels` does not return it."
- 6.2, after the table: "`lumen_<slab>` is the instrument's lumen: level tubes, the radius that the preset draws.
  The lumen of the graph, as true tubes in space, is the truth volume (6.11); the two differ at steep vessels."
- A new 6.11, "The truth in depth": sections 1 to 6 of this text. Its first sentence: "For every scene the data set
  holds one volume that gives every voxel of the field what the network has there, drawn from the graph as tubes in
  space; it is an exact label in the sense of 6.2. `shown` says where a scan read flow before any noise; it is
  not `visible` in depth."
- 7, the command: `[--keep-networks]` goes from the synopsis.
- 7.3, the tree: the lines of 7.2 of this text; the line of `networks/` reads "the four files of the network of a
  scene, always (not for networks of before the format)". "About 8 files per scan" becomes "about 9 files per scan
  and 7 per scene".
- 7.3: "**The columns of the two tables.**" becomes "**The columns of the four tables.**", with the rows of
  `scenes.parquet` and `crossings.parquet` (7.3 of this text) and the four new columns of `scans.parquet`. "No
  column holds a time, a path or a date" stays true.
- 7.4, "One data dictionary, checked": "`TABLES` (the columns of `scans.parquet`, `eyes.parquet`, `scenes.parquet`
  and `crossings.parquet`), `PICTURES`, `LABELS` (`labels.py`), `VOLUMES` (`truth.py`: every array of a volume file
  with type, axes, unit, codes and meaning) and `other_files()` are the one source of `DATA_DICTIONARY.md`,
  `labels.json` and `volumes.json`. `check_dictionary(out)` refuses a data set in which a table has a column, an npz
  a key, a type or a shape, or a directory a file that the dictionary does not describe, or the reverse."
- 7.4, "A README computed from the run", one bullet more: "*the truth in depth*: the sentences of 6.11 on what the
  truth volume is and is not, with the counts of the run", and "computed from the rows" means those of scans and of
  scenes. "What a recipient computes with": "also the lines that read a volume, find a voxel in the graph and compute
  its digest".
- 7.4, last paragraph: stays true (no data file, no requirement, no console script).
- 9: the tests of section 9 of this text, as T-TV1 onward; T-DS1 and T-DS5 gain the new files.
- 10.2: one dated decision under the next free number: "The truth in depth enters format version 1 before its
  review (the plan's decision 2): the network always, a truth volume and the instrument's cells per scene, what a
  scan could show per scan, the crossings as a table. `--keep-networks` goes." And the packages A to F of section 12.
- 12, new rows: "Q31 The rows of the two drawn vessels of every crossing in the description. **Not met; asked.**
  Until then they are found by geometry." "Q32 Eleven surfaces for the layer of a voxel. **Met and built**; a
  network of before the format has six and gets no truth." "Q33 Every lumen in the layer of its bed, no lumen of an
  artery in one of a vein. **Not met; counted** in the row of a scene." Q16 gets: "and no voxel can name a whole
  drawn vessel".

**`CLAUDE.md` of the instrument's branch.**
- Testing: the two counts of tests and their minutes, as the code then has them.
- Datasets, the options of `octa_dataset`: `--keep-networks` goes from the list; one sentence more: "Every data set
  of networks of the format holds, for every scene, the four files of its network, a truth volume (`truth/`) and the
  instrument's cells (`cells/`), and for every scan what it could show (`shown/`); a run with `--legacy-networks`
  holds none of them."
- `octa/`, two entries: "**tubes.py**: the rule of the truth in depth: a piece is every point within its lumen
  radius of the line between its nodes; `shares(tubes, plane, top_um, step_um, count, use, shifts, band)` gives the
  lumen of every voxel in whole units of sample lines along the beam (20,480 a voxel of 5 um), the widest piece, the
  centre line and the kinds and beds; it computes with five operations and imports numpy alone." "**truth.py**: the
  truth in depth of a scene: `volume(nodes, segments, meta, layer_grid, centre_mm, field_mm, a_scans)` gives the arrays of
  a truth file from the tables of a network and reads no preset; `cells`, `shown`, `crossings`, `measures`, `check`,
  `flipped`, `digest`; `VOLUMES` is the source of the dictionary of volumes."
- `octa/`, **dataset.py**: `keep_networks` leaves the signature; "two tables" becomes "four tables (`scans`, `eyes`,
  `scenes`, `crossings`)"; "`TABLES`, `PICTURES`, `labels.LABELS`, `truth.VOLUMES` and `other_files` are the one
  source of the data dictionary".
- Data Structure, **OCTA data set**: "on request `labels_fine/<id>.npz` and `labels_png/<name>/<id>.png`; for every
  scene `networks/<prefix>...`, `truth/<prefix>.npz`, `cells/<prefix>.npz` and `scenes/<prefix>.json`, for every scan
  `shown/<id>.npz`, and from the closing step also `scenes.parquet`, `crossings.parquet` and `volumes.json`", and a
  new entry **Truth volume**: the table of section 2 in one paragraph, with R1.2 to R1.5.
- Dataset Rules, one rule more: "A truth volume is the rule of the tubes applied to the network and nothing else:
  `tests/test_octa_dataset.py` draws it again from the files of a data set and compares bytes, and compares voxels
  with the rule evaluated point by point. Nothing reads a preset but its field and its A-scans. The instrument's
  cells (`cells/`) and what a scan could show (`shown/`) are the instrument's and are never called truth."
- OCTA Instrument Rules, one rule more: "**The truth in depth.** `lumen` is a whole number of units; within a file
  `lumen`, `piece`, `kind`, `bed`, `calibre_um`, `kinds` and `beds` say 'none' in the same voxels; the result does
  not depend on bands or on the order of the pieces; a test holds the exact set of numpy names of `tubes.py`, with
  no power operator and no matrix product. Two stored digests hold the arrays of one planted set of tubes and of the
  network of the test helpers; a change that is not meant to change truth volumes leaves both. `shown` is 0 where a
  volume left no flow."
- Packaging: "The instrument and its measures add one console script, one file that is no Python module, and no
  requirement" stays true.

**`docs/model.md`, section 12.** 12.8, the tree: the line "networks/<prefix>... the four files of the network of a
scene (--keep-networks)" becomes the lines of 7.2 of this text, and the options lose `--keep-networks`. A new 12.12,
"The truth in depth": the rule, the grid, the arrays, what agrees with what, the measured costs. 12.7, the list of
known limits, four more: a lumen thinner than the distance of the sample lines can be missing from `lumen` and is
still on the centre line; `piece` follows the sample lines, not the box; a sum over labels is not the volume of a
bed; the faults of depth are counted and not mended; and two more: a tube along the beam is counted by whole
sample lines (R3.9), and the centre line may mark a voxel that an axis only touches at an edge (R3.7). 12.11: the
costs of R8.5 as package B measures them.
**`docs/validation.md`, 7.5:** the tests of the two modules, and what the planted tubes hold.

## 14. Choices, and what was not taken

| not taken | what it would have cost or lost |
|---|---|
| A grid of the model's own across (cubes of 5 um) | 3.5 to 14 times the voxels by the six pitches ((pitch / 5 um)^2 for 9.375 to 18.75 um; my arithmetic), no pixel under a voxel in four of six presets (pitches 9.375 to 18.75 um, SP 6), a second grid when a signal volume comes on a device's A-scans. It would free the truth of the pattern, and so of section 11. |
| The scene's own depth cells, or an axis of the truth's own per scene | 44 to 47 cells in six eyes on one pattern and 67 to 70 on another for the same networks (ST 1.3; [R]): no two files of one shape, an index that means another depth in each file, and with the scene's cells a shape that follows the slab rule of a preset. Gain: a file no deeper than its lumens ask; on disk that is nothing (R1.3). |
| `lumen` as a half float, or as share x 65,535 | A share that loads without a divisor (half float; off by 0.00024 at most, ST 3.4), or a finer step (38 of 398,193 lumen voxels still round to 0 at 65,535, [M]; the rounded chords of this text lose 115 of them, R3.4). Lost with either: sums that are exact and independent of bands and order, and R2.2 without a special rule. |
| 4 x 4 sample lines at every pitch | A thin capillary without any voxel at 6 mm (R3.2). Gain: 9 s against 37 s to draw the largest pattern ([R]). |
| 8 x 8 lines at every pitch | 4.6 times the drawing time at 3 mm (25.9 s against 5.6 s, ST 3.4) for about a hundredth of a share ([R]). |
| Sample points (4 x 4 x 4 a voxel), sixteen lines placed otherwise, an exact volume of a tube in a box | Points: the error of a share up to twice as large for level tubes and four times the tests. Other places: better along rows, worse at 30 degrees, and no longer the instrument's fine pixels ([R] `pattern.json`). Exact: no form without arc functions, whose last digit differs between libraries. |
| `piece` by the geometry of the box, or "the piece with the most lumen has it" | The first breaks R2.2 (a piece named where `lumen` is 0). The second keeps a capillary's voxel when a wide vessel clips its corner, needs the lumen of every piece in every voxel (not measured), and parts from the two calibre labels the package has, which take the widest (SP 81, 149). |
| One array of 15 bits for the pairs of kind and bed (`classes`) | 0.30 to 0.34 MB against 0.48 to 0.54 for `kinds` and `beds` ([R]), and it keeps which kind lies in which bed; it needs arithmetic to read. `several` (true in 84 % of the lumen voxels) says nothing and is dropped. |
| `calibre` in tenths of a micrometre (uint16), or as a half float | 0.51 MB ([M]) or 0.58 to 0.66 ([U]) against 0.86 to 0.97. Lost: the type and unit of the label `calibre` of the same data set, and equality with the table by one expression. |
| No stored `vessel`; the rule as a line of the README | 0.14 to 0.16 MB saved. Lost: one hard label that is part of the format and tested on the files. |
| The cover averaged on A-scans in the truth file; the fine cover only with `--fine-labels`, or with its margin | 0.95 MB against 2.6 to 2.9 ([M]); but its largest value over a slab is not the label (4.3), and the instrument's drawing would stand among the truth. A recipient gets it in one line (`cover_a_scans`, 7.5). With the margin a displaced scan could be read again from the file; 0.3 MB more (ST 3.4) and a shape that needs an offset. |
| `shift_px` of a left eye in the frame of the eye before the flip, as the steps of `events` are (SP 5) | No sign to turn. Lost: one rule for reading `cover` through a shift in the frame of the picture as written; a recipient would need the flip to use the array. |
| A truth file per scan, through its shifts | Exact for every scan; 3.4 to 5 MB a scan, and the laying on the grid again for every scan (4.0 and 3.8 s against 1.2 s for one scan of one eye on 304 A-scans, `three_d/exp1/truth/scan_eye6001_3mm.json`; the chords are not drawn again); a device of two volumes has two truths. |
| The crossings as one file a scene; the list copied as it is | A file more per scene and no single table to read; the copy is wrong in 14 of 475 rows (R6.2). |
| A description of the truth as `truth/<prefix>.json` and no table of scenes | The check of the dictionary needs the shape of a volume from a row, and a recipient one table to filter scenes by. |
| NIfTI, TIFF stacks, HDF5, Zarr; one file an array | No declared library writes them (SP 168). A NIfTI head can be written by hand (348 bytes; [M], [U]), but nothing installed reads it back, so the package would own a format that it cannot test; it has no half float, one array a file, and an nnU-Net user has to lay the files out anew anyway. |
| A switch `--no-truth` | A named way to a data set of pictures and 2D labels alone, about 16 MB and several seconds a scene less, and faster tests of the command. Lost: that every data set of the format holds the same files. |
| One module, or the plan's `raster.py` and `labels.py` | See R8.1. |
| The notice as a text array in every covered file | A copied file would carry it. No label file does today, and the words would stand in many files where they may still change (SP 162, 165). |
| Grid numbers as named scalars with a flag for a left eye; an origin at (x, y, top of the first cell) | A branch in every formula, or two conventions in one array. |
| A bound of 0.5 % on the volume of a bed | Nearer to the 0.2 to 0.3 % measured; no room for a small bed of the package's own eyes, which nobody has drawn. |
| One copy of a network an eye and field, not one a scene | 9.5 MB less for every further preset of a field (7.4). Lost: a scene whose files all begin with its own name, and the tree of the instrument's specification (7.3); the row of a scene would need a column that names its network. |
| A least length of axis in a voxel for the centre line | No voxel that an axis only touches (R3.7). Lost: the arithmetic that was checked on six fields, for a threshold that nothing measured asks for. |
| `shown` by the two functions of the first experiment alone | One definition in the experiment and in the data set. Lost: a mask that is 1 in a band of B-scans whose picture is 0 (R5.1). |
| `truth.volume` with an argument for another depth step | One function for a later signal volume. Lost: a hard label and a check that mean one thing; `tubes.shares` serves that grid (R8.2). |

## 15. Appendix: what two readers found in the draft, and what was changed

One reader tried to build from the draft and looked up what it leans on (B1 to B16, in that reader's order). The other made
its numbers, equalities and costs again on six prototype eyes (N1 to N8). Every finding was made again before it
was answered: by the lines that it cites, read at commit 4eef793 of the instrument's branch, and where it rests
on a number, by a computation of its own ([X]). All 24 are real; one sentence of N5 is not, and its answer says
why. Severity: B1 is of the first ("gives wrong labels"); B2 to B12 and N1 to N5 would mislead a user or a builder;
B13 to B16 and N6 to N8 are wording.

**The first reader.**
- **B1. `shown` is 1 where a blink took the B-scan.** Real. Made again with other seeds: 997 to 2,890 voxels in a
  band whose picture is 0. *Changed:* R5.1 has a second condition (the volume left some of the flow), R5.2 names
  the blinks, the entry of `shown`, sentences 12 and 13, a test with one and with two volumes. Found on the way
  and covered by the same condition: the reflectance of a scan can take the flow to exactly nothing as well, though
  none of 2,400 scans of the randomiser's ranges reached that level.
- **B2. Pictures that are not on the grid of the A-scans.** Real: `--params` may give a preset another number of
  export pixels, and labels are then resampled. *Changed:* R1.1, a new R1.6, 4.1 item 7, R5.5, sentences 9 and
  12, the column `pixels`, the line `one_pixel_an_a_scan`, a test.
- **B3. The bounds of a thin tube are a sample of 24 places.** Real. Counted again: a lumen of 6 um along the beam
  has 4 to 6 sample lines, 0.88 to 1.33 of its volume. *Changed:* R3.9 has the count rule for every pitch and
  calls the sample a sample; the test plants three tubes and holds their counts; sentence 2 takes every number
  from a constant or from `tubes.lines_inside`.
- **B4. Three lines of the README give wrong voxels.** Real. 25,421 nodes of eye 6005 get an index below 0.
  *Changed:* the lines `in_volume`, `still` and the comment of `classes`; the mended lines ran as written.
- **B5. Which voxel has a face.** Real. *Changed:* R1.2 names the three faces of a voxel; R1.4 says that the two
  lines may give either neighbour on a face, in any eye; the tests plant off the faces.
- **B6. `shift_px` points outside `cover` near the border.** Real: a shift reaches 24 fine pixels and the file has
  no margin. *Changed:* R5.4, the entry of `shift_px`, the column `a_scans_beside_field`, sentence 12, a test.
- **B7. A run of legacy networks and the dictionary.** Real. *Changed:* 7.3 has a paragraph on such a run;
  `other_files` keeps a switch; `voxels_shown` is -1; the test goes through `check_dictionary`.
- **B8. The truth is not dropped before the cells.** Real. *Changed:* the sketch of R8.4 is in the order that
  R8.5 states; `truth.against_cells` counts cell by cell; the estimate has the cover and says that the bound of
  2 GB is not shown.
- **B9. A pitch above 20 um is refused, and not before the run.** Real. *Changed:* R8.6 makes it a usage error
  before an eye is grown; a test beside that of 513 A-scans.
- **B10. A test that cannot fail.** Real. *Changed:* it is a test of the command now: two presets of one pattern
  give the same bytes of truth and other bytes of cells.
- **B11. `truth.volume(..., depth=...)` has no rule for the hard label.** Real. *Changed:* the argument is gone;
  another depth step is `tubes.shares` (R8.2, section 14).
- **B12. `truth.volume` cannot refuse a field at the edge of a network.** Real. *Changed:* it takes the
  description and has a door (R8.3); the spare it asks was measured on two prototype fields (46 and 62 um).
- **B13. "Line for line" against the five operations.** Real: three of the cited lines use a power or a sum over
  an axis. *Changed:* R3.3 says "operation by operation", has the formulas with their brackets and the numbers
  that go in; the check of package A has a tolerance.
- **B14. Every drawn artery and vein has bed 1.** Real, by the role table. *Changed:* the entries of `bed` and
  `beds`, the column of bed 1, sentences 5 and 10.
- **B15. Marks of a brief in the headings.** Real. *Changed:* the twelve marks are gone.
- **B16. A sentence of the notice is quoted.** Real. *Changed:* section 11 cites the constant and repeats none
  of its words.

**The second reader.**
- **N1. The memory estimate at 6 mm does not describe the sketch.** Real. *Changed:* with B8; R8.5 says that the
  scene was measured on 400 A-scans only and that package B measures the whole at 512.
- **N2. The time of the draws by kind and bed is left out.** Real: nine unions, where the draft had seven and
  none timed. *Changed:* `truth.measures` unites the chords of a band by group; R8.5 has the reader's times; the
  budget of section 9 is "not known".
- **N3. The index line puts a place on a face into the voxel before it, in a right eye too.** Real. Made again:
  the same five faces of depth, and 21, 15 and 30 column faces. *Changed:* with B5.
- **N4. "The centre line is exact" does not hold at an edge of a voxel.** Real. Made again on five planted lines:
  voxels marked and only touched in three, and in one a voxel passed and not marked, which is new. *Changed:* R3.7
  is rewritten, its test renamed, a second test added, the entry of `centreline` says it.
- **N5. The promise "for every machine" covers arrays that no guard holds.** Real for the guards. *Changed:*
  R3.8 holds the exact set of numpy names, a second stored digest covers `layer`, and R3.3 fixes the order of the
  operations. Not real in one sentence: `truth_sha256` is of the stored arrays, so whoever reads a file gets it
  on any machine; R7.2 now says what it promises and what it does not.
- **N6. The range of the volume test mixes two computations.** Real. *Changed:* 4.2 item 9 has each apart, and the
  range on the grid of this text; the bound is four times the largest gap.
- **N7. The rounding takes the lumen out of 79 to 115 voxels a field.** Real (398,193 to 398,078 in eye 6001).
  *Changed:* R3.4, the entry of `lumen`, section 2 and section 14.
- **N8. Ten numbers of another type, pattern or set of eyes, and one sentence.** Real, each traced to its file.
  *Changed:* the half floats of R1.3; `shown` 0.21 to 0.23 MB; "24 or 12 places, 4 for 40 um"; the files and the
  8 x 8 count of 7.4; 3.5 to 14 times the voxels; the sums over eight fields (section 0); about 24,000 pixels;
  the 2 um marked as assumed; R3.6 on the grid of this text; the laying on the grid in section 14; sentence 9
  says "over 255 and averaged".

**Found while answering, and changed too.** The reflectance as a second way to no flow (R5.1). A voxel that an
axis passes for less than a last digit and that is not marked (R3.7). The network of a scene is written once for
every preset of its field (7.4, section 14, question 6). A rule for a crossing on a node and for two axes at one
depth (R6.2). The instrument's branch moved between the draft and the answers (the head of this text).

## 16. What was checked for this text, and what was not

**Checked.**
- Every finding against the lines that it cites: `acquire.py`, `compose.py`, `motion.py`, `randomise.py`,
  `labels.py`, `dataset.py`, `scene.py`, `presets.py` and `tests/test_octa_raster.py` of the instrument's branch
  at commit 4eef793, `retina/interchange.py` of the port's branch at commit 0b83394, and the scratch `tubes.py`.
- Made again by computation, each a script beside its number file in `three_d/spec_truth/fix/`: `shown` with and
  without the second condition (the planted little eye of the test helpers; four scans of one volume and four of
  two); the factor of the reflectance at and below a decade, and in 2,400 scans that the randomiser drew; the
  index line on the 63 faces of the depth axis
  and on the column faces of five patterns; the sample lines inside a lumen along the beam for seven patterns
  and five diameters; the centre line of five planted lines against exact fractions; the mended lines of the
  README on the files of prototype eye 6005; the spare at the edge of two prototype networks.
- Traced to their files: the voxels before and after the rounding, the half floats and the packed bits, the
  places of the planted sample, the distance of the crossings, the range of the lattice.
- That every edit to the draft found its place exactly once.

**Not checked.**
- Nothing of this text is built. No truth, no cells and no `shown` of an eye of the package exists; every eye
  behind a number is a prototype read through the legacy adapter.
- The second condition of `shown` was run on a planted eye of 100 A-scans, not on an eye.
- A scene of 6 mm, the bound of 2 GB at 512 A-scans, 8 x 8 lines on an eye, the time of the new tests.
- A second machine, another numpy, another processor.
- A scan that moved, a left eye, a scene with another export, `shift_px` beside the field: none was rendered
  for this text.
- The numbers of [A] and [B] that are not marked "made again" stand as their files have them. The numbers of
  ST that [A] did not make again are of a pattern of 304 A-scans.
- The door at the edge was measured on two prototype 3 mm fields only.
- The effort is an estimate.

## 17. Not settled

- **A second machine.** That the arrays are the same everywhere is an argument and two digests to be run (R3.8).
- **The networks of the package.** Every number here is from prototypes read through the legacy adapter (section
  0). A top of the depth axis that grows, lumen in `layer` 0 and eleven surfaces were never met (ST 4.1). The counts
  of 4.4 and section 6 have to be taken again on the port's networks.
- **The depth reach** of the package's eyes at 6 mm and about the disc, and how far a lumen rises above the membrane
  (R1.3). **Sizes at 6 mm** (7.4).
- **Memory and time at 6 mm:** whether a scene with its truth stays under 2 GB at 512 A-scans (R8.5); the time of
  the new tests (section 9).
- **`shown`:** how many voxels a blink takes in a usual data set (R5.1).
- **The spare at the edge of a network** on the package's networks, where vessels near the disc are wider (R8.3).
- **The crossings:** whether the description will carry the two rows; whether 2 um find every pair on a network of
  the port; whether a listed crossing can lie on a node; how many crossings a field of the package has (10 +- 3
  by one drawn rule, 72 +- 10 by another, SP 123), so whether "which is on top" has enough cases to train on.
- **How many A-scans of a usual scan are displaced**, how many read beside the field, and so how often the truth
  at rest lies under the picture.
- **Whether a network is written once a scene or once an eye and field** (7.4; question 6).
- **Assumed values:** `MOST_CELLS` 128, the band of 16 rows, the 1 % of the volume test, `THIN_LUMEN_UM` 6,
  `CROSSING_REACH_UM` 2, the tolerance of 1e-9 um of package A's check, the bounds of the memory tests, the aim of
  3 minutes.
- **The words of the notice** (SP 162), the role table at the merge (SP 180), and whether continuous integration
  has to run the tests as two jobs (SP 177).
- **Whether the cells' rule for steep vessels is also mended in the picture chain** (PLAN:127). This text mends it
  for the truth only and counts where the two part.
- **A name for a whole drawn vessel in a voxel** (SP 111), and one truth for a scan of two volumes (section 10).

## 18. Questions that only the owner can answer, each with what holds without an answer

1. [Left out of this copy: a passage written for the owner of the project.]
2. **May the first data set show the eyes' faults of depth as counts, not mended?** *Without an answer:* yes, as
   step 7 of the plan allows ("0, or a column and a sentence"); the truth is not drawn otherwise than the graph is.
3. **May a data set grow from about 1 MB to about 17.5 MB a 3 mm scene with one scan**, more than half of it the
   network, and are the instrument's cells (2.6 to 3.0 MB of it) written always? *Without an answer:* yes to both;
   the plan lists both.
4. **Is `.npz` alone enough for version 1, or is a copy in NIfTI wanted?** A file that is added after the first data
   set has left is a new format version. *Without an answer:* `.npz` alone; the README gives a converter what it
   needs in words.
5. **Should a data set of pictures and 2D labels alone stay possible** (a switch that leaves the truth out)?
   *Without an answer:* no; every data set of networks of the format holds the truth, as the plan has it.
6. **One network a scene, or one an eye and field?** A run of several presets of one field writes the same
   network once for each (9.5 MB a 3 mm field in the prototypes). *Without an answer:* one a scene, as the tree
   of the instrument's specification has it; the first data set has one preset.
