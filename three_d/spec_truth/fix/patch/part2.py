from pathlib import Path

ITEM7 = """7. **With the 2D lumen label**, in one numerical environment, for a scene whose pictures have one pixel an A-scan
   (`pixels == a_scans`, R1.6): for a scan that did not move, that largest cover as 32-bit numbers over 255, then
   the mean of the sixteen fine pixels of each A-scan by the expression of `Grid.blocks`
   (`reshape(a, 4, a, 4).mean(axis=(1, 3))`), is `lumen_<slab>` of `labels/<id>.npz` with a largest difference of 0
   (two presets, seven slabs, still and moving: ST 3.3, SP 89; made again for 24 slabs of six eyes on `plex_3mm`,
   still scans, [A]). For a scan that moved the same holds once each volume reads through its shifts and the
   volumes are averaged; the cells of the slab stay those of the A-scan's own place (SP 86). That is a test of the
   package on a scene, not a line that a recipient can run. For a scene with another number of pixels the label is
   resampled, and nothing is claimed. *Mind:* the same mean taken block by block in a loop differs by 1.2e-7
   ([K]); the README's line is the expression above.
"""

ITEM9 = """9. **Volume.** For all pieces, and for each kind and each bed drawn alone, with at least 5 mm of vessel over the
   field: units x voxel volume / 20480 is the volume of the union of the tubes within **1 %**
   (`truth.VOLUME_TOLERANCE`; an assumed bound, four times the largest gap measured). The union is counted by a
   second computation, lattice points 1.5 um apart, each once. Measured by that computation: 0.9981 to 1.0012 for
   every bed of three eyes on a pattern of 304 A-scans without the rounding (ST 3.1;
   `three_d/exp1/truth/check/volume_by_graph.json`); and on the grid of this text with its rounding 0.9991 to
   1.0025 for every bed, 0.9998 to 1.0002 for every kind and 0.9999 and 1.0001 for all pieces (eyes 6001 and
   6005, the whole field, [A] `union_eye600{1,5}_plex_3mm.json`). The draft's "0.9981 to 1.0028" joined the
   lattice with a count by random points, whose own range is 0.9935 to 1.0028. **The reference is not pi r^2
   length:** against it a bed drawn alone has 0.999 (nerve fibre bed), 0.982 to 0.987 (the three other beds) and
   1.07 and 1.09 (between beds: a ball at each of 1,033 free ends), all pieces 0.97 (lumens lie inside one another
   at every branch; ST 3.1, made again in [A]). The plan's "within 2 %" (PLAN:76) holds against the union only.
10. **Planted tubes:** a tube along the beam has the sample lines of R3.9 in three planted places, exactly; a
    level tube and one at 45 degrees have the units of the rule asked point by point, within one step an end.

"""

R51 = """**R5.1 What it is.** `shown/<id>.npz` holds `shown`: uint8, 0 or 1, (cells, `a_scans`, `a_scans`) on the depth axis
of the scene's truth, on the A-scans of the scan as its pictures are written. It is 1 where, in at least one
volume of the scan, both of these hold for the A-scan at (row, column):
- *it read flow in that depth cell:* the cell's signal without noise is above 0 and the looks that the A-scan sees
  there are above 0 (`acquire.cells_at_a_scans`, `acquire.looks_seen`; SP 95, 96; the words of the first
  experiment's protocol, 3.3);
- *the volume left some of it:* the factor by which the acquisition multiplies the flow of that A-scan in that
  volume is above 0. The factor is the gain of the B-scan, which is 0 where a blink took it
  (`W:octa/acquire.py:1026-1036`), times what the reflectance of the scan makes of the flow at the A-scan, which
  is 0 where the reflectance lies a decade or more below the median scan (`compose.flow_factor`,
  `W:octa/compose.py:256-274`; both are applied at `W:octa/acquire.py:1519` and `1546`).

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
**Not measured:** whether a scan that the randomiser draws reaches that level (with tilt and vignette at 1, far
above their ranges of 0.05 to 0.30 and 0 to 0.2, 1,644 of 10,000 A-scans do). The rule holds either way.

**R5.2 From which settings.** The width of the beam of the scan, the count of looks and the inset of the preset, the
flow weight of each piece, the number of volumes of the device, the shifts of the scan, its blinks, and its
reflectance (signal strength, tilt, vignette, the shadows of floaters) where that takes the flow to nothing. Not
the noise, the speckle, the tails, the removal or the display, and not the slabs. A dark line dims a B-scan and a
shadow dims an A-scan: while the factor stays above 0, `shown` does not change, and whether a dimmed vessel stands
out is not what `shown` says.

"""

R54 = """holds in the frame of the picture as written: the A-scan at (row, column) read `cover` at the fine columns C + sx
and the fine rows R - sy of its own fine pixels (R, C). **Where that points outside the file:** a shift reaches 24
fine pixels, six A-scans (`W:octa/motion.py:127`), and `cover` holds the field and nothing beside it, where the
instrument's own grid reaches 32 fine pixels further (`W:octa/scene.py:157-158`). An A-scan near the border of the
field may so have read beside the field, which no file holds. Whoever reads `cover` through `shift_px` leaves out
every fine pixel for which C + sx or R - sy lies outside 0 to 4 `a_scans` - 1; an index below 0 would read the
other edge of the field without an error. The row of the scan gets `a_scans_displaced` (the A-scans with a shift
other than 0 in a volume), `a_scans_beside_field` (the A-scans of which a fine pixel was read outside the file in
a volume) and `voxels_shown`.

"""

R55 = """**R5.5 The truth of a scene is the scene at rest.** For a scan with `a_scans_displaced` 0, voxel (k, i, j) of
`shown` is voxel (k, i, j) of the truth; and where the pictures of the scene have one pixel an A-scan (R1.6),
pixel (i, j) of its pictures and labels lies over it. A displaced A-scan read a place that is in general no A-scan
of the truth (a shift is a whole number of fine pixels, SP 84): the truth as such a scan read it is in no file,
and `truth.volume(..., shifts=...)` draws it (a line of the README; a test holds it against a plain reading).

"""

R62 = """**R6.2 Measured, not copied.** For every listed crossing whose place lies in the field, `truth.crossings` looks at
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

"""

R72 = """**R7.2 Compression and bytes.** Deflate as the label files have it (zlib's default level; no time of writing). The
same run gives the same bytes in every file of the truth, on one machine with one set of libraries, as for every
other file (SP 56; three processes gave one SHA-256 for the truth file and one for the cells file of eye 6001,
[A]). The row of a scene holds `truth_sha256`: the SHA-256 of the names, types, shapes and bytes of the arrays of
the truth file as written, and the README has the lines that compute it. **What it promises:** whoever reads the
file gets that digest on any machine, whatever library packed it, because it is of the arrays and not of the
packed file. **What it does not promise:** that another machine draws those arrays from the network; that is R3.8.
*For the builder:* a level that is handed to the archive does not reach a member that is opened with a `ZipInfo`
([M] `probe_bands_eye6001_plex_3mm.json`: the same bytes with no level, level 1 and level 9); none is asked for.
The writer turns a number without axes into an array of one element ([K]), so the dictionary gives the shape (1,).

"""

SCANS = """**`scans.parquet`** gets `scene` (text), `a_scans_displaced`, `a_scans_beside_field` and `voxels_shown` (whole
numbers; `voxels_shown` is -1 in a run of legacy networks, which writes no `shown`). **`run.json`** gets
`truth.written` in place of `networks.kept`. **`dataset.json`** gets the count of scenes and
`noncommercial_scenes` (a count per preset under the notice). **`volumes.json`** holds the entries of
`truth.VOLUMES` with their tables of codes as lists. The four files of a network are described by the exchange format
(`retina/interchange.py`); the dictionary names them and says that they are never flipped.

"""

SOURCE = """**How one source makes it.** `truth.VOLUMES` holds for every array of a volume file its file, type, axes, unit or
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

"""

SIZES = """### 7.4 Sizes
Packed, one 3 mm scene of 300 A-scans, each array measured apart: `lumen` 0.90 to 1.06 MB, `piece` 0.93 to 1.07,
`calibre_um` 0.86 to 0.97, `centreline` 0.49 to 0.56, `kind`, `bed`, `kinds`, `beds` 0.23 to 0.27 each, `layer` 0.06
to 0.07 ([R], six eyes, 67 to 70 cells), `vessel` 0.14 to 0.16 ([U], three eyes, 64 cells). **The truth file: 4.32
to 4.89 MB** in six eyes, written in the form of this text (4,318,870 to 4,889,830 bytes, [A]; those of eyes 6001
and 6005 also [F], with the same bytes; 1.1 to 1.3 s to pack; MB = 10^6 bytes). **The cells file: 2.61 to 2.96
MB** with its eight slab arrays ([A]; `cover` is 92 MB unpacked on 64 cells). `shown` 0.21 to 0.23 MB a scan as
bytes ([U]; the draft's 0.17 was of bits packed eight to a byte). The network 9.5 MB (SP 15: the prototype's own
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

"""

ROW2 = """| 2 | "A piece of vessel is every point within its lumen radius of the straight line between its two nodes; the lumen is the union of the pieces. `lumen` over 20480 is the part of a voxel's sample lines along the beam that lies in lumen ({n} x {n} lines an A-scan for {preset}): exact along depth to one step of 1/{s} um, sampled across. By the tests of the package the lumen of a bed is the volume of the union of its tubes within {t} %. One vessel is not counted so closely: a lumen of {d} um that runs along the beam is counted by whole sample lines, as {a} to {b} of its volume by where it stands between them. `centreline` marks every vessel wherever it stands." ({t} is `truth.VOLUME_TOLERANCE`, {d} `truth.THIN_LUMEN_UM`, {a} and {b} come from `tubes.lines_inside` for each pitch of the run: no number of this sentence is typed.) | `test_the_readme_states_the_rule_and_the_lines_of_the_run` |
"""

ROW3 = """| 3 | "A volume has the axes (depth, row, column). A voxel is one A-scan wide and 5 um deep: {p} x {p} x 5 um for {preset}. `origin_mm` and `step_mm` of a file give the place of every voxel in the frame of the network, also for an eye that is written as a left eye, whose volumes are flipped as its pictures are; the files of a network are never flipped. For a place on a face between two voxels the lines below may give either of the two. {N} of {M} scenes have the standard depth axis of 64 cells from 20 um above the inner limiting membrane." | `test_the_readme_gives_the_voxel_of_every_preset_of_the_run` |
"""

ROW5 = """| 5 | "Where several vessels have lumen in a voxel the widest has its `piece`, `kind`, `bed` and `calibre_um`, and `kinds` and `beds` name them all: {a} voxels hold two kinds, {b} of them an artery and a vein. A sum of `lumen` over the voxels of one bed is therefore not the volume of that bed. The volume and the length of every bed and kind, each drawn by itself, are columns of `scenes.parquet`. Bed 1 is not the superficial capillaries alone: every drawn artery and vein has bed 1, wherever it lies." | `test_the_readme_counts_the_voxels_of_two_kinds_and_says_what_a_sum_is_not` |
"""

ROW9 = """| 9 | "The pictures of the same scene are drawn by another rule. The instrument draws every piece as a level tube (`cells/`), so a steep vessel is shorter in depth in what the pictures are made of than in the truth. Here {a} voxels hold lumen and no cover, and {b} cover and no lumen. For a scan that did not move, of a scene whose pictures have one pixel an A-scan ({n} of {m} scenes here), the largest `cover` over the cells of a slab, over 255 and averaged over the sixteen fine pixels of each A-scan, is the label `lumen_<slab>` (the line `label` below). A projection of `lumen` is not." | `test_the_readme_counts_where_truth_and_cells_part` |
"""

ROW10 = """| 10 | "The eyes have faults of depth, and the truth shows them as they are; none is mended. Here {a} units of lumen lie in an artery and in a vein at once ({b} % of the lumen of arteries and veins), and the lumen of each bed lies among the layers as follows: {table of beds by layers, in % of the bed}. The row of bed 1 holds every drawn artery and vein with the superficial capillaries. Vessels through each other away from a crossing of an artery and a vein are not counted." | `test_the_readme_counts_the_faults_of_depth_of_the_run` |
"""

ROW12 = """| 12 | "`shown/<id>.npz` says for every voxel whether the scan could have shown flow there: whether an A-scan read a signal above 0 in that depth cell before any noise, in a volume that left some of it. It is 0 in a B-scan that a blink took, unless a second volume read the place. {N} of {M} scans did not move: for them voxel (k, i, j) of `shown` is voxel (k, i, j) of the truth, and for the {p} of {q} presets of this run whose pictures have one pixel an A-scan, pixel (i, j) of a picture lies over it; for the others a pixel and a voxel meet in millimetres, by the lines for a pixel and for a voxel. In the scans that moved {d} A-scans read another place (`shift_px`), {e} of them beside the field, which no file holds; the truth as such a scan read it is in no file, and `truth.volume` of the package draws it from the shifts." | `test_the_readme_counts_the_scans_that_did_not_move` |
"""

ROW13 = """| 13 | "`shown` is a mask to lay on the truth, not a label and not a part of the lumen: the beam is wider than a capillary, so it is also 1 beside a vessel. It is computed from the instrument's cells. It does not say that a vessel stands out from the noise or from a tail, and a dark line or a shadow that only dims a vessel does not change it. `bed` is a label of the network and not a slab of a device; `slab_first_<slab>` and `slab_end_<slab>` of `cells/` say which depth cells a picture reads." | `test_the_readme_says_what_shown_and_bed_are_not` |
"""

READING = """**Reading it.** These lines stand in the README as they are, and `test_the_readme_lines_on_the_truth_run_as_written`
runs them on a data set with a right and a left eye, a preset with one pixel an A-scan and one with another
export, and at least one scan that did not move. It holds that `voxels` has only voxels of the volume, that every
node in the volume falls into a voxel whose `centreline` names a piece at least as wide, that `label` is
`lumen_<slab>` of the scan that the lines pick, and that `same` is true. Three of the lines answer what a reader
of the draft found:
- *`in_volume`.* A network holds field and margin. Of the 147,930 nodes of prototype eye 6001 only 90,553 lie in
  the volume and 29,519 get an index below 0, of which numpy would read 26,340 at the other side of an array
  without an error ([B] `nodes_outside_eye6001.json`); for eye 6005 it is 79,530 of 130,189 in the volume, 25,421
  below 0 and 22,581 read at a wrapped place ([X] `readme_lines_mended.json`).
- *`still`.* `not_shown` is right only for a scan that did not move. The line picks one and stops with an
  `IndexError` for a scene that has none.
- *`one_pixel_an_a_scan`.* The label is the largest cover only where the pictures have one pixel an A-scan.

The lines ran as written on the files of prototype eye 6005 in the form of this text, with the columns `a_scans`,
`pixels` and `a_scans_displaced` added to its two tables ([X]: all 79,530 nodes in the volume lie in a voxel whose
`centreline` names a piece at least as wide; `same` is true). The lines of the draft ran on a planted data set
([K]) and on two prototype eyes ([F]). Today's test counts the lines of the README
(`len(reading) == 9 and len(formula) == 5`, SP 29); both numbers change. `np`, `pd` and `hashlib` are numpy,
pandas and the module of the standard library, imported as the README's lines do today.

"""


def edits(swap, between) -> None:
    between("7. **With the 2D lumen label**", "8. **The grid numbers**", ITEM7)
    between("9. **Volume.**", "### 4.3 The en face share", ITEM9)
    swap(
        "and by more than 0.05 in 23,975 of 90,000 pixels\n(SP 90; `scope_package/probe_cells_eye6001_plex_3mm.json`).",
        "and by more than 0.05 in about 24,000 of 90,000 pixels\n(23,975 by SP 90 and "
        "`scope_package/probe_cells_eye6001_plex_3mm.json`; 23,983 made again, [A]: a shortfall is a\nmultiple of "
        "1/4080 and 0.05 is 204/4080, so ties decide).",
    )
    swap(
        "`retina`, whose cells end below the file at 58,581 and 70,757 of 90,000 A-scans.",
        "`retina`, whose cells end below the file at 58,581 and 70,757 of 90,000 A-scans. Made again for 24 slabs of six\n"
        "eyes ([A]).",
    )
    swap(
        "3,493 to 3,976 A-scans a field have\n    cover and no lumen ([U] `probe_crossings_*.json`, three eyes).",
        "3,493 to 4,035 A-scans a field have\n    cover and no lumen (six eyes, [A]; 3,493 to 3,976 in three, [U] "
        "`probe_crossings_*.json`).",
    )
    swap(
        "(21.6 % of its length in eight fields, ST 3.5)",
        "(21.6 % of its length, summed over eight fields, ST 3.5; 20.6 to 23.0 % of its lumen below the second "
        "surface in six eyes on the grid of this text, [A])",
    )
    swap(
        "stand-in of four copies of a 3 mm field, [R] `big_500x12um_fine4.json`)",
        "stand-in of four copies of a 3 mm field with 4 x 4 lines, [R] `big_500x12um_fine4.json`; not counted with "
        "the 8 x 8 lines that R3.2 asks at that pitch)",
    )
    between("**R5.1 What it is.**", "**R5.3 Whose it is.**", R51)
    between(
        "holds in the frame of the picture as written:",
        "**R5.5 The truth of a scene is the scene at rest.**",
        R54,
    )
    between(
        "**R5.5 The truth of a scene is the scene at rest.**",
        "**What the README must not let anyone conclude**",
        R55,
    )
    swap(
        "the second in depth until V. Cost: 0.17 to 0.23 MB a scan; 2.4 to 4.4 s ([U])",
        "the second in depth until V. Cost: 0.21 to 0.23 MB a scan as bytes; 2.4 to 4.4 s ([U])",
    )
    between("**R6.2 Measured, not copied.**", "**R6.3 As what table.**", R62)
    between("**R7.2 Compression and bytes.**", "### 7.2 The tree", R72)
    swap(
        "its files are written again, with the same bytes. A data set of legacy networks holds none of these (R8.4).",
        "its files are written again, with the same bytes (`interchange.save` writes over files that are there). A "
        "data set of legacy\nnetworks holds none of these, and its dictionary describes none of them (7.3, \"A run of "
        "legacy networks\").",
    )
    swap(
        "| 1 where an A-scan of at least one volume of the scan read a signal above 0 without noise in the depth cell and saw at least one look there. |",
        "| 1 where, in at least one volume of the scan, the A-scan read a signal above 0 without noise in the depth "
        "cell, saw looks above 0 there, and the volume left some of its flow: no blink took its B-scan and the "
        "reflectance did not take the flow to nothing (R5.1). 0 in a cell that the scene does not hold. |",
    )
    swap(
        "| Where each A-scan read: at the fine columns C + x and the fine rows R - y of its own fine pixels (R, C), in the frame of the picture as written. |",
        "| Where each A-scan read: at the fine columns C + x and the fine rows R - y of its own fine pixels (R, C), "
        "in the frame of the picture as written. Where C + x or R - y lies outside 0 to 4 `a_scans` - 1, it read "
        "beside the field, which no file holds. |",
    )
    swap(
        "| `centre_x_mm`, `centre_y_mm`, `field_mm`, `a_scans`, `pitch_um` | numbers; whole number | mm, um | The centre in the frame of the eye before a flip, at full precision; the pattern. |",
        "| `centre_x_mm`, `centre_y_mm`, `field_mm`, `a_scans`, `pitch_um`, `pixels` | numbers; whole numbers | mm, um "
        "| The centre in the frame of the eye before a flip, at full precision; the pattern; the pixels along a "
        "side of the pictures of the scene, which are other than `a_scans` where the preset exports another grid "
        "(R1.6). |",
    )
    swap(
        "each kind (`artery`, `vein`, `capillary`) and each bed (0 to 4) drawn by itself. Units x voxel volume / 20480. |",
        "each kind (`artery`, `vein`, `capillary`) and each bed (0 to 4) drawn by itself. Units x voxel volume / "
        "20480. Bed 1 holds every drawn artery and vein. |",
    )
    swap(
        "0 where the vein's is: what the truth volume shows; -1 without pieces. |",
        "0 where the vein's is: what the truth volume shows; -1 without pieces, or where the two axes have one "
        "depth. |",
    )
    between("**`scans.parquet`** gets `scene` (text)", "**How one source makes it.**", SCANS)
    between("**How one source makes it.**", "### 7.4 Sizes", SOURCE)
    between("### 7.4 Sizes\n", '### 7.5 The README: a section "The truth in depth"', SIZES)
    between('| 2 | "', '| 3 | "', ROW2)
    between('| 3 | "', '| 4 | "', ROW3)
    between('| 5 | "', '| 6 | "', ROW5)
    between('| 9 | "', '| 10 | "', ROW9)
    between('| 10 | "', '| 11 | "', ROW10)
    between('| 12 | "', '| 13 | "', ROW12)
    between('| 13 | "', '| 14 | "', ROW13)
    between("**Reading it.**", '    scenes = pd.read_parquet("scenes.parquet")', READING)
    lines = (Path(__file__).parent.parent / "readme_lines_mended.py").read_text().splitlines()
    code = "\n".join(("    " + line) if line else "" for line in lines[5:]) + "\n\n"
    between('    scenes = pd.read_parquet("scenes.parquet")', "In words, not as code:", code)
