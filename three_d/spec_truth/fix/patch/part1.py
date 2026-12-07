HEAD = """# The truth in depth in the OCTA data set of the package: specification

Finished on 5 December 2026, @@CLOCK@@ UTC.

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

"""

CITES = """(`wip/capillary-port`, commit 0b83394), `SI` = the instrument's specification (`instrument_spec_v3.md`). A line
  of the instrument's branch that an answer to a reader cites was read at commit 4eef793.
- `[A]` and `[B]` = number files of the two readers of the draft, in `three_d/spec_truth/attack_numbers/` (the
  equalities and costs made again on six prototype eyes on the grid of this text) and
  `three_d/spec_truth/attack_build/` (the rule built again from its words). `[X]` = number files of the answers, in
  `three_d/spec_truth/fix/`: `blink_again.json`, `flow_factor_zero.json`, `numeric_again.json`,
  `readme_lines_mended.json`, `spare_at_the_edge.json`, each beside the script that made it."""

ASSUMED = """- "Assumed" marks a value without a measurement; "my arithmetic" a number computed by hand.
- **On which grid a number was taken.** A number cited from `ST` was measured on a pattern of 304 A-scans without
  the rounding of R3.4, and three of them (84 %, 4.1 % and 21.6 %, ST 3.5) are sums over eight 3 mm fields. Where
  a number was made again on the grid of this text (300 A-scans of 10 um, 64 cells, rounded chords), that number
  stands and says `[A]`."""

R11 = """every picture and label of a scan that did not move; `kind`, `bed` and `piece` cannot be resampled.
*Where that does not hold:* a run may give a preset another number of export pixels (`--params`; up to 1,024 on at
most 512 A-scans, `W:octa/dataset.py:1231-1241`; the tests of the command do, `W:tests/test_octa_dataset.py:880-888`).
Its pictures and labels are then resampled (`W:octa/labels.py:1766-1772`, bilinear). The volumes stay on the
A-scans; the row of a scene says `pixels`, and R1.6 says what then holds."""

R12 = """A voxel is a half-open box. Of its six faces it has three: its top, its superior face
and its face of smaller x (in a volume as it is drawn, before a flip); a place on one of the three others belongs
to the next voxel. The raster decides this in whole steps along depth (R3.4) and by rounding down in the
coordinates of the grid across (R3.7), where rows are counted downward from the superior edge and columns from the
smallest x, as the instrument counts its fine pixels (`W:octa/scene.py:350-362`)."""

R13 = """Empty cells
cost a thousandth on disk: as half floats `lumen` packs to 1,024,817 bytes on 64 cells and to 1,025,618 on the
scene's own 68 ([U], eye 6001); as whole units on 64 cells it packs to 1,041,797 ([F]). The files of six eyes on
the standard axis leave no lumen outside and hold lumen in their planes 4 to 38, 39 or 40 ([A]).
"""

R14 = """*One limit, said in the dictionary and in the README:* the two lines compute in millimetres, where 0.005 and most
pitches are no binary fractions. For a place inside a voxel they give that voxel. For a place on a face of a
voxel, or within a last digit of one, they may give either neighbour, in any eye and along any axis. Of the 63
faces between the cells of the standard axis the second line puts 5 into the cell above (the depths 0.145, 0.15,
0.205, 0.21 and 0.215 mm; both readers and [X] `numeric_again.json` found the same five). Of the faces between
the columns of a right eye it gives 21 of 303 to the column before on 304 A-scans over 3 mm, 15 of 319 on 320, 30
of 399 on 400 A-scans over 6 mm, 32 of 499 on 500, and none on 300 A-scans with the centre at 0 ([X]; the first
three also [A]). The raster itself decides in um and in whole steps (R1.2). Nodes do lie on faces: 1,118 of the
147,930 nodes of prototype eye 6001 have a depth of exactly 0.01 mm ([B]). A test plants its nodes off the faces.

"""

R16 = """ It gives
views and copies nothing; the writer makes an array contiguous as it packs it.

**R1.6 Pictures on another grid.** For a scene with `pixels` other than `a_scans`, voxel (k, i, j) does not lie
under pixel (i, j) of a picture or a label. A pixel and a voxel then meet in millimetres only: by the lines that
the README has today for the centre of a pixel (`pixel_um`, `W:octa/dataset.py:4683-4690`) and by the two lines
of R1.4. The equality with the 2D lumen label (4.1, 7) is claimed for scenes with `pixels == a_scans` only, the
README counts both kinds of scene (7.5, sentences 9 and 12), and its lines of code pick a scene of the first kind."""

LUMEN_BULLET = """- **`lumen` is a whole number of units, not a floating-point share (PARTS).** No sum of floating-point numbers then
  decides a byte, the lumen of a field is one whole number whatever the bands and the order of the pieces, and no
  voxel that the rounded chords reach is stored as 0. (The rounding of the chords itself takes the lumen out of
  79 to 115 voxels a field: R3.4.) As a byte 6,466 to 7,491 voxels with lumen a field would be written as 0
  (ST 3.4; 6,327 to 7,347 on the grid of this text, [U]). Cost: one divisor, which the first line of code of the
  README holds; 0.90 to 1.06 MB packed against 0.55 to 0.65 as a byte ([R] `eye600N_plex_3mm_fine4.json`).
"""

VESSEL_BULLET = """- **`centreline` and `vessel`.** "At least half lumen" keeps 19.4 % of the voxels that a capillary's axis passes on
  cells of 5 um (ST 3.6): it is no mask of the capillaries. The package's 2D masks are "half covered, or on the
  centre line" (SP 149 to 151), and the first experiment's protocol takes that rule to voxels (its 3.1). `vessel` is
  that rule, stored, so that every user of the data has the same hard label, and so that nobody takes `kind > 0` for
  it: that marks 336,956 to 407,229 voxels a field against 149,546 to 178,499 of `vessel` (six eyes on the grid of
  this text, [A]). `vessel` holds 77.0 to 78.3 % of the lumen volume, and its voxels together have 1.39 to 1.77
  times the lumen volume ([A]): a count of `vessel` is no volume, and the README says both numbers of the run. Of
  the voxels on a centre line, 109,122 of 148,298 (eye 6001) and 78,888 of 130,429 (eye 6005) are less than half
  lumen ([F]).
"""

R31_DOOR = """  the field has no end there. `truth.volume` sees the tables and not what lies beyond them, so it has a door of its
  own for a field at the edge of a network (R8.3). Top and bottom: R1.3."""

R32_ADD = """the beam, or 2.5 um when level, can pass between them (my arithmetic). Counted ([X] `numeric_again.json`): with 4
lines on 18.75 um a lumen of 4 um along the beam has no line at 43 % of the places where it can stand, and one of
6 um at 1.9 %; with the lines of this rule a lumen of 4 um has at least one line on every pitch of the six
presets."""

R33 = """**R3.3 The chord of a piece on a sample line is a closed form.** A piece is convex, so a line meets it in one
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

"""

R34_ADD = """`piece`; fine rows drawn 96 at a time give the same store as 256 at a time.
*What the rounding takes away:* a chord whose two ends round to the same step is none; such a chord is shorter
than one step (1/256 um). 115, 79 and 79 voxels of eyes 6001, 6003 and 6005 hold lumen as computed and none after
the rounding, of 398,193, 337,035 and 407,308; none gains lumen ([U] against [R]; made again in one process for
eye 6001, [A] `rounding_eye6001_plex_3mm.json`). The dictionary says so in the entry of `lumen`."""

R36 = """**R3.6 What "the wider has it" does to the thinner.** `lumen` is of all pieces; the labels are of one. Lumen summed
over the voxels labelled with a bed or a kind, against the same drawn alone, on the grid of this text: nerve fibre
bed 0.90 to 0.93 (six eyes); capillaries 0.95 and arteries and veins 1.02 (eye 6001; [A]). **A sum over labels is
not the volume of a bed.** The row of a scene therefore holds the volume and the length of every kind and bed
drawn alone (7.3).

"""

R37 = """**R3.7 The centre line, and where it is not exact.** `centreline` is found without sample lines: a voxel is marked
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

"""

R38 = """**R3.8 The same network gives the same arrays on every machine: argued, held by two stored digests, not shown.**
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
  single numpy calls today (`W:octa/surfaces.py:179-191`) and which no test of this text holds to that; if it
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

"""

R39_INTRO = """**R3.9 How close a share is to the true share of volume.** `lumen / 20480` is exact along the beam to one step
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

"""

R39_WORDS = """In words: no bias shows; one thin tube along the rows, the columns or the beam can be off by a tenth to a third of
its volume, and a lumen of 4 um along the beam by half; a bed is not: by lattice points its voxels hold 0.998 to
1.003 of the union of its tubes on two patterns (4.2, 9). "At least half lumen" moves with the lines (5 % of such
voxels for a level tube of 12 um, 17 % along the beam, [R]): a threshold other than that of `vessel` is the
recipient's rule.

"""


def edits(swap, between) -> None:
    between(
        "# The truth in depth in the OCTA data set of the package: specification (draft)",
        "## 0. What this text is, and how it cites",
        HEAD,
    )
    swap(
        "(`wip/capillary-port`, commit 0b83394), `SI` = the instrument's specification (`instrument_spec_v3.md`).",
        CITES,
    )
    swap(
        '- "Assumed" marks a value without a measurement; "my arithmetic" a number computed by hand.',
        ASSUMED,
    )
    swap(
        "every picture and label of a scan that did not move; `kind`, `bed` and `piece` cannot be resampled.",
        R11,
    )
    swap(
        "A voxel is a half-open box: a place on a face belongs to the voxel that begins there, in the\nframe of the eye.",
        R12,
    )
    between("Empty cells\ncost nothing on disk:", "*Assumed, measured by the pilot (package F):*", R13)
    between("*One limit, said in the dictionary:*", "**R1.5 A left eye.**", R14)
    swap(
        "of an array of three axes: volumes are flipped by `truth.flipped` (R8.2), which the dictionary's `axes` steer.",
        "of an array of three axes: volumes are flipped by `truth.flipped` (R8.2), which the dictionary's `axes` steer."
        + R16,
    )
    swap(
        "1 where `lumen >= 10240` or a centre line passes (`centreline >= 0`). **ADDS**",
        "1 where `lumen >= 10240` (half of the 20,480 units of a voxel) or a centre line passes "
        "(`centreline >= 0`). **ADDS**",
    )
    swap(
        "The part of the voxel that lies inside the lumen of any piece: the steps of its sample lines that do (R3.4), each place counted once.",
        "The part of the voxel that lies inside the lumen of any piece: the steps of its sample lines that do (R3.4), "
        "each place counted once. A lumen of less than one step on every line can be 0.",
    )
    swap(
        "| The bed of `piece`. | as `piece` |",
        "| The bed of `piece`. **Every drawn artery and vein has bed 1**, wherever it lies: the role table of the "
        "exchange format says so (`P:retina/interchange.py:216-217`). Bed 1 is therefore not \"the superficial "
        "capillaries\". | as `piece` |",
    )
    swap(
        "| Every bed that has lumen in the voxel. **ADDS** | all are named |",
        "| Every bed that has lumen in the voxel; the bit of bed 1 also for every drawn artery and vein. **ADDS** "
        "| all are named |",
    )
    between(
        "- **`lumen` is a whole number of units, not a floating-point share (PARTS).**",
        "- **`centreline` and `vessel`.**",
        LUMEN_BULLET,
    )
    between("- **`centreline` and `vessel`.**", "- **`kinds` and `beds`.**", VESSEL_BULLET)
    swap("4.1 % hold two kinds (ST 3.5).", "4.1 % hold two kinds (ST 3.5: sums over eight fields).")
    swap("  the field has no end there. Top and bottom: R1.3.", R31_DOOR)
    swap("the beam, or 2.5 um when level, can pass between them (my arithmetic).", R32_ADD)
    between(
        "**R3.3 The chord of a piece on a sample line is a closed form.**",
        "**R3.4 Whole units.**",
        R33,
    )
    swap("`piece`; fine rows drawn 96 at a time give the same store as 256 at a time.", R34_ADD)
    swap(
        "is the widest whose lumen reaches the box without meeting a line (ST 3.7).",
        "is the widest whose lumen reaches the box without meeting a line (ST 3.7, on 304 A-scans).",
    )
    between(
        '**R3.6 What "the wider has it" does to the thinner.**',
        "**R3.7 The centre line is exact.**",
        R36,
    )
    between(
        "**R3.7 The centre line is exact.**",
        "**R3.8 The same network gives the same arrays on every machine",
        R37,
    )
    between(
        "**R3.8 The same network gives the same arrays on every machine",
        "**R3.9 How close a share is to the true share of volume.**",
        R38,
    )
    between(
        "**R3.9 How close a share is to the true share of volume.**",
        "| pitch, lines | lumen | level, along the rows",
        R39_INTRO,
    )
    between("In words: no bias shows;", "## 4. What has to agree with what", R39_WORDS)
